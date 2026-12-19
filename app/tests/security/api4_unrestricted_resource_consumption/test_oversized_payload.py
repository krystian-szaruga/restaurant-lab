import uuid

import pytest


@pytest.mark.parametrize(
    "method, path, options_name, setup_name",
    [
        ("POST", "/token", "token", "none"),
        ("POST", "/register", "register", "none"),
        ("POST", "/reset-password", "reset_password", "none"),
        ("POST", "/reset-password/new-password", "new_password", "none"),
        ("PUT", "/profile", "put_profile", "none"),
        ("PATCH", "/profile", "patch_profile", "none"),
        ("POST", "/orders", "create_order", "none"),
        ("POST", "/apply-referral", "apply_referral", "none"),
        ("PUT", "/users/update_role", "update_role", "none"),
        ("PUT", "/menu", "menu", "promote_to_employee"),
        ("PUT", "/menu/999999", "menu", "promote_to_employee"),
    ],
)
@pytest.mark.xfail(
    strict=True,
    reason="API4-02: endpoints accept oversized payloads - open finding",
)
def test_when_client_sends_oversized_payload_then_request_is_rejected(
    base_url,
    create_customer,
    api_request,
    api4_setups,
    method,
    path,
    options_name,
    setup_name,
):
    customer = create_customer()
    api4_setups[setup_name](base_url, customer)

    response = api_request(
        base_url,
        customer,
        method,
        path,
        _OVERSIZED_OPTIONS[options_name](customer),
    )

    assert response.status_code in (413, 422), (
        f"API4: {method} {path} accepted oversized payload "
        f"(status {response.status_code})"
    )


def _token_options(customer):
    return {
        "data": {
            "username": "nonexistent",
            "password": _LARGE_STRING,
        }
    }


def _register_options(customer):
    suffix = uuid.uuid4().hex[:8]
    return {
        "headers": {},
        "json": {
            "username": f"oversized_{suffix}",
            "password": "Str0ng!Passw0rd",
            "phone_number": f"(505) {suffix}",
            "first_name": _LARGE_STRING,
            "last_name": "Payload",
        },
    }


def _reset_password_options(customer):
    return {"json": {"username": _LARGE_STRING}}


def _new_password_options(customer):
    return {
        "json": {
            "username": customer.username,
            "reset_password_code": "0000",
            "new_password": _LARGE_STRING,
        }
    }


def _put_profile_options(customer):
    return {
        "json": {
            "username": customer.username,
            "first_name": _LARGE_STRING,
        }
    }


def _patch_profile_options(customer):
    return {"json": {"first_name": _LARGE_STRING}}


def _create_order_options(customer):
    return {
        "json": {
            "delivery_address": _LARGE_STRING,
            "phone_number": "(505) 000-0000",
            "items": [],
        }
    }


def _apply_referral_options(customer):
    return {"json": {"referral_code": _LARGE_STRING}}


def _update_role_options(customer):
    return {
        "json": {
            "username": customer.username,
            "role": _LARGE_STRING,
        }
    }


def _menu_options(customer):
    return {
        "json": {
            "name": "Oversized",
            "price": 1.0,
            "category": "Test",
            "description": _LARGE_STRING,
        }
    }


_OVERSIZED_OPTIONS = {
    "token": _token_options,
    "register": _register_options,
    "reset_password": _reset_password_options,
    "new_password": _new_password_options,
    "put_profile": _put_profile_options,
    "patch_profile": _patch_profile_options,
    "create_order": _create_order_options,
    "apply_referral": _apply_referral_options,
    "update_role": _update_role_options,
    "menu": _menu_options,
}

_LARGE_STRING = "A" * 2_000_000
