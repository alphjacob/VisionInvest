from investigation.models import Evidence, Event, Investigation


class EvidenceManager:

    def __init__(self):
        self.evidence_records = {}

    def add_evidence(self, investigation: Investigation, event: Event):

        if investigation.status != "Active":
            raise ValueError("Investigation is not active.")

        for record in self.evidence_records.values():
            if (
                record.investigation_id == investigation.investigation_id
                and record.event_id == event.event_id
            ):
                raise ValueError("Evidence already exists.")

        evidence = Evidence(
            investigation_id=investigation.investigation_id,
            event_id=event.event_id,
            evidence_type="Video Reference",
            file_path=event.video_reference,
            description=event.description
        )

        self.evidence_records[evidence.evidence_id] = evidence

        return evidence

    def get_evidence(self, evidence_id):
        evidence = self.evidence_records.get(evidence_id)

        if evidence is None:
            raise ValueError("Evidence not found.")

        return evidence

    def get_case_evidence(self, investigation_id):
        return [
            evidence
            for evidence in self.evidence_records.values()
            if evidence.investigation_id == investigation_id
        ]

    def count_evidence(self, investigation_id):
        return len(self.get_case_evidence(investigation_id))