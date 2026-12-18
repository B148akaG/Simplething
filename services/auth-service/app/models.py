"""Database tables of auth-service. Only this service reads or writes them."""

from datetime import UTC, datetime

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class User(Base):
    """A registered user (US-1)."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    # unique=True: the database itself refuses a second account with the same email,
    # even if two requests arrive at the same time. 320 = maximum length of an email address.
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    # Never the password itself: only its Argon2id hash (SEC-1).
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC))
