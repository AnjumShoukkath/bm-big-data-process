from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.job import JobRequest, JobResponse, JobStatus
from app.services.orchestration.job_manager import job_manager
from datetime import datetime

router = APIRouter()

@router.post("/submit", response_model=JobResponse)
async def submit_job(request: JobRequest):
    if not request.text_content and not request.rows:
        raise HTTPException(status_code=400, detail="Either text_content or rows must be provided")
    request.mode = "summary" 
    job_id = await job_manager.submit_job(request)
    
    return JobResponse(
        job_id=job_id,
        status=JobStatus.PENDING,
        created_at=datetime.now()
    )
