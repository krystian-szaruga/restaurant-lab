import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="API3-01: GET /delivery/orders exposes customer contact and address fields - open finding",
)
def test_when_delivery_orders_are_returned_then_sensitive_customer_fields_are_not_exposed(
    base_url,
):
    response = requests.get(f"{base_url}/delivery/orders")

    assert response.status_code == 200

    sensitive_fields = {"phone_number", "delivery_address", "user_id"}
    leaked_fields = {
        field
        for order in response.json()
        for field in sensitive_fields
        if field in order
    }

    assert not leaked_fields, (
        f"API3: delivery orders endpoint exposes sensitive customer fields "
        f"{sorted(leaked_fields)} - excessive data exposure"
    )
