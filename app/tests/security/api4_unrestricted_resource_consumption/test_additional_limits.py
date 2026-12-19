from concurrent.futures import ThreadPoolExecutor

import pytest
import requests


@pytest.mark.parametrize(
    "kwargs",
    [
        pytest.param(
            {"params": {"q": "A" * 2_000_000}},
            id="oversized_query",
        ),
        pytest.param(
            {"headers": {"X-Oversized": "A" * 2_000_000}},
            id="oversized_header",
            marks=pytest.mark.xfail(
                strict=True,
                reason="API4-08: oversized headers accepted - open finding",
            ),
        ),
    ],
)
def test_when_client_sends_oversized_url_or_headers_then_request_is_rejected(
    base_url,
    kwargs,
):
    response = requests.get(
        f"{base_url}/menu",
        **kwargs,
    )

    assert response.status_code in (400, 413, 414, 431), (
        f"API4: oversized request accepted "
        f"(status {response.status_code})"
    )


@pytest.mark.xfail(
    strict=True,
    reason="API4-05: no concurrency limit - open finding",
)
def test_when_client_sends_concurrent_requests_then_excess_requests_are_rejected(
    base_url,
):
    with ThreadPoolExecutor(max_workers=20) as executor:
        status_codes = list(executor.map(_send_menu_request, [base_url] * 50))

    assert 429 in status_codes or 503 in status_codes, (
        f"API4: 50 concurrent requests accepted without limiting "
        f"(statuses {sorted(set(status_codes))})"
    )


@pytest.mark.xfail(
    strict=True,
    reason="API4-06: no limit on password reset SMS requests - open finding",
)
def test_when_reset_password_is_requested_many_times_then_sms_sending_is_limited(
    base_url,
    create_customer,
):
    customer = create_customer()
    status_codes = [
        requests.post(
            f"{base_url}/reset-password",
            json={"username": customer.username},
        ).status_code
        for _ in range(20)
    ]

    assert 429 in status_codes, (
        f"API4: reset password SMS requested {len(status_codes)} times "
        f"without rate limiting"
    )


def _send_menu_request(base_url):
    return requests.get(f"{base_url}/menu").status_code
