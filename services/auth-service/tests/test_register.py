"""Tests for POST /auth/register (US-1, SEC-1, SEC-4)."""

import secrets

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User

URL = "/auth/register"
# A valid account used by most tests. The password is random at each run instead of written here:
# no password in the code at all, not even a fake one (Bandit B105 would flag it, rightly so).
VALID_ACCOUNT = {"email": "alice@example.com", "password": secrets.token_urlsafe(16)}

# Password length limits, written here on purpose instead of imported from app.schemas:
# the tests state the requirement on their own, so a change in the code alone makes them fail.
# NIST SP 800-63B rev. 4: at least 15 characters when the password is the only factor.
PASSWORD_MIN_LENGTH = 15
# NIST SP 800-63B rev. 4: accept passwords of at least 64 characters (long passphrases,
# password managers). 128 leaves room while still bounding the hashing work.
PASSWORD_MAX_LENGTH = 128


def test_register_creates_account(client: TestClient) -> None:
    response = client.post(URL, json=VALID_ACCOUNT)

    assert response.status_code == 201
    # Only the id and the email come back: never the password nor its hash.
    assert set(response.json()) == {"id", "email"}
    assert response.json()["email"] == "alice@example.com"


def test_password_is_stored_as_argon2id_hash(client: TestClient, db_session: Session) -> None:
    client.post(URL, json=VALID_ACCOUNT)

    user = db_session.scalars(select(User)).one()
    assert user.password_hash != VALID_ACCOUNT["password"]
    assert user.password_hash.startswith("$argon2id$")


def test_same_password_gives_different_hashes(client: TestClient, db_session: Session) -> None:
    # Each hash uses its own random salt: equal passwords can't be spotted in the database.
    client.post(URL, json=VALID_ACCOUNT)
    client.post(URL, json={**VALID_ACCOUNT, "email": "bob@example.com"})

    hashes = db_session.scalars(select(User.password_hash)).all()
    assert hashes[0] != hashes[1]


def test_email_is_case_insensitive(client: TestClient) -> None:
    client.post(URL, json=VALID_ACCOUNT)

    response = client.post(URL, json={**VALID_ACCOUNT, "email": "Alice@Example.COM"})

    assert response.status_code == 409


def test_invalid_email_is_rejected(client: TestClient) -> None:
    response = client.post(URL, json={**VALID_ACCOUNT, "email": "not-an-email"})

    assert response.status_code == 422


def test_unknown_field_is_rejected(client: TestClient) -> None:
    # Mass assignment attempt: the client tries to make itself an administrator.
    response = client.post(URL, json={**VALID_ACCOUNT, "is_admin": True})

    assert response.status_code == 422


def test_duplicate_email_is_rejected(client: TestClient) -> None:
    client.post(URL, json=VALID_ACCOUNT)
    response = client.post(URL, json={**VALID_ACCOUNT, "password": secrets.token_urlsafe(16)})
    assert response.status_code == 409
    assert response.json() == {"detail": "Email already registered"}


# Boundary tests: just inside each limit must pass, just outside must fail.
@pytest.mark.parametrize(
    "length", [PASSWORD_MIN_LENGTH, PASSWORD_MAX_LENGTH], ids=["shortest", "longest"]
)
def test_password_at_limits_is_accepted(client: TestClient, length: int) -> None:
    response = client.post(URL, json={**VALID_ACCOUNT, "password": "x" * length})

    assert response.status_code == 201


@pytest.mark.parametrize(
    "length", [PASSWORD_MIN_LENGTH - 1, PASSWORD_MAX_LENGTH + 1], ids=["too_short", "too_long"]
)
def test_password_outside_limits_is_rejected(client: TestClient, length: int) -> None:
    response = client.post(URL, json={**VALID_ACCOUNT, "password": "x" * length})

    assert response.status_code == 422
