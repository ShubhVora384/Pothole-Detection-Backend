import os
from fastapi import APIRouter, HTTPException, UploadFile, File, Request, Form
from fastapi.responses import Response, FileResponse, JSONResponse, StreamingResponse
from app.crud.video_detection_crud import video_detection_crud

router = APIRouter()


@router.post("/detect")
async def detect_video(
    file: UploadFile = File(...),
    city: str = Form(None),
    area: str = Form(None)
):
    video_bytes = await file.read()

    video_id, video, stats = await video_detection_crud.detect_video_crud(
        video_bytes,
        city,
        area
    )

    return JSONResponse(
        content={
            "video_id": video_id,
            "stats": stats,
            "location": {
                "city": city,
                "area": area
            }
        }
    )


@router.get("/{video_id}/stats")
async def get_video_stats(video_id: str):

    stats = await video_detection_crud.get_video_stats_crud(video_id)

    if not stats:
        raise HTTPException(status_code=404, detail="Stats not found")

    return stats


@router.get("/all_videos")
def get_all_videos():
    print("Getting all videos from endpoint")
    videos = video_detection_crud.get_all_videos_crud()

    return videos

@router.get("/{video_id}")
async def get_processed_video(video_id: str, request: Request):
    path = await video_detection_crud.get_video_path_crud(video_id)
    if not path or not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Video not found")
    
    file_size = os.path.getsize(path)
    range_header = request.headers.get("Range")
    
    if range_header:
        # Parse range header e.g. "bytes=0-1023"
        range_val = range_header.strip().replace("bytes=", "")
        start, end = range_val.split("-")
        start = int(start)
        end = int(end) if end else file_size - 1
        chunk_size = end - start + 1
        
        def iter_file():
            with open(path, "rb") as f:
                f.seek(start)
                remaining = chunk_size
                while remaining > 0:
                    data = f.read(min(8192, remaining))
                    if not data:
                        break
                    remaining -= len(data)
                    yield data
        
        return StreamingResponse(
            iter_file(),
            status_code=206,
            media_type="video/mp4",
            headers={
                "Content-Range": f"bytes {start}-{end}/{file_size}",
                "Accept-Ranges": "bytes",
                "Content-Length": str(chunk_size),
            }
        )
    
    # No range header — serve full file
    def iter_full():
        with open(path, "rb") as f:
            while chunk := f.read(8192):
                yield chunk
    
    return StreamingResponse(
        iter_full(),
        media_type="video/mp4",
        headers={
            "Accept-Ranges": "bytes",
            "Content-Length": str(file_size),
        }
    )

@router.get("/analytics/overview")
def analytics_overview():
    return video_detection_crud.get_analytics_overview_crud()

@router.get("/analytics/area")
def get_area_analytics():
    return video_detection_crud.get_area_analytics_crud()
