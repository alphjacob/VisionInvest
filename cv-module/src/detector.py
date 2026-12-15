import json
import cv2
from pathlib import Path
from ultralytics import YOLO
from src.config import (
    YOLO_MODEL_NAME,
    CONFIDENCE_THRESHOLD,
    TARGET_CLASSES,
    SAMPLE_FPS,
    OUTPUTS_DIR,
)
from src.video_reader import get_video_metadata, extract_sampled_frames


def load_yolo_model(model_name: str = YOLO_MODEL_NAME) -> YOLO:
    try:
        return YOLO(model_name)
    except Exception:
        # Fallback to yolov8n.pt if custom/newer weight name is unavailable
        return YOLO("yolov8n.pt")


def run_detection_and_tracking(
    video_path: str | Path,
    camera_id: str = "CAM-01",
    sample_fps: int = SAMPLE_FPS,
    save_annotated_video: bool = True,
) -> dict:
    video_path = Path(video_path)
    meta = get_video_metadata(video_path)
    sampled_frames = extract_sampled_frames(video_path, sample_fps=sample_fps, save_to_disk=False)

    model = load_yolo_model()
    target_class_ids = list(TARGET_CLASSES.keys())

    writer = None
    annotated_path = None
    if save_annotated_video:
        OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
        annotated_path = OUTPUTS_DIR / f"{video_path.stem}_tracked.mp4"
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(
            str(annotated_path),
            fourcc,
            float(sample_fps),
            (meta["width"], meta["height"]),
        )

    detections_timeline = []
    unique_tracks = {}

    for item in sampled_frames:
        frame = item["frame"]
        frame_idx = item["frame_idx"]
        timestamp_sec = item["timestamp_sec"]

        results = model.track(
            source=frame,
            persist=True,
            tracker="bytetrack.yaml",
            classes=target_class_ids,
            conf=CONFIDENCE_THRESHOLD,
            verbose=False,
        )

        result = results[0]
        frame_objects = []

        if result.boxes is not None and len(result.boxes) > 0:
            boxes_xyxy = result.boxes.xyxy.cpu().tolist()
            class_ids = result.boxes.cls.int().cpu().tolist()
            confidences = result.boxes.conf.cpu().tolist()
            track_ids = (
                result.boxes.id.int().cpu().tolist()
                if result.boxes.id is not None
                else [-1] * len(class_ids)
            )

            for bbox, cls_id, conf, trk_id in zip(boxes_xyxy, class_ids, confidences, track_ids):
                cls_name = TARGET_CLASSES.get(cls_id, str(cls_id))
                x1, y1, x2, y2 = [round(coord, 1) for coord in bbox]
                cx = round((x1 + x2) / 2, 1)
                cy = round((y1 + y2) / 2, 1)

                obj_record = {
                    "track_id": trk_id,
                    "class_id": cls_id,
                    "class_name": cls_name,
                    "confidence": round(conf, 3),
                    "bbox_xyxy": [x1, y1, x2, y2],
                    "center_xy": [cx, cy],
                }
                frame_objects.append(obj_record)

                if trk_id != -1:
                    if trk_id not in unique_tracks:
                        unique_tracks[trk_id] = {
                            "track_id": trk_id,
                            "class_name": cls_name,
                            "first_seen_sec": timestamp_sec,
                            "last_seen_sec": timestamp_sec,
                            "frame_count": 1,
                        }
                    else:
                        unique_tracks[trk_id]["last_seen_sec"] = timestamp_sec
                        unique_tracks[trk_id]["frame_count"] += 1

        detections_timeline.append({
            "frame_idx": frame_idx,
            "timestamp_sec": timestamp_sec,
            "object_count": len(frame_objects),
            "objects": frame_objects,
        })

        if writer is not None:
            annotated_frame = result.plot()
            writer.write(annotated_frame)

    if writer is not None:
        writer.release()

    return {
        "camera_id": camera_id,
        "video_metadata": meta,
        "sample_fps": sample_fps,
        "annotated_video_path": str(annotated_path) if annotated_path else None,
        "unique_tracks": list(unique_tracks.values()),
        "timeline": detections_timeline,
    }


if __name__ == "__main__":
    sample_video = Path("data/raw_videos/sample1.mp4")
    output_data = run_detection_and_tracking(sample_video, camera_id="CAM-01")

    out_json = OUTPUTS_DIR / "sample1_tracks.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)

    print(f"Processed {len(output_data['timeline'])} frames.")
    print(f"Unique tracked objects ({len(output_data['unique_tracks'])}):")
    for t in output_data["unique_tracks"]:
        print(" ", t)
    print(f"Saved JSON to: {out_json}")
    print(f"Saved Annotated Video to: {output_data['annotated_video_path']}")
