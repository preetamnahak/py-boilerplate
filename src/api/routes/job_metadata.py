"""Job metadata routes."""
from fastapi import APIRouter, Query, Body
from api.controllers.job_metadata import JobMetadataController


router = APIRouter()


@router.post("/jobs", status_code=201)
async def create_job(data: dict = Body(...)):
    """Create a new job."""
    return await JobMetadataController.create_job(data)


@router.get("/jobs")
async def list_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str = Query(None),
    job_type: str = Query(None),
    task_name: str = Query(None),
    user_id: str = Query(None)
):
    """List jobs with pagination and filters."""
    return await JobMetadataController.list_jobs(
        page=page,
        page_size=page_size,
        status=status,
        job_type=job_type,
        task_name=task_name,
        user_id=user_id
    )


@router.get("/jobs/{job_id}")
async def get_job(job_id: str):
    """Get job by ID."""
    return await JobMetadataController.get_job(job_id)


@router.put("/jobs/{job_id}")
@router.patch("/jobs/{job_id}")
async def update_job(job_id: str, data: dict = Body(...)):
    """Update job metadata."""
    return await JobMetadataController.update_job(job_id, data)


@router.delete("/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete job by ID."""
    return await JobMetadataController.delete_job(job_id)
