from investigation.models import Investigation
from investigation.event_loader import load_events
from investigation.evidence_manager import EvidenceManager
from investigation.timeline_manager import TimelineManager


print("\nVISIONINVEST - Timeline Reconstruction")
print("=" * 60)

events = load_events("sample_data/events.json")

evidence_manager = EvidenceManager()
timeline_manager = TimelineManager()

case = Investigation(
    case_title="Backpack Investigation",
    investigator_name="Midhun",
    description="Review selected CCTV events."
)

print(f"Case Title: {case.case_title}")
print(f"Investigator: {case.investigator_name}")

selected_ids = ["EVT003", "EVT001", "EVT002"]

print("\nOriginal Event Selection Order:")

for event_id in selected_ids:

    event = next(
        event for event in events
        if event.event_id == event_id
    )

    evidence_manager.add_evidence(case, event)

    print(f"{event.event_id} - {event.location}")

evidence_records = evidence_manager.get_case_evidence(
    case.investigation_id
)

timeline = timeline_manager.generate_case_timeline(
    events,
    evidence_records,
    case.investigation_id
)

timeline_manager.display_timeline(timeline)

print("\nTimeline generated successfully.")