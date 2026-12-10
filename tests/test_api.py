from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_transfer_calculates_fee_and_total():
    response = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": "100.00"}
    )
    assert response.status_code == 201
    body = response.json()
    assert body["fee"] == "3.00"
    assert body["total"] == "103.00"
    assert body["status"] == "PENDING"


def test_create_transfer_rejects_amount_below_minimum():
    response = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": "5"}
    )
    assert response.status_code == 400
    assert "between 10 and 1000" in response.json()["detail"]


def test_create_transfer_rejects_recipient_of_another_customer():
    response = client.post(
        "/transfers", json={"customerId": 2, "recipientId": 1, "amount": "50"}
    )
    assert response.status_code == 400
    assert "does not belong" in response.json()["detail"]


def test_get_missing_transfer_returns_404():
    response = client.get("/transfers/999999")
    assert response.status_code == 404


def test_cancel_pending_transfer_then_cancel_again_returns_409():
    created = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 2, "amount": "20"}
    ).json()

    first = client.patch(f"/transfers/{created['id']}/cancel")
    assert first.status_code == 200
    assert first.json()["status"] == "CANCELLED"

    second = client.patch(f"/transfers/{created['id']}/cancel")
    assert second.status_code == 409

def test_home_page_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "Wiremit Transfers" in response.text