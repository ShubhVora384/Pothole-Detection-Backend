from fastapi import APIRouter
from app.api.api_v1.endpoints import detection

api_router = APIRouter()
api_router.include_router(detection.router, prefix="/detection", tags=["Pothole Detection"])