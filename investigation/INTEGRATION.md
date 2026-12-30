# VISIONINVEST - Integration Guide

## Module Owner

Member 5 - Midhun

Investigation Management and Integration

## 1. Backend Integration

The investigation module provides a FastAPI APIRouter.

The backend developer can register the router in the
main FastAPI application after adapting dependencies,
authentication and storage.

```python
from investigation.routes import router as investigation_router

app.include_router(investigation_router)
```

The existing router uses the following URL prefix:

```text
/investigation
```

The demo_api.py file is used for standalone testing.

The main backend should use its existing FastAPI application.

## 2. AI Detection Input Format

The computer vision module should provide detection records
compatible with the following example.

```json
{
    "event_id": "EVT001",
    "camera_id": "CAM01",
    "timestamp": "2026-12-16T10:42:00+05:30",
    "location": "Main Entrance",
    "object_type": "Person",
    "description": "Person carrying a black backpack",
    "confidence": 0.95,
    "video_reference": "videos/cam01.mp4"
}
```

### Required Fields

| Field | Data Type |
|---|---|
| event_id | String |
| camera_id | String |
| timestamp | ISO 8601 datetime with timezone |
| location | String |
| object_type | String |
| description | String |
| confidence | Float between 0 and 1 |
| video_reference | String |

The final implementation should replace the sample JSON
loader with the team's database or event retrieval service.

## 3. Database Integration

The following logical entities require persistent storage.

- Investigation sessions
- Investigation cases
- Evidence records
- CCTV detection events
- Event correlations
- Investigation reports or report metadata

Coordinate database models with the backend developer
to avoid duplicate tables.

Use PostgreSQL, SQLAlchemy and Alembic according to
the shared backend architecture.

Timelines can be generated from stored event timestamps.

## 4. Authentication Integration

The backend must verify user identity and permissions
before granting access to Investigator Mode.

The current demonstration accepts an investigator name.
Production integration must obtain identity from the
authenticated user.

Session IDs alone must not grant access.

The backend must enforce case ownership, evidence access,
session expiry and authorized report downloads.

Active session listings must be restricted appropriately.

## 5. Frontend Integration

The React frontend can consume the investigation APIs
to implement the following screens.

- Investigator Mode
- Create Investigation Case
- Case Details
- Evidence Explorer
- Investigation Timeline
- Event Correlation
- PDF Report Download

The openapi.json file describes available endpoints
and request parameters.

## 6. PDF Integration

The current report generator is located in demo_report.py.

The report endpoint imports write_sample_report from
this file. Keep it available during integration.

Move the reusable report generation function into
investigation/report_manager.py during final integration
and update the import in routes.py.

Replace sample-data labels only when real detection data
and evidence are connected.

## 7. Dependency Integration

The standalone requirements.txt records development
environment dependencies.

Compare dependency versions with the main backend
before merging them.

Do not overwrite the shared backend requirements file.

## 8. Integration Testing Checklist

- Verify authenticated session creation.
- Verify persistent investigation case creation.
- Verify real AI detection retrieval.
- Verify evidence storage and retrieval.
- Verify timeline ordering.
- Verify event correlation results.
- Verify PDF generation and downloads.
- Verify unauthorized access is rejected.
- Verify data survives application restarts.
- Verify frontend and backend communication.
- Run complete end-to-end investigation workflow.