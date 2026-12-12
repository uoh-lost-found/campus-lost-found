import pytest

from app import create_app

ADMIN = {"X-Admin-Key": "dev-admin"}
LOST = {"category": "wallet", "location": "CS Block", "when": "2026-12-01T10:30",
        "description": "black leather wallet"}
FOUND = {"category": "wallet", "location": "CS Block", "when": "2026-12-01T14:00",
         "description": "black wallet near stairs", "photo": "wallet.jpg",
         "colour": "Black", "brand": "Hidesign"}


@pytest.fixture
def client():
    return create_app().test_client()


def publish_found(client):
    item = client.post("/found", json=FOUND).get_json()
    client.post(f"/admin/{item['id']}/approve", headers=ADMIN)
    return item["id"]


def test_lost_report_starts_pending(client):
    r = client.post("/lost", json=LOST)
    assert r.status_code == 201
    assert r.get_json()["status"] == "pending"


def test_lost_report_needs_location(client):
    r = client.post("/lost", json={**LOST, "location": ""})
    assert r.status_code == 400


def test_unknown_category_is_rejected(client):
    assert client.post("/lost", json={**LOST, "category": "laptop"}).status_code == 400


def test_found_report_needs_photo(client):
    bad = {k: v for k, v in FOUND.items() if k != "photo"}
    assert client.post("/found", json=bad).status_code == 400


def test_pending_items_are_not_searchable(client):
    client.post("/lost", json=LOST)
    assert client.get("/items").get_json() == []


def test_admin_approval_publishes_item(client):
    item = client.post("/lost", json=LOST).get_json()
    client.post(f"/admin/{item['id']}/approve", headers=ADMIN)
    assert len(client.get("/items?q=wallet").get_json()) == 1


def test_normal_user_cannot_approve(client):
    item = client.post("/lost", json=LOST).get_json()
    assert client.post(f"/admin/{item['id']}/approve").status_code == 403


def test_matching_ranks_same_location_first(client):
    lost = client.post("/lost", json=LOST).get_json()
    good = publish_found(client)
    other = client.post("/found", json={**FOUND, "location": "Library"}).get_json()
    client.post(f"/admin/{other['id']}/approve", headers=ADMIN)
    result = client.get(f"/admin/{lost['id']}/matches", headers=ADMIN).get_json()
    assert result[0]["found_id"] == good


def test_wrong_ownership_details_are_refused(client):
    fid = publish_found(client)
    r = client.post("/claims", json={"found_id": fid, "colour": "red", "brand": "Nike"})
    assert r.status_code == 403


def test_proof_details_are_never_shown(client):
    fid = publish_found(client)
    assert "proof" not in client.get("/items").get_json()[0]
    assert fid == 1


def test_handover_needs_verification(client):
    fid = publish_found(client)
    assert client.post(f"/admin/{fid}/handover", headers=ADMIN).status_code == 409
    client.post("/claims", json={"found_id": fid, "colour": "black", "brand": "hidesign"})
    r = client.post(f"/admin/{fid}/handover", headers=ADMIN)
    assert r.get_json()["status"] == "resolved"
