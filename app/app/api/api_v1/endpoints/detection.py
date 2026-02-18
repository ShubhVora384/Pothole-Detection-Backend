from fastapi import APIRouter, UploadFile, File
from fastapi.responses import Response
# from app.services.detection_service import detect_potholes
from app.crud.crud_detection import detection

router = APIRouter()


@router.post("/image")
async def detect_image(file: UploadFile = File(...)):

    image_bytes = await file.read()

    processed_image, pothole_count = detection.process_image_detection(image_bytes)

    headers = {
        "X-Pothole-Count": str(pothole_count)
    }

    return Response(
        content=processed_image,
        media_type="image/jpeg",
        headers=headers
    )
