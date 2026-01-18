"""FastAPI server initialization."""

import sys
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import structlog
import threading

from api.routes import health, job_metadata, ondemand


log = structlog.get_logger()


class APIServer:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, configuration=None):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    if configuration is None:
                        log.error("configuration is None, exiting application")
                        sys.exit(3)

                    instance = super().__new__(cls)
                    # Attach config
                    instance.config = configuration
                    # Create FastAPI app
                    instance.app = instance._create_app()

                    cls._instance = instance

        return cls._instance

    def _create_lifespan(self):
        """Create lifespan context manager."""
        @asynccontextmanager
        async def lifespan(app: FastAPI):
            """Handle startup and shutdown events."""
            log.info("FastAPI server starting")
            # TODO: init redis, db pools, job queues here
            yield
            # TODO: cleanup resources
            log.info("FastAPI server shutting down")
        
        return lifespan

    def _create_app(self) -> FastAPI:
        """Create and configure FastAPI application."""

        app = FastAPI(
            title="Uptime ML Atlas",
            description="ML Job Processing API",
            version=self.config.get("meta", {}).get("version", "1.0.0"),
            lifespan=self._create_lifespan(),
            docs_url="/api/docs",
            redoc_url="/api/redoc",
            openapi_url="/api/openapi.json"
        )

        # CORS
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        # Routes
        app.include_router(health.router, prefix="/api/v1", tags=["health"])
        app.include_router(job_metadata.router, prefix="/api/v1", tags=["jobs"])
        app.include_router(ondemand.router, prefix="/api/v1/ondemand", tags=["ondemand"])

        log.info("FastAPI app configured")

        return app

    async def start(self):
        """Start API server."""

        log.info("Starting API server")

        config = uvicorn.Config(
            app=self.app,
            host=self.config.get("api", {}).get("host", "0.0.0.0"),
            port=self.config.get("api", {}).get("port", 8000),
            loop="asyncio",
            log_level=self.config.get("log", {}).get("level", "info").lower(),
            reload=False   # IMPORTANT for singleton
        )

        server = uvicorn.Server(config)

        await server.serve()
