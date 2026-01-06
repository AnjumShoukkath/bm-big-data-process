from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict
from enum import Enum
from datetime import datetime
import uuid

class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class JobRequest(BaseModel):
    text_content: Optional[str] = None
    rows: Optional[List[str]] = None  # If passing raw rows
    metadata: Optional[Dict[str, Any]] = None
    mode: str = "summary"

class JobResponse(BaseModel):
    job_id: str
    status: JobStatus
    created_at: datetime

class JobResult(BaseModel):
    job_id: str
    status: JobStatus
    summary: Optional[str] = None
    structured_output: Optional[Dict[str, Any]] = None
    processed_chunks: int = 0
    total_chunks: int = 0
    error: Optional[str] = None
