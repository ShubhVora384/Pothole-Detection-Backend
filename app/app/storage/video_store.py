import json
import os
from datetime import datetime

STORE_FILE = "/home/shubh/projects/Pothole-detection/backend/app/app/storage/video_storage.json"


# ---------------- LOAD STORE ----------------
def load_store():
    if not os.path.exists(STORE_FILE):
        return {}

    with open(STORE_FILE, "r") as f:
        return json.load(f)


# ---------------- SAVE STORE ----------------
def save_store(store):
    with open(STORE_FILE, "w") as f:
        json.dump(store, f, indent=4)


# ---------------- ADD VIDEO ----------------
def add_video(video_id, path, stats, city=None, area=None):

    store = load_store()

    store[video_id] = {
        "path": path,
        "stats": stats,
        "location": {
            "city": city,
            "area": area
        }
    }

    save_store(store)


def get_video(video_id):
    store = load_store()
    return store.get(video_id)

def get_all_videos():
    return load_store()