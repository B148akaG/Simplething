"""auth-service: registers users and logs them in (US-1, US-2)."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import Base, engine, get_db
from app.models import User
from app.schemas import RegisterRequest, UserPublic
from app.security import hash_password


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    """Run once when the server starts: create the tables if they don't exist yet."""
    # Fine to start with. It never changes an existing table: when the tables evolve,
    # a migration tool (Alembic) will replace this line.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="auth-service", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    """Tell callers that the service is alive (every service exposes GET /health)."""
    return {"status": "ok"}


@app.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, db: Annotated[Session, Depends(get_db)]) -> UserPublic:
    """Create an account (US-1). The password is stored only as an Argon2id hash (SEC-1)."""
    # Lowercase: "Alice@Example.com" and "alice@example.com" are the same account.
    user = User(email=body.email.lower(), password_hash=hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # The UNIQUE constraint on email refused it: the account already exists.
        # Relying on the database (instead of checking first) also covers two simultaneous requests.
        db.rollback()
        # "from None": don't chain the database error. The client only gets this short message,
        # never internal details (SEC-4).
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already registered"
        ) from None
    db.refresh(user)
    return UserPublic.model_validate(user)
