from fastapi import APIRouter
from app.api.api_v1.endpoints import detection, video_detection

api_router = APIRouter()
api_router.include_router(detection.router, prefix="/detection", tags=["Pothole Detection"])
api_router.include_router(video_detection.router, prefix="/video", tags=["Video Detection"])