import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Generator

import docker
import pytest
import requests
from docker.errors import APIError
from docker.models.containers import Container


@pytest.fixture(scope="session")
def base_url(app_stack: "AppStack") -> str:
    return app_stack.base_url


@pytest.fixture(scope="function", autouse=True)
def reset_database(app_stack: "AppStack") -> None:
    _reset_db(app_stack.web_container)


@pytest.fixture(scope="function")
def read_reset_code(app_stack: "AppStack") -> Callable[[str], str]:
    def _read(username: str) -> str:
        result = app_stack.web_container.exec_run(
            ["python", "-c", _build_read_code(username)]
        )
        if result.exit_code != 0:
            raise RuntimeError(result.output.decode())
        return result.output.decode().strip()

    return _read


@pytest.fixture(scope="function")
def create_customer(base_url: str) -> Callable[[], "TestUser"]:
    def _create_customer() -> "TestUser":
        suffix = uuid.uuid4().hex[:8]
        username = f"customer_{suffix}"
        password = "Str0ng!Passw0rd"
        register_response = requests.post(
            f"{base_url}/register",
            json={
                "username": username,
                "password": password,
                "phone_number": f"(505) {suffix}",
                "first_name": "Test",
                "last_name": "Customer",
            },
        )
        assert register_response.status_code == 201
        token_response = requests.post(
            f"{base_url}/token",
            data={
                "username": username,
                "password": password,
            },
        )
        assert token_response.status_code == 200
        token = token_response.json()["access_token"]
        return TestUser(
            username=username,
            password=password,
            headers={"Authorization": f"Bearer {token}"},
        )

    return _create_customer


@pytest.fixture(scope="session")
def app_stack() -> Generator["AppStack", None, None]:
    client: docker.DockerClient = docker.from_env()
    suffix = uuid.uuid4().hex[:8]
    network_name = f"restaurant-test-network-{suffix}"
    volume_name = f"restaurant-test-volume-{suffix}"
    db_name = f"restaurant-test-db-{suffix}"
    web_name = f"restaurant-test-web-{suffix}"
    image_tag = f"restaurant-test-web-{suffix}"
    network = client.networks.create(network_name)
    volume = client.volumes.create(volume_name)
    db_container = None
    web_container = None
    try:
        db_container = _start_db(client, db_name, network_name, volume_name)
        _wait_for_db(db_container, timeout=30)
        image = _build_image(client, image_tag)
        web_container = _start_web(
            client,
            image,
            web_name,
            db_name,
            network_name,
        )
        _wait_for_health(f"{_BASE_URL}/healthcheck", timeout=60)
        yield AppStack(
            base_url=_BASE_URL,
            web_container=web_container,
        )
    finally:
        _cleanup(
            client,
            web_container,
            db_container,
            volume,
            network,
            image_tag,
        )


def _reset_db(container):
    for command in (
        ["python", "-c", _DROP_SCHEMA_CODE],
        ["alembic", "upgrade", "head"],
        ["python", "-c", _SEED_CODE],
    ):
        result = container.exec_run(command)
        if result.exit_code != 0:
            output = result.output.decode()
            raise RuntimeError(f"database reset failed: {output}")


def _start_db(client, db_name, network_name, volume_name):
    return client.containers.run(
        _DB_IMAGE,
        name=db_name,
        environment={
            "POSTGRES_USER": _DB_USER,
            "POSTGRES_PASSWORD": _DB_PASSWORD,
            "POSTGRES_DB": _DB_DATABASE,
            "PGDATA": "/var/lib/postgresql/data/pgdata",
        },
        network=network_name,
        volumes={
            volume_name: {
                "bind": "/var/lib/postgresql/data/",
                "mode": "rw",
            },
        },
        detach=True,
    )


def _wait_for_db(container, timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = container.exec_run(
            ["pg_isready", "-d", _DB_DATABASE, "-U", _DB_USER],
        )
        if result.exit_code == 0:
            return
        time.sleep(1)
    raise RuntimeError("database did not become ready")


def _build_image(client, image_tag):
    image, _ = client.images.build(
        path=_REPO_ROOT,
        tag=image_tag,
        rm=True,
    )
    return image


def _start_web(client, image, web_name, db_name, network_name):
    return client.containers.run(
        image.id,
        name=web_name,
        command=(
            'bash -c "alembic upgrade head && '
            'uvicorn main:app --host 0.0.0.0 --port 8091 --workers 1"'
        ),
        environment={
            "POSTGRES_USER": _DB_USER,
            "POSTGRES_PASSWORD": _DB_PASSWORD,
            "POSTGRES_SERVER": db_name,
            "POSTGRES_PORT": "5432",
            "POSTGRES_DB": _DB_DATABASE,
        },
        network=network_name,
        ports={"8091/tcp": _HOST_PORT},
        working_dir="/app/app",
        detach=True,
    )


def _wait_for_health(url, timeout):
    deadline = time.monotonic() + timeout
    last_error = None
    while time.monotonic() < deadline:
        try:
            response = requests.get(url, timeout=2)
            if response.status_code == 200:
                return
        except requests.RequestException as exc:
            last_error = exc
        time.sleep(1)
    raise RuntimeError(f"app did not become healthy at {url}") from last_error


def _cleanup(
    client,
    web_container,
    db_container,
    volume,
    network,
    image_tag,
):
    for container in (web_container, db_container):
        if container is not None:
            container.remove(force=True)
    volume.remove(force=True)
    network.remove()
    try:
        client.images.remove(image_tag, force=True)
    except APIError:
        pass
    client.close()


@dataclass
class TestUser:
    username: str
    password: str
    headers: dict[str, str]


@dataclass
class AppStack:
    base_url: str
    web_container: Container


_BASE_URL = "http://127.0.0.1:8092"
_HOST_PORT = 8092
_REPO_ROOT = str(Path(__file__).resolve().parents[3])
_DB_IMAGE = "postgres:15.4-alpine"
_DB_USER = "admin"
_DB_PASSWORD = "password"
_DB_DATABASE = "restaurant"
_DROP_SCHEMA_CODE = (
    "import os, psycopg2; "
    "connection = psycopg2.connect("
    "host=os.environ['POSTGRES_SERVER'], "
    "port=os.environ['POSTGRES_PORT'], "
    "user=os.environ['POSTGRES_USER'], "
    "password=os.environ['POSTGRES_PASSWORD'], "
    "dbname=os.environ['POSTGRES_DB']); "
    "connection.autocommit = True; "
    "cursor = connection.cursor(); "
    "cursor.execute('DROP SCHEMA IF EXISTS public CASCADE'); "
    "cursor.execute('CREATE SCHEMA public'); "
    "cursor.close(); "
    "connection.close()"
)
_SEED_CODE = "from init import load_initial_data; load_initial_data()"


def _build_read_code(username):
    return (
        "import os, psycopg2; "
        "connection = psycopg2.connect("
        "host=os.environ['POSTGRES_SERVER'], "
        "port=os.environ['POSTGRES_PORT'], "
        "user=os.environ['POSTGRES_USER'], "
        "password=os.environ['POSTGRES_PASSWORD'], "
        "dbname=os.environ['POSTGRES_DB']); "
        "cursor = connection.cursor(); "
        f'cursor.execute("SELECT reset_password_code FROM users WHERE username = {username!r}"); '
        "print(cursor.fetchone()[0]); "
        "cursor.close(); "
        "connection.close()"
    )
