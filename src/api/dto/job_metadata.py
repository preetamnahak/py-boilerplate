"""Job metadata DTOs."""
from dataclasses import dataclass, field
from typing import Dict, Optional, Any, List
from datetime import datetime
from enum import Enum


class JobStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class JobType(str, Enum):
    TRAINING = "TRAINING"
    INFERENCE = "INFERENCE"
    FEATURE_GENERATION = "FEATURE_GENERATION"


@dataclass
class CreateJobRequest:
    job_type: str
    task_name: str
    params: Dict[str, Any]
    user_id: Optional[str] = None
    tags: Optional[List[str]] = None
    
    def to_dict(self) -> dict:
        return {
            "job_type": self.job_type,
            "task_name": self.task_name,
            "params": self.params,
            "user_id": self.user_id,
            "tags": self.tags or []
        }


@dataclass
class UpdateJobRequest:
    status: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> dict:
        data = {}
        if self.status:
            data["status"] = self.status
        if self.result:
            data["result"] = self.result
        if self.error:
            data["error"] = self.error
        if self.metadata:
            data["metadata"] = self.metadata
        return data


@dataclass
class JobMetadata:
    job_id: str
    job_type: str
    task_name: str
    status: str
    params: Dict[str, Any]
    created_at: str
    updated_at: str
    user_id: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "job_type": self.job_type,
            "task_name": self.task_name,
            "status": self.status,
            "params": self.params,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "user_id": self.user_id,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "result": self.result,
            "error": self.error,
            "tags": self.tags or [],
            "metadata": self.metadata or {}
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'JobMetadata':
        return JobMetadata(
            job_id=str(data.get("_id", data.get("job_id"))),
            job_type=data["job_type"],
            task_name=data["task_name"],
            status=data["status"],
            params=data["params"],
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            user_id=data.get("user_id"),
            started_at=data.get("started_at"),
            completed_at=data.get("completed_at"),
            result=data.get("result"),
            error=data.get("error"),
            tags=data.get("tags", []),
            metadata=data.get("metadata", {})
        )


@dataclass
class JobListResponse:
    jobs: List[JobMetadata]
    total: int
    page: int
    page_size: int
    
    def to_dict(self) -> dict:
        return {
            "jobs": [job.to_dict() for job in self.jobs],
            "total": self.total,
            "page": self.page,
            "page_size": self.page_size
        }
