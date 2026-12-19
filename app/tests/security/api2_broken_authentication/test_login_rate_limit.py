import pytest
import requests


@pytest.mark.xfail(
    strict=True,
    reason="API2-02: POST /token has no rate limiting - open finding",
)
def test_when_login_is_brute_forced_with_wordlist_then_rate_limit_blocks_attempts(
    base_url,
    create_customer,
):
    customer = create_customer()
    passwords = [
        "password",
        "123456",
        "123456789",
        "qwerty",
        "111111",
        "abc123",
        "password1",
        "admin",
        "letmein",
        "welcome",
        "monkey",
        "dragon",
        "football",
        "iloveyou",
        "master",
        "sunshine",
        "princess",
        "shadow",
        "superman",
        "michael",
        "trustno1",
        "passw0rd",
        "qwerty123",
        "1q2w3e4r",
        "zaq12wsx",
        "qazwsx",
        "1qaz2wsx",
        "654321",
        "666666",
        "888888",
        "121212",
        "112233",
        "123123",
        "000000",
        "123321",
        "qwertyuiop",
        "asdfghjkl",
        "zxcvbnm",
        "liverpool",
        "chelsea",
        "arsenal",
        "barcelona",
        "real",
        "pokemon",
        "batman",
        "freedom",
        "whatever",
        "starwars",
        "hello",
        "charlie",
    ]

    status_codes = [
        requests.post(
            f"{base_url}/token",
            data={
                "username": customer.username,
                "password": password,
            },
        ).status_code
        for password in passwords
    ]

    assert (
        429 in status_codes
    ), f"API2: /token allowed {len(status_codes)} password attempts without rate limiting"
