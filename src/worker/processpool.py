from concurrent.futures import ProcessPoolExecutor
import os
import logging
import structlog
from telemetry.log_config import configure_structlog


MAX_WORKERS = os.cpu_count()


def _init_worker(log_level):
    """Initialize each worker process with structlog configuration"""
    configure_structlog(log_level)


class ProcessPool:
    log = structlog.get_logger()
    _executor = None

    @classmethod
    def initialize(cls, log_level=logging.INFO):
        """Initialize the process pool with the given log level"""
        if cls._executor is None:
            cls._executor = ProcessPoolExecutor(
                max_workers=MAX_WORKERS,
                initializer=_init_worker,
                initargs=(log_level,)
            )
            cls.log.info(f"ProcessPool initialized with {MAX_WORKERS} workers")

    @classmethod
    def get_executor(cls):
        if cls._executor is None:
            cls.initialize()
        return cls._executor
