import json
import os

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


# ---------------- GLOBAL STORE ----------------
video_store = load_store()


# ---------------- ADD VIDEO ----------------
def add_video(video_id, path, stats):

    video_store[video_id] = {
        "path": path,
        "stats": stats
    }

    save_store(video_store)


# ---------------- GET VIDEO ----------------
def get_video(video_id):
    return video_store.get(video_id)

def get_all_videos():
    print("Getting all videos from store", video_store, flush=True)
    return video_store
