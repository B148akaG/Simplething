"""auth-service: registers users and logs them in (US-1, US-2). Phase 2, step 1: skeleton only."""

from fastapi import FastAPI

app = FastAPI(title="auth-service")


@app.get("/health")
def health() -> dict[str, str]:
    """Tell callers that the service is alive (every service exposes GET /health)."""
    return {"status": "ok"}
