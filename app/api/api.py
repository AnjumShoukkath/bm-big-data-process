from fastapi import APIRouter
from app.api.v1.endpoints import submission, status, extraction

api_router = APIRouter()

api_router.include_router(submission.router, prefix="/jobs", tags=["jobs"])
api_router.include_router(extraction.router, prefix="/jobs", tags=["jobs"])
api_router.include_router(status.router, prefix="/jobs", tags=["jobs"])
