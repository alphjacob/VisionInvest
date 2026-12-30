from investigation.models import Investigation
from investigation.event_loader import load_events
from investigation.evidence_manager import EvidenceManager
from investigation.session_manager import SessionManager


print("\nVISIONINVEST - Evidence Management")
print("=" * 55)

session_manager = SessionManager()
evidence_manager = EvidenceManager()

name = input("Enter investigator name: ")

session = session_manager.start_session(name)

case = Investigation(
    case_title="Backpack Investigation",
    investigator_name=session.investigator_name,
    description="Review CCTV events involving a backpack."
)

print("\nInvestigation created successfully!")
print(f"Case ID: {case.investigation_id}")
print(f"Case Title: {case.case_title}")
print(f"Investigator: {case.investigator_name}")
print(f"Status: {case.status}")

events = load_events("sample_data/events.json")

print("\nAVAILABLE CCTV EVENTS")
print("-" * 55)

for event in events:
    print(f"{event.event_id} | {event.camera_id} | {event.location}")
    print(f"Description: {event.description}")
    print("-" * 55)

while True:
    event_id = input(
        "\nEnter Event ID to add evidence (or DONE): "
    ).strip().upper()

    if event_id == "DONE":
        break

    selected_event = next(
        (event for event in events if event.event_id == event_id),
        None
    )

    if selected_event is None:
        print("Invalid Event ID.")
        continue

    try:
        evidence = evidence_manager.add_evidence(
            case, selected_event
        )

        print("\nEvidence added successfully!")
        print(f"Evidence ID: {evidence.evidence_id}")
        print(f"Event ID: {evidence.event_id}")
        print(f"Video Reference: {evidence.file_path}")

    except ValueError as error:
        print(f"Error: {error}")


print("\nCOLLECTED EVIDENCE")
print("=" * 55)

records = evidence_manager.get_case_evidence(
    case.investigation_id
)

for record in records:
    print(f"Evidence ID: {record.evidence_id}")
    print(f"Event ID: {record.event_id}")
    print(f"Description: {record.description}")
    print(f"Video Reference: {record.file_path}")
    print(f"Collected At: {record.collected_at}")
    print("-" * 55)

print(f"\nTotal Evidence Records: {len(records)}")

session_manager.end_session(session.session_id)

print("Investigation session closed successfully.")