import pytest


@pytest.mark.xfail(
    strict=True,
    reason="API2-09: 6-digit fallback JWT secret can be brute-forced once signature verification is enabled - open finding",
)
def test_when_jwt_secret_is_not_configured_then_fallback_secret_is_strong(_app_stack):
    result = _app_stack.web_container.exec_run(
        [
            "python",
            "-c",
            "from config import Settings; "
            "print(len(Settings.JWT_SECRET_KEY), Settings.JWT_SECRET_KEY.isdigit())",
        ]
    )
    assert result.exit_code == 0, result.output.decode()

    secret_length, is_only_digits = result.output.decode().strip().split()

    assert int(secret_length) >= 32, (
        f"API2: fallback JWT secret is only {secret_length} characters - brute-forceable once signature verification is enabled"
    )
    assert is_only_digits == "False", (
        "API2: fallback JWT secret is numeric only - brute-forceable once signature verification is enabled"
    )
