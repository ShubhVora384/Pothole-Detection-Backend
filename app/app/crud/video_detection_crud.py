import uuid
from app.services.video_detection_service import process_video
from app.storage.video_store import add_video, get_video
from app.storage.video_store import get_all_videos

class VideoDetectionCRUD:

    async def detect_video_crud(self, video_bytes, city=None, area=None):

        video_id = str(uuid.uuid4())

        video, stats, path = process_video(video_bytes, return_video=True)

        # Save to JSON store with location
        add_video(
            video_id,
            path,
            stats,
            city=city,
            area=area
        )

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

        store = get_all_videos()

        return [
            {
                "video_id": vid,
                "path": data["path"],
                "stats": data["stats"],
                "location" : data.get("location", {}),
                "created_at": data.get("processed_at")   # NEW
            }
            for vid, data in store.items()
        ]


    def get_analytics_overview_crud(self):

        store = get_all_videos()

        total_videos = len(store)
        total_potholes = 0
        confidence_sum = 0
        confidence_count = 0

        severity_totals = {
            "low": 0,
            "medium": 0,
            "high": 0
        }

        for vid, data in store.items():

            stats = data["stats"]

            total_potholes += stats.get("pothole_count", 0)

            confidence_sum += stats.get("average_confidence", 0)
            confidence_count += 1

            sev = stats.get("severity_distribution", {})

            severity_totals["low"] += sev.get("low", 0)
            severity_totals["medium"] += sev.get("medium", 0)
            severity_totals["high"] += sev.get("high", 0)

        avg_conf = (
            confidence_sum / confidence_count
            if confidence_count else 0
        )

        return {
            "total_videos": total_videos,
            "total_potholes": total_potholes,
            "average_confidence": round(avg_conf, 3),
            "severity_distribution": severity_totals
        }

    def get_area_analytics_crud(self):

        store = get_all_videos()

        area_stats = {}

        for video_id, data in store.items():

            location = data.get("location", {})
            stats = data.get("stats", {})

            city = location.get("city") or "Unknown"
            area = location.get("area") or "Unknown"

            area_key = f"{city} - {area}"

            if area_key not in area_stats:
                area_stats[area_key] = {
                    "total_potholes": 0,
                    "low": 0,
                    "medium": 0,
                    "high": 0,
                    "videos": 0
                }

            # Add pothole count
            area_stats[area_key]["total_potholes"] += stats.get("pothole_count", 0)
            area_stats[area_key]["videos"] += 1

            # Add severity distribution
            severity = stats.get("severity_distribution", {})

            area_stats[area_key]["low"] += severity.get("low", 0)
            area_stats[area_key]["medium"] += severity.get("medium", 0)
            area_stats[area_key]["high"] += severity.get("high", 0)

        return area_stats

video_detection_crud = VideoDetectionCRUD()
