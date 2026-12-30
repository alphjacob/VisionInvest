from investigation.models import Event, EventCorrelation


class CorrelationManager:

    def __init__(self, time_threshold=180):
        if time_threshold < 0:
            raise ValueError("Time threshold cannot be negative.")

        self.time_threshold = time_threshold

    def correlate_events(self, events: list[Event]):

        correlations = []

        sorted_events = sorted(
            events,
            key=lambda event: (event.timestamp, event.event_id)
        )

        for i, first in enumerate(sorted_events):

            for j in range(i + 1, len(sorted_events)):

                second = sorted_events[j]

                time_difference = (
                    second.timestamp - first.timestamp
                ).total_seconds()

                if time_difference > self.time_threshold:
                    break

                if first.camera_id == second.camera_id:
                    continue

                if first.event_id == second.event_id:
                    continue

                if (
                    first.object_type.casefold()
                    != second.object_type.casefold()
                ):
                    continue

                reason = (
                    f"Same object category ({first.object_type}), "
                    f"different cameras "
                    f"({first.camera_id} and {second.camera_id}), "
                    f"within {time_difference:.0f} seconds."
                )

                correlation = EventCorrelation(
                    source_event_id=first.event_id,
                    related_event_id=second.event_id,
                    correlation_reason=reason,
                    time_difference_seconds=time_difference,
                    review_status="Pending"
                )

                correlations.append(correlation)

        return correlations

    def display_correlations(self, correlations):

        print("\nEVENT CORRELATION RESULTS")
        print("=" * 60)

        if not correlations:
            print("No potential correlations found.")
            return

        for index, record in enumerate(correlations, start=1):

            print(f"\nCorrelation Number: {index}")
            print(f"Source Event: {record.source_event_id}")
            print(f"Related Event: {record.related_event_id}")
            print(f"Reason: {record.correlation_reason}")

            print(
                f"Time Difference: "
                f"{record.time_difference_seconds:.0f} seconds"
            )

            print(f"Review Status: {record.review_status}")
            print("-" * 60)

        print(f"\nTotal Potential Correlations: {len(correlations)}")

        print("Investigator verification required.")