"""Health check routes."""
from fastapi import APIRouter
from api.controllers.health import HealthController


router = APIRouter()


@router.get("/health")
async def health():
    """Basic health check endpoint."""
    return await HealthController.get_health()


@router.get("/health/detailed")
async def detailed_health():
    """Detailed health check with dependencies."""
    return await HealthController.get_detailed_health()
