"""HTTP API for the sample dashboard."""

from typing import Annotated, Any

from fastapi import FastAPI, HTTPException, Query

from .store import get_dashboard

app = FastAPI(title="ClickHouse Pilot API")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/dashboard")
def dashboard(days: Annotated[int, Query(ge=1, le=30)] = 7) -> dict[str, Any]:
    try:
        return get_dashboard(days)
    except Exception as exc:
        raise HTTPException(
            status_code=503, detail="Data source unavailable. Check server settings."
        ) from exc
