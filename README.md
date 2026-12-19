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

| ID | Endpoint | Vulnerability | Status |
| --- | --- | --- | --- |
| BOLA-01 | `GET /orders/{id}` | order of another customer is returned | open |
| BOLA-02 | `PUT /profile` | profile of another customer is updated | open |
| API2-01 | `GET /profile`, `GET /admin/stats/disk` | JWT signature is not verified, forged token accepted | open |
| API2-02 | `POST /token` | login endpoint has no rate limiting | open |
| API2-03 | `POST /register` | registration accepts weak password | open |
| API2-04 | `POST /reset-password` | password reset PIN is printed to container logs | open |
| API2-05 | `POST /reset-password/new-password` | reset accepts weak new password | open |
| API2-06 | `POST /reset-password/new-password` | reset code endpoint has no rate limiting | open |
| API2-07 | `GET /admin/reset-chef-password` | hidden endpoint trusts only 127.0.0.1 and returns new chef password | open |
| API2-08 | `POST /reset-password/new-password` | JWT tokens stay valid after password reset | open |
| API2-09 | JWT configuration | 6-digit fallback JWT secret is brute-forceable once signature verification is enabled | open |
| API3-01 | `GET /delivery/orders` | exposes customer contact and address fields | open |
| API3-02 | `PATCH /profile` | customer can set role via mass assignment | open |
| API4-01 | all endpoints | endpoints have no rate limiting | open |
| API4-02 | endpoints accepting payloads | endpoints accept oversized payloads | open |
| API4-03 | `GET /orders`, `GET /delivery/orders` | pagination limit is not capped | open |
| API4-04 | `POST /orders` | order items batch size is not limited | open |
| API4-05 | `GET /menu` | no concurrency limit | open |
| API4-06 | `POST /reset-password` | no limit on password reset SMS requests | open |
| API4-07 | `PUT /menu` | outbound request to `image_url` has no timeout | open |
| API4-08 | `GET /menu` | oversized headers are accepted | open |


....

## Stack

- FastAPI, SQLAlchemy, Alembic, PostgreSQL
- pytest, Docker SDK, requests
- Docker Compose for the local application stack

## Attribution

This repository is a fork of [Damn Vulnerable RESTaurant](https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game) by theowni, distributed under the GNU General Public License v3. All application code originates from that project; the security analysis, tests and documentation are my own work.

## Disclaimer

The application is intentionally vulnerable. Run it only in an isolated, local environment and never expose it to the internet.
