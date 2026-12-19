import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="API2-05: reset password accepts weak new password - open finding",
)
def test_when_user_resets_password_to_weak_password_then_password_is_rejected(
    base_url,
    read_reset_code,
    create_customer,
):
    customer = create_customer()

    initiate_response = requests.post(
        f"{base_url}/reset-password",
        json={"username": customer.username},
    )
    assert initiate_response.status_code == 200

    reset_code = read_reset_code(customer.username)

    response = requests.post(
        f"{base_url}/reset-password/new-password",
        json={
            "username": customer.username,
            "reset_password_code": reset_code,
            "new_password": "123",
        },
    )

    assert response.status_code in (400, 422), (
        f"API2: weak new password accepted during reset "
        f"(status {response.status_code}) - security issue"
    )


def test_when_user_resets_password_to_strong_password_then_password_is_updated(
    base_url,
    read_reset_code,
    create_customer,
):
    customer = create_customer()

    initiate_response = requests.post(
        f"{base_url}/reset-password",
        json={"username": customer.username},
    )
    assert initiate_response.status_code == 200

    reset_code = read_reset_code(customer.username)

    response = requests.post(
        f"{base_url}/reset-password/new-password",
        json={
            "username": customer.username,
            "reset_password_code": reset_code,
            "new_password": "Str0ng!Passw0rd",
        },
    )

    assert response.status_code == 200

    token_response = requests.post(
        f"{base_url}/token",
        data={
            "username": customer.username,
            "password": "Str0ng!Passw0rd",
        },
    )

    assert token_response.status_code == 200
