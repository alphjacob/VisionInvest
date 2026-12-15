import cv2
from pathlib import Path
from src.config import EXTRACTED_FRAMES_DIR, SAMPLE_FPS


def get_video_metadata(video_path: str | Path) -> dict:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration_sec = round(total_frames / fps, 2) if fps > 0 else 0.0
    cap.release()

    return {
        "file_name": Path(video_path).name,
        "fps": round(fps, 2),
        "total_frames": total_frames,
        "width": width,
        "height": height,
        "duration_sec": duration_sec,
    }


def extract_sampled_frames(video_path: str | Path, sample_fps: int = SAMPLE_FPS, save_to_disk: bool = True) -> list[dict]:
    video_path = Path(video_path)
    meta = get_video_metadata(video_path)
    native_fps = meta["fps"]
    frame_interval = max(1, int(round(native_fps / sample_fps)))

    out_dir = EXTRACTED_FRAMES_DIR / video_path.stem
    if save_to_disk:
        out_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))
    sampled = []
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % frame_interval == 0:
            timestamp_sec = round(frame_idx / native_fps, 2)
            frame_file = None
            if save_to_disk:
                frame_file = str(out_dir / f"frame_{frame_idx:06d}.jpg")
                cv2.imwrite(frame_file, frame)

            sampled.append({
                "frame_idx": frame_idx,
                "timestamp_sec": timestamp_sec,
                "frame_path": frame_file,
                "frame": frame,
            })

        frame_idx += 1

    cap.release()
    return sampled


if __name__ == "__main__":
    sample_video = Path("data/raw_videos/sample1.mp4")
    info = get_video_metadata(sample_video)
    print("Video Metadata:", info)
    frames = extract_sampled_frames(sample_video, save_to_disk=True)
    print(f"Extracted {len(frames)} sampled frames to data/extracted_frames/{sample_video.stem}/")
