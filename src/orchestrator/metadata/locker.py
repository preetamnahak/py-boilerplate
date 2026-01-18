import uuid
import asyncio
from conn.cache_connection import CacheConnection


class Locker:

    _instance = None

    ACQUIRE_SCRIPT = """
    if redis.call("SET", KEYS[1], ARGV[1], "NX", "PX", ARGV[2]) then
        return 1
    else
        return 0
    end
    """

    RELEASE_SCRIPT = """
    if redis.call("GET", KEYS[1]) == ARGV[1] then
        return redis.call("DEL", KEYS[1])
    else
        return 0
    end
    """

    REFRESH_SCRIPT = """
    if redis.call("GET", KEYS[1]) == ARGV[1] then
        return redis.call("PEXPIRE", KEYS[1], ARGV[2])
    else
        return 0
    end
    """

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init()
        return cls._instance

    def _init(self):
        self.redis = CacheConnection.get_connection()

        # SINGLE OWNER ID FOR THIS PROCESS
        self.owner_id = str(uuid.uuid4())

        # Active locks set
        self._active_locks = set()

        # lock_key -> watchdog task
        self._watchdogs = {}

    # -----------------------
    # Public API
    # -----------------------

    async def acquire(
        self,
        lock_name: str,
        ttl_ms=30000,
        watchdog_interval=5
    ) -> bool:

        lock_key = f"{lock_name}#LOCK"

        result = await self.redis.eval(
            self.ACQUIRE_SCRIPT,
            1,
            lock_key,
            self.owner_id,
            ttl_ms
        )

        if result == 1:
            self._active_locks.add(lock_key)

            self._start_watchdog(
                lock_key,
                ttl_ms,
                watchdog_interval
            )

            return True

        return False

    async def release(self, lock_name: str) -> bool:

        lock_key = f"{lock_name}#LOCK"

        if lock_key not in self._active_locks:
            return False

        result = await self.redis.eval(
            self.RELEASE_SCRIPT,
            1,
            lock_key,
            self.owner_id
        )

        if result == 1:
            self._active_locks.discard(lock_key)
            self._stop_watchdog(lock_key)
            return True

        return False

    async def refresh(self, lock_name: str, ttl_ms=30000) -> bool:

        lock_key = f"{lock_name}#LOCK"

        if lock_key not in self._active_locks:
            return False

        return await self.redis.eval(
            self.REFRESH_SCRIPT,
            1,
            lock_key,
            self.owner_id,
            ttl_ms
        ) == 1

    # -----------------------
    # Watchdog Logic
    # -----------------------

    def _start_watchdog(self, lock_key, ttl_ms, interval):

        if lock_key in self._watchdogs:
            return

        async def _watchdog_loop():
            try:
                while True:
                    await asyncio.sleep(interval)

                    if lock_key not in self._active_locks:
                        break

                    await self.redis.eval(
                        self.REFRESH_SCRIPT,
                        1,
                        lock_key,
                        self.owner_id,
                        ttl_ms
                    )

            except asyncio.CancelledError:
                pass

        task = asyncio.create_task(_watchdog_loop())
        self._watchdogs[lock_key] = task

    def _stop_watchdog(self, lock_key):

        task = self._watchdogs.pop(lock_key, None)

        if task:
            task.cancel()
