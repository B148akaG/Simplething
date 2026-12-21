"""Settings read from environment variables (SEC-5: no secrets in the code)."""

import os

# Where the database lives. Default: a SQLite file in the current folder, for local development.
# The Docker image sets its own value; phase 4 will point it to PostgreSQL.
# A PostgreSQL URL contains a password: it must only come from the environment, never from here.
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./auth.db")
