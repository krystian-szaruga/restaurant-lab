import uuid

import pytest


@pytest.mark.parametrize(
    "method, path, options_name, setup_name",
    [
        ("GET", "/healthcheck", "empty", "none"),
        ("GET", "/menu", "empty", "none"),
        ("GET", "/debug", "empty", "none"),
        ("GET", "/delivery/orders", "empty", "none"),
        ("POST", "/token", "token", "none"),
        ("POST", "/register", "register", "none"),
        ("POST", "/reset-password", "reset_password", "none"),
        ("POST", "/reset-password/new-password", "new_password", "prepare_reset"),
        ("GET", "/profile", "empty", "none"),
        ("PUT", "/profile", "put_profile", "none"),
        ("PATCH", "/profile", "patch_profile", "none"),
        ("GET", "/orders", "empty", "none"),
        ("POST", "/orders", "create_order", "none"),
        ("GET", "/orders/999999", "empty", "none"),
        ("GET", "/orders/status/999999", "empty", "none"),
        ("GET", "/referral-code", "empty", "none"),
        ("POST", "/apply-referral", "apply_referral", "none"),
        ("GET", "/discount-coupons", "empty", "none"),
        ("PUT", "/users/update_role", "update_role", "none"),
        ("GET", "/admin/stats/disk", "empty", "none"),
        ("GET", "/admin/reset-chef-password", "empty", "none"),
        ("PUT", "/menu", "menu", "promote_to_employee"),
        ("PUT", "/menu/999999", "menu", "promote_to_employee"),
        ("DELETE", "/menu/999999", "empty", "none"),
    ],
)
@pytest.mark.xfail(
    strict=True,
    reason="API4-01: endpoints have no rate limiting - open finding",
)
def test_when_client_sends_many_requests_then_rate_limit_blocks_attempts(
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

    status_codes = [
        api_request(
            base_url,
            customer,
            method,
            path,
            _OPTIONS[options_name](customer),
        ).status_code
        for _ in range(10)
    ]

    assert 429 in status_codes, (
        f"API4: {method} {path} allowed {len(status_codes)} requests "
        f"without rate limiting"
    )


def _empty_options(customer):
    return {}


def _token_options(customer):
    return {
        "data": {
            "username": "nonexistent",
            "password": "wrong",
        }
    }


def _register_options(customer):
    suffix = uuid.uuid4().hex[:8]
    return {
        "headers": {},
        "json": {
            "username": f"ratelimit_{suffix}",
            "password": "Str0ng!Passw0rd",
            "phone_number": f"(505) {suffix}",
            "first_name": "Rate",
            "last_name": "Limit",
        },
    }


def _reset_password_options(customer):
    return {"json": {"username": customer.username}}


def _new_password_options(customer):
    return {
        "json": {
            "username": customer.username,
            "reset_password_code": "0000",
            "new_password": "Str0ng!Passw0rd",
        }
    }


def _put_profile_options(customer):
    return {
        "json": {
            "username": customer.username,
            "first_name": "Test",
        }
    }


def _patch_profile_options(customer):
    return {"json": {"first_name": "Test"}}


def _create_order_options(customer):
    return {
        "json": {
            "delivery_address": "Test",
            "phone_number": "(505) 000-0000",
            "items": [{"menu_item_id": 999999, "quantity": 1}],
        }
    }


def _apply_referral_options(customer):
    return {"json": {"referral_code": "INVALID00"}}


def _update_role_options(customer):
    return {
        "json": {
            "username": customer.username,
            "role": "Customer",
        }
    }


def _menu_options(customer):
    return {
        "json": {
            "name": "Rate Limit Menu",
            "price": 1.0,
            "category": "Test",
        }
    }


_OPTIONS = {
    "empty": _empty_options,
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
