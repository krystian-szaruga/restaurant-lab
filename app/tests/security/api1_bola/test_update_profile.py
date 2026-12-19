import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="BOLA-02: PUT /profile updates another user's profile - open finding",
)
def test_when_customer_updates_other_users_profile_then_access_is_denied(
    base_url,
    create_customer,
):
    attacker = create_customer()
    victim = create_customer()

    response = requests.put(
        f"{base_url}/profile",
        headers=attacker.headers,
        json={
            "username": victim.username,
            "first_name": "hacked",
        },
    )

    assert response.status_code in (403, 404), (
        f"BOLA: customer updated another user's profile "
        f"(status {response.status_code}) - security issue, fix ASAP"
    )


def test_when_customer_updates_own_profile_then_profile_is_updated(
    base_url,
    create_customer,
):
    customer = create_customer()

    response = requests.put(
        f"{base_url}/profile",
        headers=customer.headers,
        json={
            "username": customer.username,
            "first_name": "Johnny",
        },
    )

    assert response.status_code == 200
    assert response.json()["first_name"] == "Johnny"
