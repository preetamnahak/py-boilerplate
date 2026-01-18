"""On-demand inference service."""
import asyncio
from fastapi import HTTPException
import structlog
from tasks.basiccalc import BasicCalc


log = structlog.get_logger()


# Task registry for on-demand inference
TASK_REGISTRY = {
    "BasicCalc": BasicCalc()
}


class OnDemandService:
    
    @staticmethod
    async def execute_task(task_name: str, params: dict) -> dict:
        """Execute task synchronously in thread pool and return result."""
        
        # Get task from registry
        task = TASK_REGISTRY.get(task_name)
        
        if not task:
            log.error("Task not found in registry", task_name=task_name)
            raise HTTPException(
                status_code=404,
                detail=f"Task '{task_name}' not found in registry. Available tasks: {list(TASK_REGISTRY.keys())}"
            )
        
        log.info("Executing on-demand task", task_name=task_name, params=params)
        
        try:
            # Run task in thread pool to avoid blocking the event loop
            loop = asyncio.get_event_loop()
            # task.run() expects a dict and returns a dict
            result_dict = await loop.run_in_executor(None, task.run, params)
            
            log.info("On-demand task completed", task_name=task_name, result=result_dict)
            
            return result_dict
            
        except Exception as e:
            log.error("Task execution failed", task_name=task_name, error=str(e))
            raise HTTPException(status_code=500, detail=f"Task execution failed: {str(e)}")
