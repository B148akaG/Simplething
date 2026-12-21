"""Shape of the data the API accepts and returns (validated by Pydantic, SEC-4)."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# Password length limits (NIST SP 800-63B rev. 4). The tests keep their own copy on purpose.
# min: a short password is easy to guess. max: hashing a huge text on purpose would keep the
# server busy (denial of service).
PASSWORD_MIN_LENGTH = 15
PASSWORD_MAX_LENGTH = 128


class RegisterRequest(BaseModel):
    """Body of POST /auth/register."""

    # extra="forbid": any unexpected field is refused (422). Without it, a client could send
    # {"is_admin": true} and, if the code ever copied the whole body into the database,
    # give itself rights ("mass assignment", OWASP API Security Top 10).
    model_config = ConfigDict(extra="forbid")

    # EmailStr: format checked by email-validator (no DNS lookup, so no network call).
    email: EmailStr
    password: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH)


class UserPublic(BaseModel):
    """What the API returns about a user: never the password nor its hash."""

    # from_attributes: can be built from a SQLAlchemy object (User), not only from a dict.
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
