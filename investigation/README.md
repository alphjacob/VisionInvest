# VISIONINVEST
## Investigation Management and Integration Module

### Developer Information

- Developer: Midhun
- Team Member: Member 5
- Role: Investigation Management and Integration Developer
- Programming Language: Python
- Development Environment: Visual Studio Code

## 1. Project Overview

This module provides investigation management functionality
for the VISIONINVEST AI-powered CCTV investigation system.

It supports investigation sessions, case creation, evidence
management, chronological timeline reconstruction, event
correlation and PDF investigation report generation.

The current standalone implementation uses sample CCTV
detection data for development and testing.

## 2. Implemented Features

- Investigation session creation and termination
- Active session retrieval
- Duplicate session prevention
- Investigation case creation
- Investigation case retrieval
- CCTV event retrieval
- Evidence reference management
- Duplicate evidence prevention
- Chronological timeline reconstruction
- Multi-camera event correlation
- PDF investigation report generation
- REST API integration
- Automated API testing

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| FastAPI | REST API development |
| Pydantic | Data validation |
| Uvicorn | Local API server |
| ReportLab | PDF report generation |
| Pytest | Automated testing |
| HTTPX | API testing support |
| JSON | Sample detection data |
| Git | Version control |

## 4. Project Structure

```text
VisionInvest-Member5/
├── investigation/
│   ├── __init__.py
│   ├── models.py
│   ├── session_manager.py
│   ├── evidence_manager.py
│   ├── timeline_manager.py
│   ├── correlation_manager.py
│   ├── event_loader.py
│   └── routes.py
├── sample_data/
│   └── events.json
├── tests/
│   └── test_investigation.py
├── reports/
├── demo_api.py
├── demo_session.py
├── demo_evidence.py
├── demo_timeline.py
├── demo_correlation.py
├── demo_report.py
├── requirements.txt
├── openapi.json
├── .gitignore
└── README.md
```

## 5. Installation

Open Command Prompt inside the project directory.

### Create Virtual Environment

```cmd
python -m venv .venv
```

### Activate Virtual Environment

```cmd
.venv\Scripts\activate
```

### Install Dependencies

```cmd
python -m pip install -r requirements.txt
```

## 6. Run the Investigation API

```cmd
python -m uvicorn demo_api:app --reload --port 8001
```

### Swagger API Documentation

http://127.0.0.1:8001/docs

### ReDoc Documentation

http://127.0.0.1:8001/redoc

## 7. API Endpoints

| Method | Endpoint | Function |
|---|---|---|
| POST | /investigation/sessions/start | Start session |
| GET | /investigation/sessions/active | Active sessions |
| POST | /investigation/sessions/{session_id}/end | End session |
| GET | /investigation/events | Retrieve events |
| POST | /investigation/cases/create | Create case |
| GET | /investigation/cases | Retrieve cases |
| GET | /investigation/cases/{investigation_id} | Case details |
| POST | /investigation/evidence/add | Add evidence |
| GET | /investigation/evidence/{investigation_id} | Retrieve evidence |
| GET | /investigation/timeline/{investigation_id} | Generate timeline |
| GET | /investigation/correlations/{investigation_id} | Correlate events |
| GET | /investigation/report/{investigation_id} | Download PDF |

## 8. Investigation Workflow

1. Start an investigation session.
2. Create an investigation case.
3. Retrieve available CCTV detection events.
4. Select relevant events as evidence.
5. Retrieve collected evidence.
6. Generate the chronological timeline.
7. Identify potentially related events.
8. Generate and download the PDF report.
9. Close the investigation session.

## 9. Event Correlation Algorithm

The current implementation uses rule-based event correlation.

Events are considered potential matches when they:

- Originate from different cameras.
- Have the same object category.
- Occur within a configurable time threshold.

The default time threshold is 180 seconds.

All generated correlations require investigator verification.
Correlation does not establish the identity of an individual.

## 10. Timeline Reconstruction

The timeline manager arranges selected investigation events
in chronological order using timezone-aware CCTV timestamps.

It calculates the total duration between the earliest and
latest selected events.

## 11. PDF Report Generation

ReportLab generates PDF investigation reports containing:

- Investigation case information
- Investigator name
- Evidence references
- Camera information
- Event timestamps
- Detection confidence
- Chronological timeline
- Potential event correlations
- Investigation review summary

## 12. Automated Testing

Run the following command:

```cmd
python -m pytest tests/test_investigation.py -v
```

### Recorded Test Results

| Metric | Result |
|---|---|
| Test date | 20 December 2026 |
| Total tests | 20 |
| Passed | 20 |
| Failed | 0 |
| Warnings | 1 |
| Pass rate | 100% |
| Execution time | 3.38 seconds |

The warning concerns deprecated HTTPX support in
Starlette TestClient.

These results apply to the standalone sample-data module.

## 13. Current Limitations

- Investigation data is stored in memory.
- Server restarts clear sessions, cases and evidence.
- CCTV events are loaded from sample JSON data.
- Evidence records contain video references.
- Authentication and authorization require backend integration.
- Event correlations require human verification.
- Real CCTV footage and snapshots are not included.
- The API is intended for local development and testing.

## 14. Pending Team Integration

- PostgreSQL database persistence
- SQLAlchemy database models
- Alembic migrations
- Authenticated Investigator Mode
- AI detection result integration
- React frontend integration
- Actual CCTV evidence storage
- End-to-end system testing

## 15. Development Status

The standalone investigation module has been implemented
and tested using sample detection and evidence data.

The module is prepared for collaborative backend integration.