import sys
import logging
import yaml
import asyncio
import structlog
from orchestrator.scheduler import Scheduler
from orchestrator.consumer import Consumer
from orchestrator.metadata.queue import JobQueue
from telemetry.opentelemetry_tracer import OpenTelemetryTracer
from conn.cache_connection import CacheConnection
from conn.mongo_connection import MongoConnection
from worker.processpool import ProcessPool
from telemetry.log_config import configure_structlog, get_log_level_from_string
from api.server import APIServer


async def main(configuration: dict):

    job_queue = JobQueue(name=configuration["cache"]["queue"])

    scheduler = Scheduler(job_queue, configuration)
    consumer = Consumer(job_queue, configuration)
    # API server initialization
    api_server = APIServer(configuration=configuration)

    await asyncio.gather(
        scheduler.poll_db(),
        consumer.consume(),
        api_server.start()
    )


if __name__ == "__main__":
        # read the configuration file from current working directory
    configuration = {}
    try:
        with open("./config.yaml", "r") as yaml_file:
            configuration = yaml.load(yaml_file, Loader=yaml.FullLoader)
        if configuration is None:
            raise Exception("empty data in configuration file")
        print("configuration loaded from ./config.yaml")
    except Exception as e:
        print(f"error while loading the config.yaml: {e}")
        sys.exit(101)

    # configure structlog logger
    log_level = get_log_level_from_string(configuration["log"]["level"])

    configure_structlog(log_level)

    log = structlog.get_logger()

    log.debug("configuration loaded")
    log.debug("logger configured for global consumption")
    log.info(f"<<{configuration['meta']['id']}>> starting worker ...")

    # Initialize ProcessPool with the same log level
    ProcessPool.initialize(log_level)
    log.debug("ProcessPool initialized with worker log configuration")

    # open telemetry tracer initialization
    _ = OpenTelemetryTracer(configuration=configuration)
    log.debug("opentelemetry tracer initialized")

    # Cache connection initialization
    _ = CacheConnection(configuration=configuration)
    log.debug("cache connection initialized")

    # MongoDB connection initialization
    _ = MongoConnection(configuration=configuration)
    log.debug("MongoDB connection initialized")

    try:
        asyncio.run(main(configuration=configuration))
    except KeyboardInterrupt:
        print("Graceful shutdown")
