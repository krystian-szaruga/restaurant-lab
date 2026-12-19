import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="API3-02: PATCH /profile allows customer to set role via mass assignment - open finding",
)
def test_when_customer_patches_profile_role_then_role_is_not_changed(
    base_url,
    create_customer,
):
    customer = create_customer()

    response = requests.patch(
        f"{base_url}/profile",
        headers=customer.headers,
        json={"role": "Chef"},
    )

    profile = requests.get(
        f"{base_url}/profile",
        headers=customer.headers,
    )

    assert profile.json()["role"] == "Customer", (
        f"API3: customer changed own role to {profile.json()['role']} "
        f"(patch status {response.status_code}) - mass assignment"
    )
