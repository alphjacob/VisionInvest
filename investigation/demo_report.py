"""Day 7. Save beside demo_timeline.py and run python demo_report.py."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent


def write_sample_report(case, timeline, evidence, links, threshold, path):
    """Render one case from the in-memory objects used in the sample demos."""
    records = {r.event_id: r for r in evidence if r.investigation_id == case.investigation_id}
    events = sorted(timeline, key=lambda e: (e.timestamp, e.event_id))
    if set(records) != {e.event_id for e in events} or len(records) != len(events):
        raise ValueError("Case evidence and timeline must match one to one.")
    if any(x.source_event_id not in records or x.related_event_id not in records for x in links):
        raise ValueError("A possible link refers to an event outside this case.")

    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=38, rightMargin=38,
                            topMargin=58, bottomMargin=52, title=case.case_title)
    navy, teal = "#15334C", "#006E69"
    story = []

    def line(value, size=10, bold=False, color=navy):
        style = ParagraphStyle("text", fontName="Helvetica-Bold" if bold else "Helvetica",
                               fontSize=size, leading=size*1.32, textColor=colors.HexColor(color))
        return Paragraph(escape(str(value)), style)

    def section(title):
        story.extend([Spacer(1, 15), line(title, 13, True, teal), Spacer(1, 5)])

    def grid(headers, rows, widths):
        cells = [[line(h, 9, True, "#FFFFFF") for h in headers]]
        cells.extend([line(v, 9) for v in row] for row in rows)
        table = Table(cells, colWidths=widths, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(navy)),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#EAF4F3"), colors.HexColor("#F4F7FA")]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(table)

    def frame(c, d):
        w, h = A4
        c.setFillColor(colors.HexColor(teal))
        c.setFont("Helvetica-Bold", 10)
        c.drawString(44, h-38, "VISIONINVEST    /    INVESTIGATION REPORT")
        c.drawRightString(w-44, h-38, "SAMPLE DATA")
        c.setFont("Helvetica", 9)
        c.drawString(44, 30, "Training example   /   No footage or snapshots attached")
        c.drawRightString(w-44, 30, f"Page {d.page}")

    story.extend([line(case.case_title, 23, True), Spacer(1, 7),
                  line(f"Investigator   {case.investigator_name}     |     Case status   {case.status}", 11, True),
                  line(f"Case ID   {case.investigation_id}", 9), Spacer(1, 8),
                  line(case.description)])
    section("01    Selected evidence")
    story.append(line("The investigator selected these events by ID. No search query was used."))
    story.append(Spacer(1, 6))
    grid(["Event", "Evidence ID", "Video reference"],
         [(e.event_id, records[e.event_id].evidence_id, records[e.event_id].file_path)
          for e in events], [64, 247, 194])

    section("02    CCTV timeline")
    grid(["Recorded time", "Event / camera", "Location and detection", "Confidence"],
         [(e.timestamp.isoformat(sep=" ", timespec="seconds"), f"{e.event_id} / {e.camera_id}",
           f"{e.location} - {e.description}", f"{e.confidence:.0%}") for e in events],
         [132, 94, 204, 75])
    section("03    Possible links between cameras")
    story.append(line(f"Rule: same object category on different cameras within {threshold} seconds, inclusive."))
    story.append(Spacer(1, 6))
    if links:
        grid(["Earlier event", "Later event", "Time gap", "Review"],
             [(x.source_event_id, x.related_event_id, f"{x.time_difference_seconds:g} seconds",
               x.review_status) for x in links], [125, 125, 125, 130])
    else:
        story.append(line("No pairs met the rule."))
    section("04    Review summary")
    span = (events[-1].timestamp-events[0].timestamp).total_seconds() if events else 0
    story.append(line(f"{len(events)} events spanning {span/60:g} minutes. "
                      f"{len(links)} possible links. Detection confidence applies to each object detection. "
                      "The links do not establish that the same person appears across cameras."))
    doc.build(story, onFirstPage=frame, onLaterPages=frame)
    return path


def main():
    from investigation.models import Investigation
    from investigation.event_loader import load_events
    from investigation.evidence_manager import EvidenceManager
    from investigation.timeline_manager import TimelineManager
    from investigation.correlation_manager import CorrelationManager

    events = load_events(ROOT / "sample_data" / "events.json")
    case = Investigation(case_title="Backpack Investigation", investigator_name="Midhun",
                         description="Review the backpack detections at the entrance, corridor and parking area.")
    manager = EvidenceManager()
    for event_id in ("EVT003", "EVT001", "EVT002"):
        matches = [e for e in events if e.event_id == event_id]
        if len(matches) != 1:
            raise ValueError(f"Expected one sample event for {event_id}. Check events.json.")
        manager.add_evidence(case, matches[0])
    evidence = manager.get_case_evidence(case.investigation_id)
    timeline = TimelineManager().generate_case_timeline(events, evidence, case.investigation_id)
    rule = CorrelationManager(time_threshold=180)
    links = rule.correlate_events(timeline)
    path = write_sample_report(case, timeline, evidence, links, rule.time_threshold,
                               ROOT / "reports" / "Backpack_Investigation.pdf")
    print(f"Evidence records: {len(evidence)}")
    print(f"Potential correlations: {len(links)}")
    print(f"PDF saved: {path}")


if __name__ == "__main__":
    main()
