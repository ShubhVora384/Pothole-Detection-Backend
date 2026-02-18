import cv2
import numpy as np
from app.services.model_loader import model


def detect_potholes(image_bytes):

    # Convert bytes to numpy image
    nparr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    # Run detection
    results = model(image)

    pothole_count = 0

    # Draw bounding boxes
    for result in results:
        boxes = result.boxes

        for box in boxes:
            pothole_count += 1

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            cv2.rectangle(
                image,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

    # Encode image back to bytes
    _, img_encoded = cv2.imencode(".jpg", image)

    return img_encoded.tobytes(), pothole_count
