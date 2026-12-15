"""hello-service: minimal service used in phase 1 to set up CI and security tooling."""

from fastapi import FastAPI

app = FastAPI(title="hello-service")


@app.get("/health")
def health() -> dict[str, str]:
    """Tell callers that the service is alive (every service exposes GET /health)."""
    return {"status": "ok"}
