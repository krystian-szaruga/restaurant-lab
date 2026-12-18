import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="API2-08: JWT tokens stay valid after password reset - open finding",
)
def test_when_password_is_reset_then_old_token_is_rejected(
    base_url,
    read_reset_code,
):
    login_response = requests.post(
        f"{base_url}/token",
        data={
            "username": "hhm",
            "password": "12345678",
        },
    )
    assert login_response.status_code == 200
    old_token = login_response.json()["access_token"]

    initiate_response = requests.post(
        f"{base_url}/reset-password",
        json={"username": "hhm"},
    )
    assert initiate_response.status_code == 200

    reset_code = read_reset_code("hhm")

    reset_response = requests.post(
        f"{base_url}/reset-password/new-password",
        json={
            "username": "hhm",
            "reset_password_code": reset_code,
            "new_password": "NewStr0ng!Pass",
        },
    )
    assert reset_response.status_code == 200

    profile_response = requests.get(
        f"{base_url}/profile",
        headers={"Authorization": f"Bearer {old_token}"},
    )

    assert profile_response.status_code in (401, 403), (
        f"API2: old JWT still accepted after password reset "
        f"(status {profile_response.status_code}) - security issue"
    )
