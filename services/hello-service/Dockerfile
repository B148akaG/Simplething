# Recipe to build the hello-service container image.
# Each line is a step; Docker caches steps, so the ones that change least come first.

# Base image: official Python, "slim" variant (fewer system packages = fewer vulnerabilities).
FROM python:3.14-slim

# Don't write .pyc files, and print logs immediately (no buffering).
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# All following commands run inside /app in the container.
WORKDIR /app

# Create an unprivileged user with no password and no login shell.
# Placed early because it never changes, so this step always stays cached.
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin appuser

# Install runtime dependencies only (never requirements-dev.txt: no test tools in production).
# Copied before the code so this slow step stays cached when only the code changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code (tests are not needed in the image).
# Files stay owned by root: appuser can read the code but not modify it.
COPY app/ ./app/

# From here on, everything runs as appuser instead of root (SEC: containers run as non-root).
# Must come after pip install, which needs root to write into Python's system folders.
# If an attacker breaks into the app, they only get a user with no rights.
USER appuser

# Document the port the service listens on (above 1024, so no root needed to listen on it).
EXPOSE 8000

# Start the web server. 0.0.0.0 = accept connections from outside the container.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
