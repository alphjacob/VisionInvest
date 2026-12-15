import json
import subprocess
from pathlib import Path
from src.config import EVENT_CLIPS_DIR, OUTPUTS_DIR, CLIP_PADDING_SEC


def slice_event_clip(
    raw_video_path: str | Path,
    start_sec: float,
    end_sec: float,
    video_duration_sec: float,
    output_clip_path: str | Path,
    padding_sec: float = CLIP_PADDING_SEC,
) -> str:
    raw_video_path = Path(raw_video_path)
    output_clip_path = Path(output_clip_path)
    output_clip_path.parent.mkdir(parents=True, exist_ok=True)

    clip_start = max(0.0, round(start_sec - padding_sec, 2))
    clip_end = min(video_duration_sec, round(end_sec + padding_sec, 2))
    duration = max(1.0, round(clip_end - clip_start, 2))

    cmd = [
        "ffmpeg",
        "-y",
        "-ss",
        str(clip_start),
        "-i",
        str(raw_video_path),
        "-t",
        str(duration),
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "23",
        "-an",
        str(output_clip_path),
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    return str(output_clip_path)


def extract_keyframe(
    raw_video_path: str | Path,
    timestamp_sec: float,
    output_image_path: str | Path,
) -> str:
    raw_video_path = Path(raw_video_path)
    output_image_path = Path(output_image_path)
    output_image_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "ffmpeg",
        "-y",
        "-ss",
        str(max(0.0, round(timestamp_sec, 2))),
        "-i",
        str(raw_video_path),
        "-frames:v",
        "1",
        "-q:v",
        "2",
        str(output_image_path),
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    return str(output_image_path)


def export_evidence_and_payload(
    raw_video_path: str | Path,
    tracking_data: dict,
    events: list[dict],
) -> dict:
    raw_video_path = Path(raw_video_path)
    meta = tracking_data["video_metadata"]
    camera_id = tracking_data["camera_id"]
    video_stem = raw_video_path.stem
    duration_sec = meta["duration_sec"]

    clip_dir = EVENT_CLIPS_DIR / video_stem
    clip_dir.mkdir(parents=True, exist_ok=True)

    enriched_events = []
    for idx, ev in enumerate(events, start=1):
        event_tag = f"{video_stem}_ev{idx:02d}_{ev['event_type'].lower()}"
        clip_path = clip_dir / f"{event_tag}.mp4"
        keyframe_path = clip_dir / f"{event_tag}_keyframe.jpg"

        mid_sec = round((ev["start_time_sec"] + ev["end_time_sec"]) / 2, 2)

        saved_clip = slice_event_clip(
            raw_video_path=raw_video_path,
            start_sec=ev["start_time_sec"],
            end_sec=ev["end_time_sec"],
            video_duration_sec=duration_sec,
            output_clip_path=clip_path,
        )
        saved_keyframe = extract_keyframe(
            raw_video_path=raw_video_path,
            timestamp_sec=mid_sec,
            output_image_path=keyframe_path,
        )

        enriched_events.append({
            "event_index": idx,
            "camera_id": camera_id,
            "event_type": ev["event_type"],
            "severity": ev["severity"],
            "description": ev["description"],
            "confidence": ev["confidence"],
            "start_time_sec": ev["start_time_sec"],
            "end_time_sec": ev["end_time_sec"],
            "track_ids": ev["track_ids"],
            "trigger_alert": ev["severity"] in {"High", "Critical"},
            "evidence": {
                "clip_path": saved_clip,
                "keyframe_path": saved_keyframe,
            },
        })

    # Structured payload matching Member 2's FastAPI + PostgreSQL schema
    backend_payload = {
        "camera_id": camera_id,
        "video": {
            "file_name": meta["file_name"],
            "file_path": str(raw_video_path),
            "fps": meta["fps"],
            "width": meta["width"],
            "height": meta["height"],
            "duration_sec": duration_sec,
        },
        "summary": {
            "total_unique_tracks": len(tracking_data.get("unique_tracks", [])),
            "total_events_detected": len(enriched_events),
        },
        "unique_tracks": tracking_data.get("unique_tracks", []),
        "events": enriched_events,
    }

    payload_file = OUTPUTS_DIR / f"{video_stem}_payload.json"
    with open(payload_file, "w", encoding="utf-8") as f:
        json.dump(backend_payload, f, indent=2)

    return backend_payload
