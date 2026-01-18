import asyncio
from datetime import datetime
import structlog
from orchestrator.metadata.queue import JobQueue
from conn.mongo_connection import MongoConnection
from api.dto.job_metadata import JobStatus


class Scheduler(object):

    log = structlog.get_logger()

    def __init__(self, job_queue: JobQueue, config: dict):
        self.job_queue = job_queue
        self.collection = MongoConnection.get_collection("job_metadata")
        self.poll_interval = config.get("orchestrator", {}).get("scheduler", {}).get("poll_interval_seconds", 5)

    async def poll_db(self):
        """
        Poll MongoDB for PENDING jobs and push them to the queue
        """
        while True:
            try:
                self.log.info("Scheduler polling DB for PENDING jobs...")

                # Find all PENDING jobs
                pending_jobs = self.collection.find(
                    {"status": JobStatus.PENDING.value},
                    {"_id": 1}  # Only fetch _id field
                ).limit(100)  # Limit batch size

                jobs_pushed = 0
                for job_doc in pending_jobs:
                    job_id = str(job_doc["_id"])
                    
                    # Push to queue (returns True if inserted, False if duplicate)
                    pushed = await self.job_queue.push(job_id)
                    
                    if pushed:
                        jobs_pushed += 1
                        self.log.info(
                            "Job scheduled",
                            job_id=job_id,
                            time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        )

                if jobs_pushed > 0:
                    self.log.info(f"Scheduled {jobs_pushed} jobs")

            except Exception as e:
                self.log.error("Error polling DB", error=str(e))

            # Poll based on config
            await asyncio.sleep(self.poll_interval)
