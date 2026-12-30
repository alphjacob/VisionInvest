from investigation.event_loader import load_events
from investigation.correlation_manager import CorrelationManager


print("\nVISIONINVEST - Event Correlation")
print("=" * 60)

events = load_events("sample_data/events.json")

manager = CorrelationManager(time_threshold=180)

print(f"\nTotal Events Received: {len(events)}")
print(f"Time Threshold: {manager.time_threshold} seconds")

print("\nAVAILABLE EVENTS")
print("-" * 60)

for event in events:

    print(
        f"{event.event_id} | "
        f"{event.camera_id} | "
        f"{event.location} | "
        f"{event.object_type} | "
        f"{event.timestamp.strftime('%I:%M:%S %p')}"
    )

correlations = manager.correlate_events(events)

manager.display_correlations(correlations)

print("\nEvent correlation completed successfully.")