from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, ConfigDict

from investigation.models import Investigation
from investigation.session_manager import SessionManager
from investigation.event_loader import load_events
from investigation.evidence_manager import EvidenceManager
from investigation.timeline_manager import TimelineManager
from investigation.correlation_manager import CorrelationManager


# --------------------------------------------------
# API Router Configuration
# --------------------------------------------------

router = APIRouter(
    prefix="/investigation",
    tags=["Investigation Management"]
)


# --------------------------------------------------
# Initialize Managers
# --------------------------------------------------

session_manager = SessionManager()
evidence_manager = EvidenceManager()
timeline_manager = TimelineManager()
correlation_manager = CorrelationManager(time_threshold=180)


# --------------------------------------------------
# Project Directory
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent


# --------------------------------------------------
# Temporary Storage
# --------------------------------------------------

investigations = {}


# --------------------------------------------------
# Request Models
# --------------------------------------------------

class SessionRequest(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    investigator_name: str = Field(
        min_length=1,
        max_length=100
    )


class InvestigationRequest(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    session_id: str = Field(min_length=1)

    case_title: str = Field(
        min_length=1,
        max_length=200
    )

    description: str = Field(
        min_length=1,
        max_length=1000
    )


# --------------------------------------------------
# Helper Function - Validate Active Session
# --------------------------------------------------

def validate_session(session_id: str):

    try:
        session = session_manager.get_session(session_id)

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    if not session.is_active:
        raise HTTPException(
            status_code=403,
            detail="Investigation session is closed."
        )

    return session


# --------------------------------------------------
# API 1 - Start Investigation Session
# --------------------------------------------------

@router.post("/sessions/start", status_code=201)
def start_session(request: SessionRequest):

    try:
        session = session_manager.start_session(
            request.investigator_name
        )

        return {
            "message": "Session started successfully",
            "session": session
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# API 2 - Get Active Sessions
# --------------------------------------------------

@router.get("/sessions/active")
def get_active_sessions():

    sessions = session_manager.get_active_sessions()

    return {
        "total_active_sessions": len(sessions),
        "sessions": sessions
    }


# --------------------------------------------------
# API 3 - End Investigation Session
# --------------------------------------------------

@router.post("/sessions/{session_id}/end")
def end_session(session_id: str):

    validate_session(session_id)

    try:
        session = session_manager.end_session(session_id)

        return {
            "message": "Session closed successfully",
            "session": session
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# API 4 - Retrieve CCTV Events
# --------------------------------------------------

@router.get("/events")
def get_events():

    try:
        events = load_events(
            BASE_DIR / "sample_data" / "events.json"
        )

        return {
            "total_events": len(events),
            "events": events
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Sample events file not found."
        )

    except ValueError:
        raise HTTPException(
            status_code=500,
            detail="Invalid sample event data."
        )


# --------------------------------------------------
# API 5 - Create Investigation Case
# --------------------------------------------------

@router.post("/cases/create", status_code=201)
def create_case(request: InvestigationRequest):

    session = validate_session(request.session_id)

    investigation = Investigation(
        case_title=request.case_title,
        investigator_name=session.investigator_name,
        description=request.description
    )

    investigations[investigation.investigation_id] = {
        "session_id": session.session_id,
        "case": investigation
    }

    return {
        "message": "Investigation case created successfully",
        "investigation": investigation
    }


# --------------------------------------------------
# API 6 - Retrieve Investigation Cases
# --------------------------------------------------

@router.get("/cases")
def get_cases(session_id: str):

    validate_session(session_id)

    cases = [
        record["case"]
        for record in investigations.values()
        if record["session_id"] == session_id
    ]

    return {
        "total_cases": len(cases),
        "cases": cases
    }


# --------------------------------------------------
# API 7 - Retrieve Individual Investigation Case
# --------------------------------------------------

@router.get("/cases/{investigation_id}")
def get_case_details(
    investigation_id: str,
    session_id: str
):

    validate_session(session_id)

    record = investigations.get(investigation_id)

    if record is None or record["session_id"] != session_id:
        raise HTTPException(
            status_code=404,
            detail="Investigation case not found."
        )

    return {
        "message": "Investigation case retrieved successfully",
        "investigation": record["case"]
    }

    # --------------------------------------------------
# Additional imports for PDF generation
# --------------------------------------------------

from fastapi import Response
from tempfile import TemporaryDirectory


# --------------------------------------------------
# Evidence Request Model
# --------------------------------------------------

class EvidenceRequest(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    session_id: str = Field(min_length=1)
    investigation_id: str = Field(min_length=1)
    event_id: str = Field(min_length=1)


# --------------------------------------------------
# Helper - Validate Investigation Case
# --------------------------------------------------

def validate_case(session_id, investigation_id):

    validate_session(session_id)

    record = investigations.get(investigation_id)

    if record is None or record["session_id"] != session_id:
        raise HTTPException(
            status_code=404,
            detail="Investigation case not found."
        )

    return record["case"]


# --------------------------------------------------
# Helper - Load Sample Events
# --------------------------------------------------

def get_sample_events():

    try:
        return load_events(
            BASE_DIR / "sample_data" / "events.json"
        )

    except (OSError, ValueError):
        raise HTTPException(
            status_code=500,
            detail="Unable to load sample event data."
        )


# --------------------------------------------------
# Helper - Generate Case Timeline
# --------------------------------------------------

def build_case_timeline(investigation_id):

    events = get_sample_events()

    records = evidence_manager.get_case_evidence(
        investigation_id
    )

    return timeline_manager.generate_case_timeline(
        events,
        records,
        investigation_id
    )


# --------------------------------------------------
# API 8 - Add Evidence
# --------------------------------------------------

@router.post("/evidence/add", status_code=201)
def add_evidence(request: EvidenceRequest):

    case = validate_case(
        request.session_id,
        request.investigation_id
    )

    events = get_sample_events()

    selected_event = next(
        (
            event for event in events
            if event.event_id == request.event_id
        ),
        None
    )

    if selected_event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found."
        )

    try:
        evidence = evidence_manager.add_evidence(
            case,
            selected_event
        )

        return {
            "message": "Evidence added successfully",
            "evidence": evidence
        }

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


# --------------------------------------------------
# API 9 - Retrieve Evidence
# --------------------------------------------------

@router.get("/evidence/{investigation_id}")
def get_evidence(
    investigation_id: str,
    session_id: str
):

    validate_case(session_id, investigation_id)

    records = evidence_manager.get_case_evidence(
        investigation_id
    )

    return {
        "investigation_id": investigation_id,
        "total_evidence": len(records),
        "evidence": records
    }


# --------------------------------------------------
# API 10 - Generate Investigation Timeline
# --------------------------------------------------

@router.get("/timeline/{investigation_id}")
def generate_timeline(
    investigation_id: str,
    session_id: str
):

    validate_case(session_id, investigation_id)

    timeline = build_case_timeline(investigation_id)

    duration = timeline_manager.calculate_duration(
        timeline
    )

    return {
        "investigation_id": investigation_id,
        "total_events": len(timeline),
        "duration_seconds": duration,
        "duration_minutes": round(duration / 60, 2),
        "timeline": timeline
    }


# --------------------------------------------------
# API 11 - Event Correlation
# --------------------------------------------------

@router.get("/correlations/{investigation_id}")
def generate_correlations(
    investigation_id: str,
    session_id: str
):

    validate_case(session_id, investigation_id)

    timeline = build_case_timeline(investigation_id)

    correlations = correlation_manager.correlate_events(
        timeline
    )

    return {
        "investigation_id": investigation_id,
        "total_correlations": len(correlations),
        "time_threshold": correlation_manager.time_threshold,
        "correlations": correlations,
        "message": "Investigator verification required."
    }


# --------------------------------------------------
# API 12 - Download PDF Investigation Report
# --------------------------------------------------

@router.get(
    "/report/{investigation_id}",
    response_class=Response,
    responses={
        200: {
            "content": {
                "application/pdf": {
                    "schema": {
                        "type": "string",
                        "format": "binary"
                    }
                }
            }
        }
    }
)
def download_report(
    investigation_id: str,
    session_id: str
):

    from demo_report import write_sample_report

    case = validate_case(
        session_id,
        investigation_id
    )

    records = evidence_manager.get_case_evidence(
        investigation_id
    )

    if not records:
        raise HTTPException(
            status_code=400,
            detail="Add evidence before generating a report."
        )

    timeline = build_case_timeline(investigation_id)

    correlations = correlation_manager.correlate_events(
        timeline
    )

    with TemporaryDirectory() as folder:

        report_path = Path(folder) / "investigation.pdf"

        write_sample_report(
            case,
            timeline,
            records,
            correlations,
            correlation_manager.time_threshold,
            report_path
        )

        pdf_data = report_path.read_bytes()

    return Response(
        content=pdf_data,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
                'attachment; filename="Investigation_Report.pdf"',
            "Cache-Control": "no-store"
        }
    )