from datetime import datetime
from uuid import uuid4

from pydantic import BaseModel, Field, AwareDatetime


class Investigation(BaseModel):
    investigation_id: str = Field(default_factory=lambda: str(uuid4()))
    case_title: str
    investigator_name: str
    description: str
    created_at: AwareDatetime = Field(
        default_factory=lambda: datetime.now().astimezone()
    )
    status: str = "Active"


class InvestigationSession(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid4()))
    investigator_name: str
    start_time: AwareDatetime = Field(
        default_factory=lambda: datetime.now().astimezone()
    )
    end_time: AwareDatetime | None = None
    is_active: bool = True


class Event(BaseModel):
    event_id: str
    camera_id: str
    timestamp: AwareDatetime
    location: str
    object_type: str
    description: str
    confidence: float = Field(ge=0, le=1)
    video_reference: str


class Evidence(BaseModel):
    evidence_id: str = Field(default_factory=lambda: str(uuid4()))
    investigation_id: str
    event_id: str
    evidence_type: str
    file_path: str
    description: str
    collected_at: AwareDatetime = Field(
        default_factory=lambda: datetime.now().astimezone()
    )


class EventCorrelation(BaseModel):
    source_event_id: str
    related_event_id: str
    correlation_reason: str
    time_difference_seconds: float = Field(ge=0)
    review_status: str = "Pending"