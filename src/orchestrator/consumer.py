import asyncio
from datetime import datetime
from bson import ObjectId
from worker.processpool import ProcessPool
from tasks.basiccalc import BasicCalc
import structlog
from orchestrator.metadata.queue import JobQueue
from orchestrator.metadata.locker import Locker
from conn.mongo_connection import MongoConnection
from api.dto.job_metadata import JobStatus


TASK_REGISTRY = {
    "BasicCalc": BasicCalc()
}


class Consumer(object):

    log = structlog.get_logger()

    def __init__(self, job_queue: JobQueue, config: dict):
        self.job_queue = job_queue
        self.executor = ProcessPool.get_executor()
        self.collection = MongoConnection.get_collection("job_metadata")
        self.locker = Locker()
        
        # Get lock configuration from config (in seconds, convert to ms)
        locker_config = config.get("orchestrator", {}).get("locker", {})
        self.lock_ttl_ms = locker_config.get("ttl_seconds", 300) * 1000
        self.lock_watchdog_interval = locker_config.get("watchdog_interval_seconds", 10)

    async def consume(self):
        loop = asyncio.get_running_loop()

        while True:
            await asyncio.sleep(0.1)
            
            job_id = await self.job_queue.pop()

            if not job_id:
                continue

            # Acquire lock immediately after popping from queue
            lock_name = f"JOB:{job_id}"
            lock_acquired = await self.locker.acquire(lock_name, ttl_ms=self.lock_ttl_ms, watchdog_interval=self.lock_watchdog_interval)
            
            if not lock_acquired:
                self.log.warning("Failed to acquire lock, job may be processing elsewhere", job_id=job_id, lock_name=lock_name)
                continue

            self.log.info("Lock acquired for job", job_id=job_id, lock_name=lock_name)

            try:
                # Fetch job details from MongoDB
                job_doc = self.collection.find_one({"_id": ObjectId(job_id)})
                
                if not job_doc:
                    self.log.error("Job not found in MongoDB", job_id=job_id)
                    await self.locker.release(lock_name)
                    await self.job_queue.ack(job_id)
                    continue

                task_type = job_doc.get("task_name")  # or "job_type" depending on your schema
                payload = job_doc.get("params", {})

                if not task_type:
                    self.log.error("Job missing task_name", job_id=job_id)
                    await self.locker.release(lock_name)
                    await self.job_queue.ack(job_id)
                    continue

                # Update job status to RUNNING
                self.collection.update_one(
                    {"_id": ObjectId(job_id)},
                    {
                        "$set": {
                            "status": JobStatus.RUNNING.value,
                            "started_at": datetime.utcnow().isoformat(),
                            "updated_at": datetime.utcnow().isoformat()
                        }
                    }
                )

                task = TASK_REGISTRY.get(task_type)
                
                if not task:
                    self.log.error("Task not found in registry", task_type=task_type, job_id=job_id)
                    # Update job status to FAILED
                    self.collection.update_one(
                        {"_id": ObjectId(job_id)},
                        {
                            "$set": {
                                "status": JobStatus.FAILED.value,
                                "error": f"Task type '{task_type}' not found in registry",
                                "completed_at": datetime.utcnow().isoformat(),
                                "updated_at": datetime.utcnow().isoformat()
                            }
                        }
                    )
                    await self.locker.release(lock_name)
                    await self.job_queue.ack(job_id)
                    continue

                # Submit CPU work to process pool
                future = loop.run_in_executor(
                    self.executor,
                    task.run,
                    payload
                )

                # Do not block consumer
                asyncio.create_task(
                    self._handle_result(job_id, lock_name, future)
                )

            except Exception as e:
                self.log.error("Error consuming job", job_id=job_id, error=str(e))
                await self.job_queue.ack(job_id)

    async def _handle_result(self, job_id, lock_name, future):
        try:
            result = await future
            self.log.info("Job completed", job_id=job_id, result=result, time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

            # Update job status to COMPLETED
            self.collection.update_one(
                {"_id": ObjectId(job_id)},
                {
                    "$set": {
                        "status": JobStatus.COMPLETED.value,
                        "result": result,
                        "completed_at": datetime.utcnow().isoformat(),
                        "updated_at": datetime.utcnow().isoformat()
                    }
                }
            )

        except Exception as e:
            self.log.error("Job failed", job_id=job_id, error=str(e), time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

            # Update job status to FAILED
            self.collection.update_one(
                {"_id": ObjectId(job_id)},
                {
                    "$set": {
                        "status": JobStatus.FAILED.value,
                        "error": str(e),
                        "completed_at": datetime.utcnow().isoformat(),
                        "updated_at": datetime.utcnow().isoformat()
                    }
                }
            )

        finally:
            # Always release lock and ack job
            await self.locker.release(lock_name)
            await self.job_queue.ack(job_id)
            self.log.info("Lock released and job acknowledged", job_id=job_id, lock_name=lock_name)