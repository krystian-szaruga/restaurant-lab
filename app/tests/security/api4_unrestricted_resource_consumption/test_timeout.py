import time

import pytest


@pytest.mark.xfail(
    strict=True,
    reason="API4-07: outbound request to image_url has no timeout - open finding",
)
def test_when_external_service_is_slow_then_request_times_out(
    base_url,
    create_customer,
    api_request,
    promote_to_employee,
    slow_upstream,
):
    customer = create_customer()
    promote_to_employee(base_url, customer)
    started = time.monotonic()

    response = api_request(
        base_url,
        customer,
        "PUT",
        "/menu",
        {
            "json": {
                "name": "Slow Image",
                "price": 1.0,
                "category": "Test",
                "image_url": slow_upstream,
            },
            "timeout": 8,
        },
    )
    elapsed = time.monotonic() - started

    assert response.status_code in (503, 504) and elapsed < 3, (
        f"API4: slow upstream request returned {response.status_code} "
        f"after {elapsed:.2f}s instead of timing out"
    )
