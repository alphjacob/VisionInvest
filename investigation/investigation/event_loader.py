import json
from pathlib import Path

from investigation.models import Event


def load_events(file_path):
    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    events = [Event.model_validate(item) for item in data]

    return events


if __name__ == "__main__":
    events = load_events("sample_data/events.json")

    print("\nVISIONINVEST - Event Loader")
    print("-" * 50)

    for event in events:
        print(f"Event ID: {event.event_id}")
        print(f"Camera: {event.camera_id}")
        print(f"Location: {event.location}")
        print(f"Time: {event.timestamp}")
        print(f"Description: {event.description}")
        print(f"Confidence: {event.confidence:.0%}")
        print("-" * 50)

    print(f"Total events loaded: {len(events)}")