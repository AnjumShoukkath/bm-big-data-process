from typing import Dict, Any, Optional
from app.models.job import JobResult, JobStatus
import asyncio

class MemoryStore:
    def __init__(self):
        self._jobs: Dict[str, JobResult] = {}
        self._lock = asyncio.Lock()

    async def create_job(self, job_id: str):
        async with self._lock:
            self._jobs[job_id] = JobResult(
                job_id=job_id,
                status=JobStatus.PENDING
            )

    async def get_job(self, job_id: str) -> Optional[JobResult]:
        return self._jobs.get(job_id)

    async def update_job(self, job_id: str, updates: Dict[str, Any]):
        async with self._lock:
            if job_id in self._jobs:
                job = self._jobs[job_id]
                updated_data = job.model_dump()
                updated_data.update(updates)
                self._jobs[job_id] = JobResult(**updated_data)

job_store = MemoryStore()
