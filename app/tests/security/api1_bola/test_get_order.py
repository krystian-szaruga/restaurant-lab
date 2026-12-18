import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="BOLA-01: GET /orders/{id} returns another customer's order - open finding",
)
def test_when_customer_requests_other_users_order_then_access_is_denied(base_url):
    alice_headers = _auth_headers(base_url, "alicesmith", "password456")
    john_headers = _auth_headers(base_url, "johndoe", "password123")

    alice_orders = requests.get(
        f"{base_url}/orders",
        headers=alice_headers,
    )
    alice_order = alice_orders.json()[0]

    response = requests.get(
        f"{base_url}/orders/{alice_order['id']}",
        headers=john_headers,
    )

    assert response.status_code in (403, 404), (
        f"BOLA: order {alice_order['id']} returned to another customer "
        f"(status {response.status_code}) - security issue"
    )


def test_when_customer_requests_own_order_then_order_is_returned(base_url):
    john_headers = _auth_headers(base_url, "johndoe", "password123")

    john_orders = requests.get(
        f"{base_url}/orders",
        headers=john_headers,
    )
    john_order = john_orders.json()[0]

    response = requests.get(
        f"{base_url}/orders/{john_order['id']}",
        headers=john_headers,
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == john_order["user_id"]


def _auth_headers(base_url, username, password):
    response = requests.post(
        f"{base_url}/token",
        data={
            "username": username,
            "password": password,
        },
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
