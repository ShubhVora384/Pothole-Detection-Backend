from fastapi import APIRouter, UploadFile, File
from fastapi.responses import Response, FileResponse
from app.storage.video_store import video_store
from app.crud.video_detection_crud import video_detection_crud

router = APIRouter()


@router.post("/detect")
async def detect_video(file: UploadFile = File(...)):

    video_bytes = await file.read()

    video_id, video, stats = await video_detection_crud.detect_video_crud(video_bytes)

    headers = {
        "X-Video-ID": video_id,
        "X-Pothole-Count": str(stats["pothole_count"])
    }

    return Response(
        content=video,
        media_type="video/mp4",
        headers=headers
    )

@router.get("/{video_id}/stats")
async def get_video_stats(video_id: str):

    stats = await video_detection_crud.get_video_stats_crud(video_id)

    if not stats:
        return {"error": "Stats not found"}

    return stats

@router.get("/{video_id}")
async def get_processed_video(video_id: str):

    path = await video_detection_crud.get_video_path_crud(video_id)

    if not path:
        return {"error": "Video not found"}

    return FileResponse(path, media_type="video/mp4")

@router.get("/all_videos")
def get_all_videos():
    print("Getting all videos from endpoint")
    videos = video_detection_crud.get_all_videos_crud()

    return videos
