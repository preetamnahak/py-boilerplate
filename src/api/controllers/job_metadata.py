"""Job metadata controller."""
from fastapi import HTTPException, Query
from api.services.job_metadata import JobMetadataService
from api.dto.job_metadata import CreateJobRequest, UpdateJobRequest
from pydantic import ValidationError
import structlog


log = structlog.get_logger()


class JobMetadataController:
    
    @staticmethod
    async def create_job(data: dict) -> dict:
        """Create a new job."""
        try:
            if not data.get("job_type"):
                raise HTTPException(status_code=400, detail="job_type is required")
            
            if not data.get("task_name"):
                raise HTTPException(status_code=400, detail="task_name is required")
            
            if not data.get("params"):
                raise HTTPException(status_code=400, detail="params is required")
            
            req = CreateJobRequest(
                job_type=data["job_type"],
                task_name=data["task_name"],
                params=data["params"],
                user_id=data.get("user_id"),
                tags=data.get("tags")
            )
            
            job = await JobMetadataService.create_job(req)
            return job.to_dict()
            
        except ValidationError as e:
            log.error("Validation error", error=str(e))
            raise HTTPException(status_code=400, detail={"error": "Validation failed", "details": e.errors()})
        except Exception as e:
            log.error("Failed to create job", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    @staticmethod
    async def get_job(job_id: str) -> dict:
        """Get job by ID."""
        try:
            job = await JobMetadataService.get_job(job_id)
            
            if not job:
                raise HTTPException(status_code=404, detail="Job not found")
            
            return job.to_dict()
            
        except HTTPException:
            raise
        except Exception as e:
            log.error("Failed to get job", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    @staticmethod
    async def update_job(job_id: str, data: dict) -> dict:
        """Update job metadata."""
        try:
            req = UpdateJobRequest(
                status=data.get("status"),
                result=data.get("result"),
                error=data.get("error"),
                metadata=data.get("metadata")
            )
            
            job = await JobMetadataService.update_job(job_id, req)
            
            if not job:
                raise HTTPException(status_code=404, detail="Job not found")
            
            return job.to_dict()
            
        except HTTPException:
            raise
        except Exception as e:
            log.error("Failed to update job", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    @staticmethod
    async def list_jobs(
        page: int = 1,
        page_size: int = 20,
        status: str = None,
        job_type: str = None,
        task_name: str = None,
        user_id: str = None
    ) -> dict:
        """List jobs with pagination and filters."""
        try:
            if page < 1:
                raise HTTPException(status_code=400, detail="page must be >= 1")
            
            if page_size < 1 or page_size > 100:
                raise HTTPException(status_code=400, detail="page_size must be between 1 and 100")
            
            result = await JobMetadataService.list_jobs(
                page=page,
                page_size=page_size,
                status=status,
                job_type=job_type,
                task_name=task_name,
                user_id=user_id
            )
            
            return result.to_dict()
            
        except HTTPException:
            raise
        except Exception as e:
            log.error("Failed to list jobs", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    @staticmethod
    async def delete_job(job_id: str) -> dict:
        """Delete job by ID."""
        try:
            success = await JobMetadataService.delete_job(job_id)
            
            if not success:
                raise HTTPException(status_code=404, detail="Job not found")
            
            return {"message": "Job deleted successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            log.error("Failed to delete job", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
