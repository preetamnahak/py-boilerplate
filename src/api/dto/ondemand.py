"""On-demand inference DTOs."""
from pydantic import BaseModel, Field
from typing import Dict, Any


class InferRequest(BaseModel):
    """Request model for on-demand inference."""
    task_name: str = Field(..., description="Name of the task to execute")
    params: Dict[str, Any] = Field(..., description="Task-specific payload data")



class InferResponse(BaseModel):
    """Response model for on-demand inference."""
    success: bool = Field(..., description="Whether the inference was successful")
    task_name: str = Field(..., description="Name of the executed task")
    result: Dict[str, Any] = Field(..., description="Task execution result")    
