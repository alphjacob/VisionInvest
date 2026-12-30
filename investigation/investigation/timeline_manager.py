from investigation.models import Event, Evidence


class TimelineManager:

    def generate_timeline(self, events: list[Event]):
        return sorted(
            events,
            key=lambda event: (event.timestamp, event.event_id)
        )

    def generate_case_timeline(
        self,
        events: list[Event],
        evidence_records: list[Evidence],
        investigation_id: str
    ):
        event_ids = {
            evidence.event_id
            for evidence in evidence_records
            if evidence.investigation_id == investigation_id
        }

        selected_events = [
            event for event in events
            if event.event_id in event_ids
        ]

        return self.generate_timeline(selected_events)

    def calculate_duration(self, timeline):
        if len(timeline) < 2:
            return 0

        duration = timeline[-1].timestamp - timeline[0].timestamp

        return duration.total_seconds()

    def display_timeline(self, timeline):
        print("\nINVESTIGATION TIMELINE")
        print("=" * 60)

        if not timeline:
            print("No events available.")
            return

        for index, event in enumerate(timeline, start=1):

            print(f"\nEvent Number: {index}")
            print(f"Event ID: {event.event_id}")
            print(f"Camera: {event.camera_id}")
            print(f"Location: {event.location}")

            print(
                f"Date: {event.timestamp.strftime('%d-%m-%Y')}"
            )

            print(
                f"Time: {event.timestamp.strftime('%I:%M:%S %p')}"
            )

            print(f"Description: {event.description}")
            print(f"Confidence: {event.confidence:.0%}")

            if index > 1:
                previous = timeline[index - 2]

                gap = (
                    event.timestamp - previous.timestamp
                ).total_seconds()

                print(f"Time Gap: {gap:.0f} seconds")

            print("-" * 60)

        duration = self.calculate_duration(timeline)

        print(f"\nTotal Events: {len(timeline)}")
        print(f"Total Duration: {duration / 60:.2f} minutes")