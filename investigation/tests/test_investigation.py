import pytest
from fastapi.testclient import TestClient

from demo_api import app
from investigation import routes


@pytest.fixture
def client(monkeypatch):

    monkeypatch.setattr(
        routes, "session_manager", routes.SessionManager()
    )

    monkeypatch.setattr(
        routes, "evidence_manager", routes.EvidenceManager()
    )

    monkeypatch.setattr(routes, "investigations", {})

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def session_id(client):

    response = client.post(
        "/investigation/sessions/start",
        json={"investigator_name": "Midhun"}
    )

    assert response.status_code == 201

    return response.json()["session"]["session_id"]


@pytest.fixture
def case_id(client, session_id):

    response = client.post(
        "/investigation/cases/create",
        json={
            "session_id": session_id,
            "case_title": "Backpack Investigation",
            "description": "Testing CCTV investigation"
        }
    )

    assert response.status_code == 201

    return response.json()["investigation"]["investigation_id"]


@pytest.fixture
def collected_evidence(client, session_id, case_id):

    for event_id in ["EVT003", "EVT001", "EVT002"]:

        response = client.post(
            "/investigation/evidence/add",
            json={
                "session_id": session_id,
                "investigation_id": case_id,
                "event_id": event_id
            }
        )

        assert response.status_code == 201

    return case_id


# Test 1 - Start session
def test_start_session(client):

    response = client.post(
        "/investigation/sessions/start",
        json={"investigator_name": "Midhun"}
    )

    assert response.status_code == 201
    assert response.json()["session"]["is_active"] is True


# Test 2 - Duplicate session prevention
def test_duplicate_session(client, session_id):

    response = client.post(
        "/investigation/sessions/start",
        json={"investigator_name": "Midhun"}
    )

    assert response.status_code == 400


# Test 3 - Active sessions
def test_active_sessions(client, session_id):

    response = client.get(
        "/investigation/sessions/active"
    )

    assert response.status_code == 200
    assert response.json()["total_active_sessions"] == 1


# Test 4 - End session
def test_end_session(client, session_id):

    response = client.post(
        f"/investigation/sessions/{session_id}/end"
    )

    assert response.status_code == 200
    assert response.json()["session"]["is_active"] is False
    assert response.json()["session"]["end_time"] is not None


# Test 5 - Retrieve events
def test_get_events(client):

    response = client.get("/investigation/events")

    assert response.status_code == 200
    assert response.json()["total_events"] == 4


# Test 6 - Create case
def test_create_case(client, session_id, case_id):

    assert case_id
    assert isinstance(case_id, str)


# Test 7 - Retrieve cases
def test_get_cases(client, session_id, case_id):

    response = client.get(
        "/investigation/cases",
        params={"session_id": session_id}
    )

    assert response.status_code == 200
    assert response.json()["total_cases"] == 1


# Test 8 - Individual case
def test_case_details(client, session_id, case_id):

    response = client.get(
        f"/investigation/cases/{case_id}",
        params={"session_id": session_id}
    )

    assert response.status_code == 200

    assert (
        response.json()["investigation"]["case_title"]
        == "Backpack Investigation"
    )


# Test 9 - Add evidence
def test_add_evidence(client, session_id, case_id):

    response = client.post(
        "/investigation/evidence/add",
        json={
            "session_id": session_id,
            "investigation_id": case_id,
            "event_id": "EVT001"
        }
    )

    assert response.status_code == 201
    assert response.json()["evidence"]["event_id"] == "EVT001"


# Test 10 - Duplicate evidence
def test_duplicate_evidence(
    client, session_id, collected_evidence
):

    response = client.post(
        "/investigation/evidence/add",
        json={
            "session_id": session_id,
            "investigation_id": collected_evidence,
            "event_id": "EVT001"
        }
    )

    assert response.status_code == 409


# Test 11 - Invalid event
def test_invalid_event(client, session_id, case_id):

    response = client.post(
        "/investigation/evidence/add",
        json={
            "session_id": session_id,
            "investigation_id": case_id,
            "event_id": "EVT999"
        }
    )

    assert response.status_code == 404


# Test 12 - Retrieve evidence
def test_get_evidence(
    client, session_id, collected_evidence
):

    response = client.get(
        f"/investigation/evidence/{collected_evidence}",
        params={"session_id": session_id}
    )

    assert response.status_code == 200
    assert response.json()["total_evidence"] == 3


# Test 13 - Timeline reconstruction
def test_timeline(
    client, session_id, collected_evidence
):

    response = client.get(
        f"/investigation/timeline/{collected_evidence}",
        params={"session_id": session_id}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["total_events"] == 3
    assert data["duration_seconds"] == 300

    assert [
        event["event_id"] for event in data["timeline"]
    ] == ["EVT001", "EVT002", "EVT003"]


# Test 14 - Event correlation
def test_correlation(
    client, session_id, collected_evidence
):

    response = client.get(
        f"/investigation/correlations/{collected_evidence}",
        params={"session_id": session_id}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["total_correlations"] == 2
    assert data["time_threshold"] == 180

    assert [
        item["time_difference_seconds"]
        for item in data["correlations"]
    ] == [120, 180]


# Test 15 - PDF generation
def test_pdf_report(
    client, session_id, collected_evidence
):

    response = client.get(
        f"/investigation/report/{collected_evidence}",
        params={"session_id": session_id}
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF-")


# Test 16 - Invalid session
def test_invalid_session(client):

    response = client.get(
        "/investigation/cases",
        params={"session_id": "invalid-session"}
    )

    assert response.status_code == 404


# Test 17 - Closed session access
def test_closed_session(client, session_id):

    client.post(
        f"/investigation/sessions/{session_id}/end"
    )

    response = client.get(
        "/investigation/cases",
        params={"session_id": session_id}
    )

    assert response.status_code == 403


# Test 18 - Report without evidence
def test_empty_report(client, session_id, case_id):

    response = client.get(
        f"/investigation/report/{case_id}",
        params={"session_id": session_id}
    )

    assert response.status_code == 400


# Test 19 - Prevent access from another session
def test_other_session_access(client, case_id):

    response = client.post(
        "/investigation/sessions/start",
        json={"investigator_name": "Another Investigator"}
    )

    other_session = response.json()["session"]["session_id"]

    response = client.get(
        f"/investigation/cases/{case_id}",
        params={"session_id": other_session}
    )

    assert response.status_code == 404


# Test 20 - Empty investigator name
def test_empty_name(client):

    response = client.post(
        "/investigation/sessions/start",
        json={"investigator_name": ""}
    )

    assert response.status_code == 422