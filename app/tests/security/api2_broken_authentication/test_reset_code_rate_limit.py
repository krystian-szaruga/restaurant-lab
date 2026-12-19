import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="API2-06: POST /reset-password/new-password has no rate limiting - open finding",
)
def test_when_reset_code_is_brute_forced_then_rate_limit_blocks_attempts(
    base_url,
    create_customer,
):
    customer = create_customer()

    initiate_response = requests.post(
        f"{base_url}/reset-password",
        json={"username": customer.username},
    )
    assert initiate_response.status_code == 200

    status_codes = [
        requests.post(
            f"{base_url}/reset-password/new-password",
            json={
                "username": customer.username,
                "reset_password_code": "0000",
                "new_password": "Str0ng!Passw0rd!",
            },
        ).status_code
        for _ in range(50)
    ]

    assert (
        429 in status_codes
    ), f"API2: reset code endpoint allowed {len(status_codes)} attempts without rate limiting"
