"""Shared test fixtures: every test gets a fresh, empty, in-memory database."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app


@pytest.fixture
def db_session() -> Iterator[Session]:
    """An empty SQLite database living in memory: fast, and gone after the test."""
    # "sqlite://" with no file name = in memory. StaticPool = always the same connection,
    # otherwise each new connection would see a different, empty in-memory database.
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    make_session = sessionmaker(bind=engine)
    with make_session() as session:
        yield session
    engine.dispose()


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    """A test client whose routes use the test database instead of the real one."""
    # dependency_overrides: when a route asks for get_db, FastAPI gives it our test session.
    app.dependency_overrides[get_db] = lambda: db_session
    yield TestClient(app)
    app.dependency_overrides.clear()
