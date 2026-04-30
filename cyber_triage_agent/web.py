from __future__ import annotations

import json
import time
from collections.abc import Callable
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from cyber_triage_agent.cli import SAMPLES_PATH
from cyber_triage_agent.config import load_settings
from cyber_triage_agent.graph import run_triage
from cyber_triage_agent.schemas import Incident


PACKAGE_DIR = Path(__file__).resolve().parent
STATIC_DIR = PACKAGE_DIR / "static"
SETTINGS = load_settings()

app = FastAPI(
    title=SETTINGS.app_name,
    version=SETTINGS.app_version,
    docs_url="/docs" if SETTINGS.environment != "production" else None,
    redoc_url=None,
)

if SETTINGS.allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=SETTINGS.allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.middleware("http")
async def add_security_headers(request: Request, call_next: Callable) -> Response:
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["X-Process-Time-Ms"] = str(round((time.perf_counter() - start) * 1000, 2))
    return response


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/healthz")
def healthz() -> dict:
    return {"status": "ok", "service": SETTINGS.app_name, "version": SETTINGS.app_version}


@app.get("/api/readyz")
def readyz() -> dict:
    samples_ok = SAMPLES_PATH.exists()
    static_ok = (STATIC_DIR / "index.html").exists()
    status = "ready" if samples_ok and static_ok else "not_ready"
    return {
        "status": status,
        "samples": samples_ok,
        "static": static_ok,
        "qwen_enabled": SETTINGS.qwen_enabled,
    }


@app.get("/api/version")
def version() -> dict:
    return {
        "name": SETTINGS.app_name,
        "version": SETTINGS.app_version,
        "environment": SETTINGS.environment,
        "qwen_enabled": SETTINGS.qwen_enabled,
    }


@app.get("/api/samples")
def samples() -> list[dict]:
    return json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))


@app.post("/api/triage")
def triage(incident: Incident) -> dict:
    try:
        return run_triage(incident).model_dump()
    except Exception as exc:
        if SETTINGS.environment == "production":
            raise HTTPException(status_code=500, detail="Triage failed") from exc
        raise HTTPException(status_code=500, detail=str(exc)) from exc


def main() -> None:
    uvicorn.run(
        "cyber_triage_agent.web:app",
        host=SETTINGS.host,
        port=SETTINGS.port,
        log_level=SETTINGS.log_level,
        reload=False,
    )


if __name__ == "__main__":
    main()
