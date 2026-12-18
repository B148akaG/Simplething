"""Tests for POST /auth/register (US-1, SEC-1, SEC-4)."""

import secrets

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User

URL = "/auth/register"
# A valid account used by most tests. The password is random at each run instead of written here:
# no password in the code at all, not even a fake one (Bandit B105 would flag it, rightly so).
VALID_ACCOUNT = {"email": "alice@example.com", "password": secrets.token_urlsafe(16)}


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


# TODO (toi) : ecris ces deux tests, sur le modele de ceux du dessus.
#
# 1. test_duplicate_email_is_rejected
#    - Cree le compte VALID_ACCOUNT une premiere fois, puis une deuxieme fois.
#    - La deuxieme reponse doit avoir le code 409 (Conflict).
#    - Verifie aussi que response.json() vaut {"detail": "Email already registered"} :
#      un message court, sans detail interne de la base de donnees (SEC-4).
#
# 2. test_short_password_is_rejected
#    - Envoie un mot de passe de 11 caracteres : {**VALID_ACCOUNT, "password": ...}
#    - Code attendu : 422 (donnees invalides).
#    - Bonus : un 3e test avec un mot de passe de 129 caracteres ("x" * 129), refuse lui aussi.
#
# Chaque test prend client: TestClient en parametre et renvoie -> None.
