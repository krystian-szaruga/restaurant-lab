import base64
import json

import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="API2-01: JWT signature is not verified, forged token accepted - open finding",
)
def test_when_token_has_forged_signature_then_access_is_denied(
    base_url,
    create_customer,
):
    customer = create_customer()
    forged_token = _forged_token(customer.username)

    response = requests.get(
        f"{base_url}/profile",
        headers={"Authorization": f"Bearer {forged_token}"},
    )

    assert response.status_code in (
        401,
        403,
    ), f"API2: forged token accepted (status {response.status_code}) - security issue"


@pytest.mark.xfail(
    strict=True,
    reason="API2-01: forged JWT grants chef access to admin endpoint - open finding",
)
def test_when_admin_endpoint_is_called_with_forged_chef_token_then_access_is_denied(
    base_url,
):
    forged_token = _forged_token("chef")

    response = requests.get(
        f"{base_url}/admin/stats/disk",
        headers={"Authorization": f"Bearer {forged_token}"},
    )

    assert response.status_code in (401, 403), (
        f"API2: forged chef token accessed admin endpoint "
        f"(status {response.status_code}) - security issue"
    )


def test_when_token_is_valid_then_profile_is_returned(base_url, create_customer):
    customer = create_customer()
    token_response = requests.post(
        f"{base_url}/token",
        data={
            "username": customer.username,
            "password": customer.password,
        },
    )
    token = token_response.json()["access_token"]

    response = requests.get(
        f"{base_url}/profile",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["username"] == customer.username


def _forged_token(username):
    header = _encode({"alg": "HS256", "typ": "JWT"})
    payload = _encode({"sub": username})
    signature = _encode("invalid-signature")
    return f"{header}.{payload}.{signature}"


def _encode(data):
    if isinstance(data, str):
        raw = data.encode()
    else:
        raw = json.dumps(data).encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()
