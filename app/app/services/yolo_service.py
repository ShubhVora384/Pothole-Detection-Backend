import cv2
import os
import uuid
from app.core.model_loader import model

OUTPUT_FOLDER = "outputs"


def run_pothole_detection(image_path: str):

    image = cv2.imread(image_path)

    results = model(image)
    result = results[0]

    pothole_count = len(result.boxes)

    # Generate unique filename
    output_filename = f"{uuid.uuid4()}.jpg"
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)

    annotated = result.plot()
    cv2.imwrite(output_path, annotated)

    return output_path, pothole_count
