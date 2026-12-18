# RESTaurant - Security Analysis

Security engineering analysis of [Damn Vulnerable RESTaurant](https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game), an intentionally vulnerable FastAPI service used here as a training target.

The goal is not to patch everything at once. Each vulnerability is first proven with an automated test, then fixed, and the same test becomes the proof of remediation and a regression guard.

## Approach

1. **Find** - identify a vulnerability in a real endpoint (BOLA, IDOR, broken authentication, injection, ...).
2. **Prove** - write an end-to-end test that performs the attack and asserts the secure behaviour. It fails while the vulnerability is open.
3. **Mark** - annotate the test with `@pytest.mark.xfail(strict=True, reason="<ID>: <description>")`, so CI stays green and the finding is documented in code.
4. **Fix** - patch the vulnerability. The test starts passing and `strict` turns it into an XPASS failure, which flags the finding as remediated.
5. **Close** - remove the `xfail` marker and keep the test as a regression guard.

Because of the strict marker, the security suite is a live status report: XPASS means "fixed, marker still to remove", XFAIL means "still open".

## Running the security tests

The suite builds its own Docker environment (Postgres + application), seeds the data and resets the database before every test.

```sh
pytest app/tests/security -rxX
```

`-rxX` prints the reasons of expected failures (open findings) and of unexpected passes (findings that are already fixed).

## Findings (work in progress)

This is the starting point of the analysis, not its end. Only the first findings have been confirmed and the table below will grow as new vulnerabilities are identified and proven with tests.

| ID | Endpoint | Vulnerability | Status |
| --- | --- | --- | --- |
| BOLA-01 | `GET /orders/{id}` | order of another customer is returned | open |
| BOLA-02 | `PUT /profile` | profile of another customer is updated | open |


....

## Stack

- FastAPI, SQLAlchemy, Alembic, PostgreSQL
- pytest, Docker SDK, requests
- Docker Compose for the local application stack

## Attribution

This repository is a fork of [Damn Vulnerable RESTaurant](https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game) by theowni, distributed under the GNU General Public License v3. All application code originates from that project; the security analysis, tests and documentation are my own work.

## Disclaimer

The application is intentionally vulnerable. Run it only in an isolated, local environment and never expose it to the internet.
