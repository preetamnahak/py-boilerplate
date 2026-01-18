"""
Pydantic models for BasicCalc task
"""

from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional


class BasicCalcParams(BaseModel):
    """
    Parameters for basic calculation task
    """
    model_config = ConfigDict(strict=False)
    
    nums: List[float] = Field(..., description="List of numbers to calculate")
    opr: str = Field(..., description="Operation to perform: '+' or '*'")


class BasicCalcResult(BaseModel):
    """
    Result from basic calculation task
    """
    model_config = ConfigDict(strict=False)
    
    sum: Optional[float] = Field(None, description="Sum of numbers")
    product: Optional[float] = Field(None, description="Product of numbers")
    status: Optional[str] = Field(None, description="Status message")
