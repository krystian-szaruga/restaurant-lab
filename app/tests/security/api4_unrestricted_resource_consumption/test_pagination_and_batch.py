import pytest


@pytest.mark.parametrize("path", ["/orders", "/delivery/orders"])
@pytest.mark.xfail(
    strict=True,
    reason="API4-03: pagination limit is not capped - open finding",
)
def test_when_client_requests_huge_limit_then_response_is_bounded(
    base_url,
    create_customer,
    api_request,
    path,
):
    customer = create_customer()

    for _ in range(_MAX_PAGE_SIZE + 5):
        response = api_request(
            base_url,
            customer,
            "POST",
            "/orders",
            {
                "json": {
                    "delivery_address": "Test",
                    "phone_number": "(505) 000-0000",
                    "items": [],
                }
            },
        )
        assert response.status_code == 201

    response = api_request(
        base_url,
        customer,
        "GET",
        f"{path}?limit=1000000",
        {},
    )
    returned = len(response.json()) if response.status_code == 200 else None

    assert response.status_code in (400, 422) or (
        returned is not None and returned <= _MAX_PAGE_SIZE
    ), (
        f"API4: GET {path} with huge limit returned {returned} records "
        f"(status {response.status_code})"
    )


@pytest.mark.xfail(
    strict=True,
    reason="API4-04: order items batch size is not limited - open finding",
)
def test_when_client_creates_order_with_oversized_batch_then_request_is_rejected(
    base_url,
    create_customer,
    api_request,
):
    customer = create_customer()
    items = [
        {"menu_item_id": 999999, "quantity": 1}
        for _ in range(_MAX_BATCH_SIZE + 1)
    ]

    response = api_request(
        base_url,
        customer,
        "POST",
        "/orders",
        {
            "json": {
                "delivery_address": "Test",
                "phone_number": "(505) 000-0000",
                "items": items,
            }
        },
    )

    assert response.status_code in (413, 422), (
        f"API4: POST /orders accepted batch of {len(items)} items "
        f"(status {response.status_code})"
    )


_MAX_PAGE_SIZE = 100
_MAX_BATCH_SIZE = 1000
