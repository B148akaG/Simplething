"""Database connection: one engine for the service, one session per request."""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import DATABASE_URL

# SQLite refuses by default to be used from another thread than the one that opened the
# connection. FastAPI may run the dependency and the route in different threads: allow it.
# (Only for SQLite: PostgreSQL drivers don't know this option.)
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

# The engine manages the connections to the database. Created once, when the module is imported.
# It does not connect yet: the first real connection happens at the first query.
engine = create_engine(DATABASE_URL, connect_args=_connect_args)

# Factory that creates sessions. A session = a conversation with the database (a unit of work).
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Parent class of every table of this service."""


def get_db() -> Iterator[Session]:
    """Give each request its own session, closed automatically at the end (FastAPI dependency)."""
    with SessionLocal() as session:
        yield session
