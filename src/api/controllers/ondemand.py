"""On-demand inference controller."""
from fastapi import HTTPException
from api.services.ondemand import OnDemandService
from api.dto.ondemand import InferRequest, InferResponse
import structlog


log = structlog.get_logger()


class OnDemandController:
    
    @staticmethod
    async def execute(request: InferRequest) -> InferResponse:
        """Handle on-demand execution request."""
        try:
            task_name = request.task_name
            params = request.params
            
            log.info("On-demand execution requested", task_name=task_name, params=params)
            
            # Execute task and return result
            result = await OnDemandService.execute_task(task_name, params)
            
            return InferResponse(
                success=True,
                task_name=task_name,
                result=result
            )
            
        except HTTPException:
            raise
        except Exception as e:
            log.error("On-demand inference failed", task_name=request.task_name, error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
