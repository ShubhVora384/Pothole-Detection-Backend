import cv2
import tempfile
import os
import uuid
import subprocess

from app.services.model_loader import model

os.makedirs("/home/shubh/projects/Pothole-detection/backend/app/app/outputs/processed_videos", exist_ok=True)

def process_video(video_bytes, return_video=True):

    temp_input = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    temp_input.write(video_bytes)
    temp_input.close()

    raw_output_path = f"/home/shubh/projects/Pothole-detection/backend/app/app/outputs/processed_videos/{uuid.uuid4()}_raw.mp4"
    output_path = raw_output_path.replace("_raw.mp4", ".mp4")

    cap = cv2.VideoCapture(temp_input.name)

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(raw_output_path, fourcc, fps, (width, height))

    total_potholes = 0
    frame_count = 0
    confidence_sum = 0
    confidence_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        results = model(frame)

        for result in results:
            for box in result.boxes:
                total_potholes += 1

                confidence = float(box.conf[0])
                confidence_sum += confidence
                confidence_count += 1

                if return_video:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

        if return_video:
            out.write(frame)

    cap.release()
    out.release()
    os.remove(temp_input.name)

    # Re-encode to H.264 for browser compatibility
    subprocess.run([
        "ffmpeg", "-y",
        "-i", raw_output_path,
        "-vcodec", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-movflags", "+faststart",
        output_path
    ], check=True)
    os.remove(raw_output_path)  # clean up the raw opencv file

    avg_confidence = (
        confidence_sum / confidence_count
        if confidence_count > 0 else 0
    )

    stats = {
        "pothole_count": total_potholes,
        "frames_processed": frame_count,
        "average_confidence": round(avg_confidence, 3)
    }

    if not return_video:
        return None, stats

    with open(output_path, "rb") as f:
        processed_video = f.read()

    return processed_video, stats, output_path