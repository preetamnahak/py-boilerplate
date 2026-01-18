"""Health check controller."""
from fastapi import HTTPException
from api.services.health import HealthService
import structlog


log = structlog.get_logger()


class HealthController:
    
    @staticmethod
    async def get_health() -> dict:
        """Handle basic health check request."""
        try:
            health = await HealthService.get_health()
            return health.to_dict()
        except Exception as e:
            log.error("Health check failed", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    @staticmethod
    async def get_detailed_health() -> dict:
        """Handle detailed health check request with dependencies."""
        try:
            health = await HealthService.get_detailed_health()
            return health.to_dict()
        except Exception as e:
            log.error("Detailed health check failed", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
