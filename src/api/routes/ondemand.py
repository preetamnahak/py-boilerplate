"""On-demand inference routes."""
from fastapi import APIRouter
from api.controllers.ondemand import OnDemandController
from api.dto.ondemand import InferRequest, InferResponse


router = APIRouter()


@router.post("/execute", response_model=InferResponse)
async def execute(request: InferRequest) -> InferResponse:
    """
    Execute task synchronously and return result immediately.
    
    This endpoint runs the task in a thread pool and waits for the result.
    Use this for quick inference tasks that need immediate response.
    """
    return await OnDemandController.execute(request)
