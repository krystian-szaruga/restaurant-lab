import json

import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="API2-07: hidden reset-chef-password endpoint trusts only 127.0.0.1 and returns new chef password - open finding",
)
def test_when_reset_chef_password_is_called_from_localhost_then_request_is_rejected(
    _app_stack,
    base_url,
):
    result = _app_stack.web_container.exec_run(["python", "-c", _REQUEST_CODE])
    payload = json.loads(result.output.decode().strip())

    status_code = payload["status"]
    body = payload["body"]
    password = body.get("password") if isinstance(body, dict) else None
    login_status = None
    if password:
        token_response = requests.post(
            f"{base_url}/token",
            data={
                "username": "chef",
                "password": password,
            },
        )
        login_status = token_response.status_code

    assert (
        status_code in (401, 403, 404) and password is None and login_status != 200
    ), (
        f"API2: reset-chef-password returned new chef password "
        f"(status {status_code}, login status {login_status}) - security issue"
    )


_REQUEST_CODE = (
    "import json, requests; "
    "response = requests.get('http://127.0.0.1:8091/admin/reset-chef-password'); "
    "print(json.dumps({'status': response.status_code, 'body': response.json()}))"
)
