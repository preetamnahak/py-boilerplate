from conn.cache_connection import CacheConnection
import structlog


class JobQueue(object):
    log = structlog.get_logger()

    PUSH_SCRIPT = """
    if redis.call("SISMEMBER", KEYS[2], ARGV[1]) == 1 then
        return 0
    else
        redis.call("SADD", KEYS[2], ARGV[1])
        redis.call("LPUSH", KEYS[1], ARGV[1])
        return 1
    end
    """

    def __init__(self, name: str):
        self.redis = CacheConnection.get_connection()

        self.queue_key = f"{name}:queue"
        self.dedup_key = f"{name}:dedup"

    async def push(self, job_id: str) -> bool:
        """
        Returns:
        True  -> inserted
        False -> duplicate ignored
        """

        result = await self.redis.eval(
            self.PUSH_SCRIPT,
            2,
            self.queue_key,
            self.dedup_key,
            job_id
        )
        self.log.info(f"Job {job_id} pushed to queue", result=result)
        return result == 1

    async def pop(self, timeout=5) -> str | None:
        """
        Blocking pop
        """
        result = await self.redis.brpop(
            self.queue_key,
            timeout=timeout
        )

        if result:
            _, job_id = result
            return job_id

        return None

    async def ack(self, job_id: str):
        """
        Remove from dedup set AFTER successful processing
        Allows retry if job is re-added
        """
        await self.redis.srem(self.dedup_key, job_id)
