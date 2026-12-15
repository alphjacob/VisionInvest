import argparse
from pathlib import Path
from src.detector import run_detection_and_tracking
from src.event_rules import detect_events
from src.clip_exporter import export_evidence_and_payload
from src.config import OUTPUTS_DIR


def process_cctv_video(video_path: str | Path, camera_id: str = "CAM-01", save_annotated: bool = True) -> dict:
    video_path = Path(video_path)
    print(f"[1/3] Running YOLO + ByteTrack on {video_path.name} ({camera_id})...")
    tracking_data = run_detection_and_tracking(
        video_path=video_path,
        camera_id=camera_id,
        save_annotated_video=save_annotated,
    )

    print("[2/3] Evaluating event-detection rules...")
    events = detect_events(tracking_data)

    print(f"[3/3] Slicing {len(events)} evidence clip(s) with FFmpeg and exporting JSON...")
    payload = export_evidence_and_payload(
        raw_video_path=video_path,
        tracking_data=tracking_data,
        events=events,
    )

    out_path = OUTPUTS_DIR / f"{video_path.stem}_payload.json"
    print(f"Done! Final FastAPI payload saved to: {out_path}")
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="VISIONINVEST Computer Vision Pipeline")
    parser.add_argument("video", nargs="?", default="data/raw_videos/sample1.mp4", help="Path to CCTV video")
    parser.add_argument("--camera-id", default="CAM-01", help="Camera ID (e.g., CAM-01)")
    args = parser.parse_args()

    process_cctv_video(args.video, camera_id=args.camera_id)
