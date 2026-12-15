import json
import requests
from pathlib import Path
from src.config import CV_RESULTS_ENDPOINT, EVIDENCE_UPLOAD_ENDPOINT, OUTPUTS_DIR


def send_payload_to_backend(payload: dict, timeout_sec: int = 10) -> dict:
    """Sends structured video metadata, tracks, and events to Member 2's FastAPI endpoint."""
    try:
        response = requests.post(CV_RESULTS_ENDPOINT, json=payload, timeout=timeout_sec)
        response.raise_for_status()
        return {"status": "sent", "http_status": response.status_code, "response": response.json()}
    except requests.RequestException as exc:
        return {
            "status": "offline_saved_locally",
            "reason": str(exc),
            "hint": "Backend not reachable yet; JSON payload is safely stored in outputs/.",
        }


def upload_evidence_files(payload: dict, timeout_sec: int = 15) -> list[dict]:
    """Uploads each FFmpeg-sliced event clip and keyframe image to Member 2's storage API."""
    upload_results = []
    for ev in payload.get("events", []):
        clip_path = Path(ev["evidence"]["clip_path"])
        keyframe_path = Path(ev["evidence"]["keyframe_path"])

        if not clip_path.exists() or not keyframe_path.exists():
            continue

        try:
            with open(clip_path, "rb") as clip_f, open(keyframe_path, "rb") as img_f:
                files = {
                    "clip_file": (clip_path.name, clip_f, "video/mp4"),
                    "keyframe_file": (keyframe_path.name, img_f, "image/jpeg"),
                }
                data = {
                    "camera_id": payload["camera_id"],
                    "event_type": ev["event_type"],
                    "severity": ev["severity"],
                }
                resp = requests.post(EVIDENCE_UPLOAD_ENDPOINT, data=data, files=files, timeout=timeout_sec)
                resp.raise_for_status()
                upload_results.append({"event_index": ev["event_index"], "status": "uploaded"})
        except requests.RequestException as exc:
            upload_results.append({
                "event_index": ev["event_index"],
                "status": "skipped_backend_offline",
                "reason": str(exc),
            })
    return upload_results


if __name__ == "__main__":
    sample_payload_path = OUTPUTS_DIR / "sample1_payload.json"
    with open(sample_payload_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    result = send_payload_to_backend(data)
    print("Backend Sync Result:", result)
