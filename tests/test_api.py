import pytest
import database
from app import app


# A "fixture" prepares something fresh before each test.
@pytest.fixture
def client(tmp_path, monkeypatch):
    # use a temporary database so your real app.db is never touched
    monkeypatch.setattr(database, "DB_NAME", str(tmp_path / "test.db"))
    database.init_db()
    return app.test_client()   # a fake browser to call the API


def add_ward(client, name="ICU", total=20, occupied=10):
    # helper so we don't repeat ourselves
    return client.post("/api/beds", json={
        "ward_name": name, "total_beds": total, "occupied_beds": occupied
    })


def test_add_and_get_ward(client):
    assert add_ward(client).status_code == 201
    wards = client.get("/api/beds").get_json()
    assert len(wards) == 1
    assert wards[0]["ward_name"] == "ICU"


def test_duplicate_ward_rejected(client):
    add_ward(client)
    assert add_ward(client).status_code == 409


def test_add_invalid_counts_rejected(client):
    assert add_ward(client, total=10, occupied=15).status_code == 400


def test_update_occupancy(client):
    ward_id = add_ward(client).get_json()["id"]
    response = client.post("/api/update-bed-status",
                           json={"id": ward_id, "occupied_beds": 19})
    assert response.status_code == 200
    assert client.get("/api/beds").get_json()[0]["occupied_beds"] == 19


def test_update_too_many_patients(client):
    ward_id = add_ward(client).get_json()["id"]
    response = client.post("/api/update-bed-status",
                           json={"id": ward_id, "occupied_beds": 25})
    assert response.status_code == 400


def test_update_unknown_ward(client):
    response = client.post("/api/update-bed-status",
                           json={"id": 999, "occupied_beds": 5})
    assert response.status_code == 404

def test_delete_ward(client):
    ward_id = add_ward(client).get_json()["id"]
    assert client.delete(f"/api/beds/{ward_id}").status_code == 200
    assert client.get("/api/beds").get_json() == []   # list is empty again


def test_delete_unknown_ward(client):
    assert client.delete("/api/beds/999").status_code == 404