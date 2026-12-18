# Recipe to build the auth-service container image.
# Each line is a step; Docker caches steps, so the ones that change least come first.

# Base image: official Python, "slim" variant (fewer system packages = fewer vulnerabilities).
# Pinned by digest: exact same content at every build, even if the 3.14-slim tag moves.
# Dependabot proposes the new digest when the image is updated (security fixes included).
FROM python:3.14-slim@sha256:38252129834048ebaf378a26f982717f92dc6328708291e8638eb3d9c5940e58

# Don't write .pyc files, and print logs immediately (no buffering).
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# All following commands run inside /app in the container.
WORKDIR /app

# Temporary security fix (SEC-7): update two Debian packages that come from the base image.
# Fixes CVE-2026-150246 (HIGH) in passwd and login.defs.
# Last base image checked, still vulnerable: sha256:382521298340...
# If the digest in FROM is different, check again: remove this step if the new base image has
# version 1:4.17.5-0+deb13u1 or newer of both packages, otherwise update the digest above.
# Versions are not pinned on purpose: Debian removes old versions, so a pin would break the build later.
# The last command deletes the downloaded package lists, useless once the update is done.
RUN apt-get update && apt-get install -y --only-upgrade passwd login.defs && rm -rf /var/lib/apt/lists/*

# Create an unprivileged user with no password and no login shell.
# Placed early because it never changes, so this step always stays cached.
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin appuser

# Install runtime dependencies only (never requirements-dev.txt: no test tools in production).
# Copied before the code so this slow step stays cached when only the code changes.
COPY requirements.txt .
# Then remove pip itself: it is only needed to install, not to run the app (SEC-7).
# Fewer tools in the image = fewer vulnerabilities to patch and fewer tools for an attacker.
# (Trivy flagged pip's bundled copy of setuptools 70.3.0, CVE-2025-47273.)
# "&&" runs the uninstall only if the install succeeded; -y answers "yes" (nobody can type in a build).
RUN pip install --require-hashes --no-cache-dir -r requirements.txt && pip uninstall pip -y

# Copy the application code (tests are not needed in the image).
# Files stay owned by root: appuser can read the code but not modify it.
COPY app/ ./app/

# Folder for the SQLite database file: the only place appuser may write (the code stays read-only).
# Temporary: from phase 4 the data lives in PostgreSQL, in its own container.
RUN mkdir /app/data && chown appuser:appuser /app/data
ENV DATABASE_URL=sqlite:////app/data/auth.db

# From here on, everything runs as appuser instead of root (SEC: containers run as non-root).
# Must come after pip install, which needs root to write into Python's system folders.
# If an attacker breaks into the app, they only get a user with no rights.
USER appuser

# Document the port the service listens on (above 1024, so no root needed to listen on it).
EXPOSE 8000

# Start the web server. 0.0.0.0 = accept connections from outside the container.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
