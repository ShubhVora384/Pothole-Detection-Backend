import cv2
import tempfile
import os
import uuid
import subprocess

from app.services.model_loader import model

os.makedirs("/home/shubh/projects/Pothole-detection/backend/app/app/outputs/processed_videos", exist_ok=True)

FRAME_SKIP = 5
INFER_SIZE = 416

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

    seen_ids = set()       # tracks unique pothole IDs across all frames
    last_results = []
    frame_count = 0
    confidence_sum = 0
    confidence_count = 0
    severity_counts = {
        "low": 0,
        "medium": 0,
        "high": 0
    }

    max_severity_rank = 0  
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1

        if frame_count % FRAME_SKIP == 0:
            small_frame = cv2.resize(frame, (INFER_SIZE, INFER_SIZE))

            # Use track() instead of __call__() — persists IDs across frames
            last_results = model.track(small_frame, persist=True, verbose=False)

            for result in last_results:
                if result.boxes.id is None:
                    continue  # no track ID assigned yet, skip

                for box, track_id in zip(result.boxes, result.boxes.id.int().tolist()):

                    if track_id not in seen_ids:

                        seen_ids.add(track_id)

                        confidence = float(box.conf[0])
                        confidence_sum += confidence
                        confidence_count += 1

                        # ---------- NEW SEVERITY LOGIC ----------

                        x1, y1, x2, y2 = box.xyxy[0]

                        # scale to original frame
                        x1 = int(x1 * width / INFER_SIZE)
                        y1 = int(y1 * height / INFER_SIZE)
                        x2 = int(x2 * width / INFER_SIZE)
                        y2 = int(y2 * height / INFER_SIZE)

                        box_area = (x2 - x1) * (y2 - y1)
                        frame_area = width * height

                        area_ratio = box_area / frame_area

                        severity = classify_severity(area_ratio)

                        severity_counts[severity] += 1

                        if severity == "medium":
                            max_severity_rank = max(max_severity_rank, 1)
                        elif severity == "high":
                            max_severity_rank = max(max_severity_rank, 2)


        # Draw boxes on every frame for smooth video
        if return_video:
            for result in last_results:
                if result.boxes.id is None:
                    continue

                for box, track_id in zip(result.boxes, result.boxes.id.int().tolist()):
                    x1, y1, x2, y2 = box.xyxy[0]
                    x1 = int(x1 * width / INFER_SIZE)
                    y1 = int(y1 * height / INFER_SIZE)
                    x2 = int(x2 * width / INFER_SIZE)
                    y2 = int(y2 * height / INFER_SIZE)

                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(
                        frame,
                        f"#{track_id} {float(box.conf[0]):.0%}",
                        (x1, y1 - 8),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2
                    )
            out.write(frame)

    cap.release()
    out.release()
    os.remove(temp_input.name)

    subprocess.run([
        "ffmpeg", "-y",
        "-i", raw_output_path,
        "-vcodec", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-movflags", "+faststart",
        output_path
    ], check=True)
    os.remove(raw_output_path)

    avg_confidence = (
        confidence_sum / confidence_count
        if confidence_count > 0 else 0
    )

    severity_label = ["low", "medium", "high"][max_severity_rank]

    stats = {
        "pothole_count": len(seen_ids),
        "frames_processed": frame_count,
        "average_confidence": round(avg_confidence, 3),

        "severity_distribution": severity_counts,
        "max_severity": severity_label
    }


    if not return_video:
        return None, stats

    with open(output_path, "rb") as f:
        processed_video = f.read()

    return processed_video, stats, output_path

def classify_severity(box_area_ratio: float):
    """
    box_area_ratio = pothole_area / frame_area
    thresholds are experimental and can be tuned later
    """

    if box_area_ratio < 0.01:
        return "low"
    elif box_area_ratio < 0.03:
        return "medium"
    else:
        return "high"
