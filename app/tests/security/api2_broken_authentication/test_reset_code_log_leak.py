import re

import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="API2-04: password reset PIN is printed to container logs - open finding",
)
def test_when_password_reset_is_requested_then_reset_code_is_not_exposed_in_logs(
    base_url,
    app_stack,
    create_customer,
):
    customer = create_customer()
    before = app_stack.web_container.logs()

    response = requests.post(
        f"{base_url}/reset-password",
        json={"username": customer.username},
    )

    assert response.status_code == 200

    new_logs = app_stack.web_container.logs()[len(before) :].decode()
    assert not re.search(
        r"Sending code \d{4}", new_logs
    ), "API2: password reset code exposed in container logs - security issue"
