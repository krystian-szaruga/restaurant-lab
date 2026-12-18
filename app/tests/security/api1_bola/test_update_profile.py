import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="BOLA-02: PUT /profile updates another user's profile - open finding",
)
def test_when_customer_updates_other_users_profile_then_access_is_denied(base_url):
    john_headers = _auth_headers(base_url, "johndoe", "password123")

    response = requests.put(
        f"{base_url}/profile",
        headers=john_headers,
        json={
            "username": "alicesmith",
            "first_name": "hacked",
        },
    )

    assert response.status_code in (403, 404), (
        f"BOLA: customer updated another user's profile "
        f"(status {response.status_code}) - security issue, fix ASAP"
    )


def test_when_customer_updates_own_profile_then_profile_is_updated(base_url):
    john_headers = _auth_headers(base_url, "johndoe", "password123")

    response = requests.put(
        f"{base_url}/profile",
        headers=john_headers,
        json={
            "username": "johndoe",
            "first_name": "Johnny",
        },
    )

    assert response.status_code == 200
    assert response.json()["first_name"] == "Johnny"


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
