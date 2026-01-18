"""Job metadata service."""
from datetime import datetime
from typing import Optional
from bson import ObjectId
import structlog

from api.dto.job_metadata import (
    JobMetadata, CreateJobRequest, UpdateJobRequest, 
    JobListResponse, JobStatus
)
from conn.mongo_connection import MongoConnection


log = structlog.get_logger()


class JobMetadataService:
    """Service for job metadata operations using MongoDB."""
    
    COLLECTION_NAME = "job_metadata"
    
    @staticmethod
    def _get_collection():
        """Get MongoDB collection for job metadata."""
        try:
            # Get collection name from config or use default
            collection = MongoConnection.get_collection(JobMetadataService.COLLECTION_NAME)
            if collection is None:
                raise Exception("MongoDB collection not available")
            return collection
        except Exception as e:
            log.error("Failed to get MongoDB collection", error=str(e))
            raise
    
    @staticmethod
    async def create_job(request: CreateJobRequest) -> JobMetadata:
        """Create a new job metadata entry."""
        collection = JobMetadataService._get_collection()
        
        now = datetime.utcnow().isoformat()
        job_doc = {
            "job_type": request.job_type,
            "task_name": request.task_name,
            "status": JobStatus.PENDING.value,
            "params": request.params,
            "user_id": request.user_id,
            "tags": request.tags or [],
            "created_at": now,
            "updated_at": now,
            "started_at": None,
            "completed_at": None,
            "result": None,
            "error": None,
            "metadata": {}
        }
        
        result = collection.insert_one(job_doc)
        job_doc["_id"] = result.inserted_id
        
        log.info("Created job in MongoDB", job_id=str(result.inserted_id), job_type=request.job_type)
        
        return JobMetadata.from_dict(job_doc)
    
    @staticmethod
    async def get_job(job_id: str) -> Optional[JobMetadata]:
        """Get job by ID."""
        collection = JobMetadataService._get_collection()
        
        try:
            job_doc = collection.find_one({"_id": ObjectId(job_id)})
            if not job_doc:
                log.info("Job not found", job_id=job_id)
                return None
            
            log.info("Retrieved job", job_id=job_id)
            return JobMetadata.from_dict(job_doc)
        except Exception as e:
            log.error("Failed to get job", job_id=job_id, error=str(e))
            return None
    
    @staticmethod
    async def update_job(job_id: str, request: UpdateJobRequest) -> Optional[JobMetadata]:
        """Update job metadata."""
        collection = JobMetadataService._get_collection()
        
        update_data = {"updated_at": datetime.utcnow().isoformat()}
        
        if request.status:
            update_data["status"] = request.status
            if request.status == JobStatus.RUNNING.value:
                update_data["started_at"] = datetime.utcnow().isoformat()
            elif request.status in [JobStatus.COMPLETED.value, JobStatus.FAILED.value, JobStatus.CANCELLED.value]:
                update_data["completed_at"] = datetime.utcnow().isoformat()
        
        if request.result:
            update_data["result"] = request.result
        
        if request.error:
            update_data["error"] = request.error
        
        if request.metadata:
            update_data["metadata"] = request.metadata
        
        try:
            result = collection.find_one_and_update(
                {"_id": ObjectId(job_id)},
                {"$set": update_data},
                return_document=True
            )
            
            if not result:
                log.info("Job not found for update", job_id=job_id)
                return None
            
            log.info("Updated job", job_id=job_id, status=request.status)
            return JobMetadata.from_dict(result)
        except Exception as e:
            log.error("Failed to update job", job_id=job_id, error=str(e))
            return None
    
    @staticmethod
    async def list_jobs(
        page: int = 1,
        page_size: int = 20,
        status: Optional[str] = None,
        job_type: Optional[str] = None,
        task_name: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> JobListResponse:
        """List jobs with pagination and filters."""
        collection = JobMetadataService._get_collection()
        
        query = {}
        if status:
            query["status"] = status
        if job_type:
            query["job_type"] = job_type
        if task_name:
            query["task_name"] = task_name
        if user_id:
            query["user_id"] = user_id
        
        total = collection.count_documents(query)
        skip = (page - 1) * page_size
        
        cursor = collection.find(query).sort("created_at", -1).skip(skip).limit(page_size)
        jobs = [JobMetadata.from_dict(doc) for doc in cursor]
        
        log.info("Listed jobs", total=total, page=page, filters=query)
        
        return JobListResponse(
            jobs=jobs,
            total=total,
            page=page,
            page_size=page_size
        )
    
    @staticmethod
    async def delete_job(job_id: str) -> bool:
        """Delete job by ID."""
        collection = JobMetadataService._get_collection()
        
        try:
            result = collection.delete_one({"_id": ObjectId(job_id)})
            if result.deleted_count > 0:
                log.info("Deleted job", job_id=job_id)
                return True
            
            log.info("Job not found for deletion", job_id=job_id)
            return False
        except Exception as e:
            log.error("Failed to delete job", job_id=job_id, error=str(e))
            return False
