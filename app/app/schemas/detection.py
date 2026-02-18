from pydantic import BaseModel


# class DetectionResponse(BaseModel):
#     pothole_count: int
#     output_image: str

class DetectionResponse(BaseModel):
    pothole_count: int
