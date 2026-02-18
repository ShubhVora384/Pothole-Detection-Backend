# from app.services.yolo_service import run_pothole_detection
from app.services.detection_service import detect_potholes

class Detection:
    def __init__(self):
        pass

    def process_image_detection(self, image_bytes):

        output_path, pothole_count = detect_potholes(image_bytes)

        return output_path, pothole_count

detection = Detection()