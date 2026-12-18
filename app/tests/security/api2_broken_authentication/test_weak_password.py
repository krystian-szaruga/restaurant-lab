import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="API2-03: registration accepts weak password - open finding",
)
def test_when_user_registers_with_weak_password_then_registration_is_rejected(base_url):
    response = requests.post(
        f"{base_url}/register",
        json={
            "username": "weakpassuser",
            "password": "123",
            "phone_number": "(505) 000-0001",
            "first_name": "Weak",
            "last_name": "Password",
        },
    )

    assert response.status_code in (400, 422), (
        f"API2: weak password accepted during registration "
        f"(status {response.status_code}) - security issue"
    )


def test_when_user_registers_with_strong_password_then_account_is_created(base_url):
    response = requests.post(
        f"{base_url}/register",
        json={
            "username": "strongpassuser",
            "password": "Str0ng!Passw0rd",
            "phone_number": "(505) 000-0002",
            "first_name": "Strong",
            "last_name": "Password",
        },
    )

    assert response.status_code == 201
    assert response.json()["username"] == "strongpassuser"
