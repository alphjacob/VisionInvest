import json
import math
from pathlib import Path
from src.config import (
    LOITERING_SEC,
    VEHICLE_STOP_SEC,
    UNATTENDED_SEC,
    CROWD_THRESHOLD,
    STATIONARY_MAX_MOVE_PX,
    OUTPUTS_DIR,
)

VEHICLE_CLASSES = {"car", "bus", "truck", "motorcycle"}
BAG_CLASSES = {"backpack", "handbag", "suitcase"}


def _distance(p1: list[float], p2: list[float]) -> float:
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def detect_events(tracking_data: dict) -> list[dict]:
    camera_id = tracking_data.get("camera_id", "CAM-01")
    video_name = tracking_data.get("video_metadata", {}).get("file_name", "unknown.mp4")
    timeline = tracking_data.get("timeline", [])

    # Group observations by track_id
    track_histories: dict[int, list[dict]] = {}
    crowd_frames = []

    for frame_entry in timeline:
        ts = frame_entry["timestamp_sec"]
        objs = frame_entry.get("objects", [])

        people_in_frame = [o for o in objs if o["class_name"] == "person"]
        if len(people_in_frame) >= CROWD_THRESHOLD:
            crowd_frames.append((ts, len(people_in_frame), [o["track_id"] for o in people_in_frame]))

        for obj in objs:
            tid = obj["track_id"]
            if tid == -1:
                continue
            track_histories.setdefault(tid, []).append({
                "timestamp_sec": ts,
                "class_name": obj["class_name"],
                "confidence": obj["confidence"],
                "center_xy": obj["center_xy"],
                "bbox_xyxy": obj["bbox_xyxy"],
            })

    detected_events = []

    # Rule 1 & Rule 2: Track-based duration & movement checks
    for tid, history in track_histories.items():
        if len(history) < 2:
            continue

        cls_name = history[0]["class_name"]
        start_sec = history[0]["timestamp_sec"]
        end_sec = history[-1]["timestamp_sec"]
        duration = round(end_sec - start_sec, 2)
        avg_conf = round(sum(h["confidence"] for h in history) / len(history), 4)
        displacement = _distance(history[0]["center_xy"], history[-1]["center_xy"])

        # Person loitering check
        if cls_name == "person" and duration >= LOITERING_SEC:
            detected_events.append({
                "camera_id": camera_id,
                "video_file": video_name,
                "event_type": "LOITERING",
                "severity": "Medium",
                "description": f"Person (Track #{tid}) remained in {camera_id} view for {duration}s.",
                "confidence": avg_conf,
                "start_time_sec": start_sec,
                "end_time_sec": end_sec,
                "track_ids": [tid],
            })

        # Vehicle stopped / prolonged presence check
        elif cls_name in VEHICLE_CLASSES and duration >= VEHICLE_STOP_SEC:
            is_stationary = displacement <= STATIONARY_MAX_MOVE_PX
            event_label = "VEHICLE_STOPPED" if is_stationary else "VEHICLE_PROLONGED_PRESENCE"
            desc = (
                f"{cls_name.capitalize()} (Track #{tid}) stopped/parked in {camera_id} for {duration}s."
                if is_stationary
                else f"{cls_name.capitalize()} (Track #{tid}) tracked in {camera_id} for {duration}s."
            )
            detected_events.append({
                "camera_id": camera_id,
                "video_file": video_name,
                "event_type": event_label,
                "severity": "Medium" if is_stationary else "Low",
                "description": desc,
                "confidence": avg_conf,
                "start_time_sec": start_sec,
                "end_time_sec": end_sec,
                "track_ids": [tid],
            })

        # Unattended bag/object check
        elif cls_name in BAG_CLASSES and duration >= UNATTENDED_SEC and displacement <= STATIONARY_MAX_MOVE_PX:
            detected_events.append({
                "camera_id": camera_id,
                "video_file": video_name,
                "event_type": "UNATTENDED_OBJECT",
                "severity": "High",
                "description": f"Unattended {cls_name} (Track #{tid}) detected stationary in {camera_id} for {duration}s.",
                "confidence": avg_conf,
                "start_time_sec": start_sec,
                "end_time_sec": end_sec,
                "track_ids": [tid],
            })

    # Rule 3: Crowd gathering check
    if crowd_frames:
        c_start = crowd_frames[0][0]
        c_end = crowd_frames[-1][0]
        max_people = max(c[1] for c in crowd_frames)
        involved_ids = sorted({tid for _, _, tids in crowd_frames for tid in tids if tid != -1})
        detected_events.append({
            "camera_id": camera_id,
            "video_file": video_name,
            "event_type": "CROWD_DETECTED",
            "severity": "Medium",
            "description": f"Group of up to {max_people} persons detected simultaneously in {camera_id}.",
            "confidence": 0.85,
            "start_time_sec": c_start,
            "end_time_sec": c_end,
            "track_ids": involved_ids,
        })

    # Sort chronologically by start_time_sec
    detected_events.sort(key=lambda e: e["start_time_sec"])
    return detected_events


if __name__ == "__main__":
    tracks_file = OUTPUTS_DIR / "sample1_tracks.json"
    with open(tracks_file, "r", encoding="utf-8") as f:
        tracking_data = json.load(f)

    events = detect_events(tracking_data)
    events_file = OUTPUTS_DIR / "sample1_events.json"
    with open(events_file, "w", encoding="utf-8") as f:
        json.dump(events, f, indent=2)

    print(f"Detected {len(events)} event(s):")
    for ev in events:
        print(" ", ev)
    print(f"Saved events to: {events_file}")
