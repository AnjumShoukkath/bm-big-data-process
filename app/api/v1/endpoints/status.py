from fastapi import APIRouter, HTTPException
from app.storage.memory_store import job_store
from app.models.job import JobResult

router = APIRouter()

@router.get("/{job_id}", response_model=JobResult)
async def get_job_status(job_id: str):
    job = await job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
