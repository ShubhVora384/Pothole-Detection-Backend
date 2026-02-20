import uuid
from app.services.video_detection_service import process_video
from app.storage.video_store import add_video, get_video
from app.storage.video_store import get_all_videos

class VideoDetectionCRUD:

    async def detect_video_crud(self, video_bytes):

        video_id = str(uuid.uuid4())

        video, stats, path = process_video(video_bytes, return_video=True)

        # Save to JSON store
        add_video(video_id, path, stats)

        return video_id, video, stats


    async def get_video_stats_crud(self, video_id):

        data = get_video(video_id)

        if not data:
            return None

        return data["stats"]


    async def get_video_path_crud(self, video_id):

        data = get_video(video_id)

        if not data:
            return None

        return data["path"]

    def get_all_videos_crud(self):
        print("Getting all videos from CRUD")
        store = get_all_videos()

        return [
            {
                "video_id": vid,
                "path": data["path"],
                "stats": data["stats"]
            }
            for vid, data in store.items()
        ]


video_detection_crud = VideoDetectionCRUD()
