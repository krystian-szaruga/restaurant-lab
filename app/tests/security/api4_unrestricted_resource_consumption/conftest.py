import time
import uuid

import docker
import pytest
import requests


from typing import Any, cast

from tests.security.conftest import TestUser


from typing import Any

@pytest.fixture
def api_request():
    def _api_request(
        base_url: str,
        customer: "TestUser",
        method: str,
        path: str,
        options: dict[str, Any],
    ):
        request_options: dict[str, Any] = dict(options)
        request_options.setdefault("headers", customer.headers)
        return requests.request(
            method,
            f"{base_url}{path}",
            params=request_options.get("params"),
            headers=request_options.get("headers"),
            json=request_options.get("json"),
            data=request_options.get("data"),
            timeout=request_options.get("timeout"),
        )

    return _api_request


@pytest.fixture
def api4_setups(prepare_reset, promote_to_employee):
    return {
        "none": _no_setup,
        "prepare_reset": prepare_reset,
        "promote_to_employee": promote_to_employee,
    }


@pytest.fixture
def prepare_reset():
    def _prepare_reset(base_url, customer):
        response = requests.post(
            f"{base_url}/reset-password",
            json={"username": customer.username},
        )
        assert response.status_code == 200

    return _prepare_reset


@pytest.fixture
def promote_to_employee():
    def _promote_to_employee(base_url, customer):
        response = requests.put(
            f"{base_url}/users/update_role",
            headers=customer.headers,
            json={"username": customer.username, "role": "Employee"},
        )
        assert response.status_code == 200

    return _promote_to_employee


@pytest.fixture
def slow_upstream(app_stack):
    client = docker.from_env()
    network_name = next(
        iter(app_stack.web_container.attrs["NetworkSettings"]["Networks"])
    )
    container = client.containers.run(
        app_stack.web_container.image.id,
        command=["python", "-c", _SLOW_SERVER_CODE],
        name=f"slow-upstream-{uuid.uuid4().hex[:8]}",
        network=network_name,
        detach=True,
    )
    try:
        _wait_for_slow_upstream(app_stack, container)
        yield f"http://{container.name}:18080/slow"
    finally:
        container.remove(force=True)
        client.close()


def _no_setup(base_url, customer):
    pass


def _wait_for_slow_upstream(app_stack, container):
    url = f"http://{container.name}:18080/health"
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        result = app_stack.web_container.exec_run(
            [
                "python",
                "-c",
                f"import urllib.request; urllib.request.urlopen({url!r}, timeout=1)",
            ]
        )
        if result.exit_code == 0:
            return
        time.sleep(0.2)
    raise RuntimeError("slow upstream did not start")


_SLOW_SERVER_CODE = (
    "import time\n"
    "from http.server import BaseHTTPRequestHandler, HTTPServer\n"
    "class Handler(BaseHTTPRequestHandler):\n"
    "    def do_GET(self):\n"
    "        if self.path != '/health':\n"
    "            time.sleep(10)\n"
    "        self.send_response(200)\n"
    "        self.end_headers()\n"
    "        self.wfile.write(b'ok')\n"
    "    def log_message(self, *args):\n"
    "        pass\n"
    "HTTPServer(('0.0.0.0', 18080), Handler).serve_forever()\n"
)
