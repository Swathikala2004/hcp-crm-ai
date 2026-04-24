"""Tests for HCP and Interaction API endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.models import HCP


@pytest.fixture(autouse=True)
def setup_db():
    """Create tables before each test, drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_hcp(client):
    """Create a sample HCP and return its data."""
    resp = client.post("/api/hcps/", json={
        "name": "Dr. Test Smith",
        "specialty": "Oncology",
        "institution": "Test Hospital",
    })
    return resp.json()


# --- Health ---

def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


# --- HCP Endpoints ---

def test_create_hcp(client):
    resp = client.post("/api/hcps/", json={
        "name": "Dr. Jane Doe",
        "specialty": "Cardiology",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Dr. Jane Doe"
    assert data["specialty"] == "Cardiology"
    assert "id" in data


def test_create_hcp_missing_name(client):
    resp = client.post("/api/hcps/", json={"specialty": "Cardiology"})
    assert resp.status_code == 422  # Validation error


def test_list_hcps(client, sample_hcp):
    resp = client.get("/api/hcps/")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_search_hcps(client, sample_hcp):
    resp = client.get("/api/hcps/?search=Test")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["name"] == "Dr. Test Smith"


def test_search_hcps_no_results(client, sample_hcp):
    resp = client.get("/api/hcps/?search=NonExistent")
    assert resp.status_code == 200
    assert len(resp.json()) == 0


def test_get_hcp_by_id(client, sample_hcp):
    hcp_id = sample_hcp["id"]
    resp = client.get(f"/api/hcps/{hcp_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Dr. Test Smith"


def test_get_hcp_not_found(client):
    resp = client.get("/api/hcps/999")
    assert resp.status_code == 404


# --- Interaction Endpoints ---

def test_create_interaction(client, sample_hcp):
    resp = client.post("/api/interactions/", json={
        "hcp_id": sample_hcp["id"],
        "interaction_type": "meeting",
        "date": "2025-04-15",
        "time": "10:30",
        "topics": "Discussed new drug efficacy",
        "sentiment": "positive",
        "outcomes": "Doctor interested",
        "attendees": [{"name": "Dr. Test Smith"}, {"name": "Sales Rep"}],
        "materials": [{"material_name": "Product Brochure"}],
        "samples": [{"sample_name": "Drug X 50mg", "quantity": 2}],
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["hcp_id"] == sample_hcp["id"]
    assert data["interaction_type"] == "meeting"
    assert data["sentiment"] == "positive"
    assert len(data["attendees"]) == 2
    assert len(data["materials"]) == 1
    assert len(data["samples"]) == 1


def test_create_interaction_invalid_hcp(client):
    resp = client.post("/api/interactions/", json={
        "hcp_id": 9999,
        "date": "2025-04-15",
    })
    assert resp.status_code == 400


def test_create_interaction_invalid_date(client, sample_hcp):
    resp = client.post("/api/interactions/", json={
        "hcp_id": sample_hcp["id"],
        "date": "not-a-date",
    })
    assert resp.status_code == 422


def test_create_interaction_invalid_sentiment(client, sample_hcp):
    resp = client.post("/api/interactions/", json={
        "hcp_id": sample_hcp["id"],
        "date": "2025-04-15",
        "sentiment": "angry",
    })
    assert resp.status_code == 422


def test_list_interactions(client, sample_hcp):
    # Create one
    client.post("/api/interactions/", json={
        "hcp_id": sample_hcp["id"],
        "date": "2025-04-15",
        "topics": "Test topic",
    })
    resp = client.get("/api/interactions/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_list_interactions_filter_by_hcp(client, sample_hcp):
    client.post("/api/interactions/", json={
        "hcp_id": sample_hcp["id"],
        "date": "2025-04-15",
    })
    resp = client.get(f"/api/interactions/?hcp_id={sample_hcp['id']}")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_get_interaction_by_id(client, sample_hcp):
    create_resp = client.post("/api/interactions/", json={
        "hcp_id": sample_hcp["id"],
        "date": "2025-04-15",
        "topics": "Specific topic",
    })
    ix_id = create_resp.json()["id"]
    resp = client.get(f"/api/interactions/{ix_id}")
    assert resp.status_code == 200
    assert resp.json()["topics"] == "Specific topic"


def test_get_interaction_not_found(client):
    resp = client.get("/api/interactions/999")
    assert resp.status_code == 404


def test_update_interaction(client, sample_hcp):
    create_resp = client.post("/api/interactions/", json={
        "hcp_id": sample_hcp["id"],
        "date": "2025-04-15",
        "sentiment": "neutral",
    })
    ix_id = create_resp.json()["id"]

    update_resp = client.put(f"/api/interactions/{ix_id}", json={
        "sentiment": "positive",
        "topics": "Updated topics",
        "outcomes": "New outcome",
    })
    assert update_resp.status_code == 200
    data = update_resp.json()
    assert data["sentiment"] == "positive"
    assert data["topics"] == "Updated topics"
    assert data["outcomes"] == "New outcome"


def test_update_interaction_not_found(client):
    resp = client.put("/api/interactions/999", json={"topics": "test"})
    assert resp.status_code == 404


def test_delete_interaction(client, sample_hcp):
    create_resp = client.post("/api/interactions/", json={
        "hcp_id": sample_hcp["id"],
        "date": "2025-04-15",
    })
    ix_id = create_resp.json()["id"]

    del_resp = client.delete(f"/api/interactions/{ix_id}")
    assert del_resp.status_code == 200

    # Confirm deleted
    get_resp = client.get(f"/api/interactions/{ix_id}")
    assert get_resp.status_code == 404


def test_delete_interaction_not_found(client):
    resp = client.delete("/api/interactions/999")
    assert resp.status_code == 404


# --- Interaction with time validation ---

def test_create_interaction_invalid_time(client, sample_hcp):
    resp = client.post("/api/interactions/", json={
        "hcp_id": sample_hcp["id"],
        "date": "2025-04-15",
        "time": "25:00",
    })
    assert resp.status_code == 422


def test_create_interaction_minimal(client, sample_hcp):
    """Minimal interaction — just HCP and date."""
    resp = client.post("/api/interactions/", json={
        "hcp_id": sample_hcp["id"],
        "date": "2025-04-15",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["sentiment"] == "neutral"
    assert data["interaction_type"] == "meeting"
