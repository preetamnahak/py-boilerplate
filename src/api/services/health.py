"""Health check service."""
from datetime import datetime
from api.dto.health import HealthResponse, DependencyStatus
from conn.cache_connection import CacheConnection
from conn.mongo_connection import MongoConnection
import structlog


log = structlog.get_logger()


class HealthService(object):
    SERVICE_NAME = "uptime_ml_atlas"
    VERSION = "1.0.0"
    
    @staticmethod
    async def get_health() -> HealthResponse:
        log.info("Getting basic health status")
        """Get basic health status."""
        return HealthResponse(
            status="healthy",
            timestamp=datetime.utcnow().isoformat(),
            service=HealthService.SERVICE_NAME,
            version=HealthService.VERSION
        )
    
    @staticmethod
    async def get_detailed_health() -> HealthResponse:
        log.info("Getting detailed health status")
        """Get detailed health with dependency checks."""
        dependencies = {}
        
        # Check Redis
        redis_status = await HealthService._check_redis()
        dependencies["redis"] = redis_status.status
        
        # Check MongoDB
        mongo_status = await HealthService._check_mongodb()
        dependencies["mongodb"] = mongo_status.status
        
        overall_status = "healthy" if all(
            status == "up" for status in dependencies.values()
        ) else "degraded"
        
        return HealthResponse(
            status=overall_status,
            timestamp=datetime.utcnow().isoformat(),
            service=HealthService.SERVICE_NAME,
            version=HealthService.VERSION,
            dependencies=dependencies
        )
    
    @staticmethod
    async def _check_redis() -> DependencyStatus:
        """Check Redis connection."""
        try:
            cache = CacheConnection.get_connection()
            if cache is not None:
                # Redis ping() is synchronous, not async
                cache.ping()
                return DependencyStatus(name="redis", status="up")
            return DependencyStatus(name="redis", status="down", message="Not connected")
        except Exception as e:
            log.error("Redis health check failed", error=str(e))
            return DependencyStatus(name="redis", status="down", message=str(e))
    
    @staticmethod
    async def _check_mongodb() -> DependencyStatus:
        """Check MongoDB connection."""
        try:
            db = MongoConnection.get_database()
            if db is not None:
                # Ping MongoDB
                db.command('ping')
                return DependencyStatus(name="mongodb", status="up")
            return DependencyStatus(name="mongodb", status="down", message="Not connected")
        except Exception as e:
            log.error("MongoDB health check failed", error=str(e))
            return DependencyStatus(name="mongodb", status="down", message=str(e))