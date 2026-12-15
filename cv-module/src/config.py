from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_VIDEOS_DIR = BASE_DIR / "data" / "raw_videos"
EXTRACTED_FRAMES_DIR = BASE_DIR / "data" / "extracted_frames"
EVENT_CLIPS_DIR = BASE_DIR / "data" / "event_clips"
OUTPUTS_DIR = BASE_DIR / "outputs"

# YOLO model weights (auto-downloads on first run)
YOLO_MODEL_NAME = "yolo26n.pt"
CONFIDENCE_THRESHOLD = 0.35

# COCO class IDs relevant to CCTV surveillance
TARGET_CLASSES = {
    0: "person",
    1: "bicycle",
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
    24: "backpack",
    26: "handbag",
    28: "suitcase",
}

# Frame sampling rate (frames per second to analyze)
SAMPLE_FPS = 5

# Event Detection Rule Thresholds (in seconds / counts)
LOITERING_SEC = 4.0          # Person present longer than 4s (adjust to 15-30s for long CCTV)
VEHICLE_STOP_SEC = 5.0       # Vehicle stationary/present longer than 5s
UNATTENDED_SEC = 3.0         # Bag/suitcase stationary without a person nearby
CROWD_THRESHOLD = 4          # Number of simultaneous people to flag a crowd
STATIONARY_MAX_MOVE_PX = 80  # Max center movement (pixels) to count as stationary
CLIP_PADDING_SEC = 2.0       # Extra seconds before/after an event when slicing clips

# Member 2 FastAPI Backend Integration
BACKEND_BASE_URL = "http://127.0.0.1:8000"
CV_RESULTS_ENDPOINT = f"{BACKEND_BASE_URL}/api/cv/detections"
EVIDENCE_UPLOAD_ENDPOINT = f"{BACKEND_BASE_URL}/api/evidence/upload"
