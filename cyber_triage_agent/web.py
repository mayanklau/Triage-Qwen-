from __future__ import annotations

import json
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from cyber_triage_agent.cli import SAMPLES_PATH
from cyber_triage_agent.graph import run_triage
from cyber_triage_agent.schemas import Incident


PACKAGE_DIR = Path(__file__).resolve().parent
STATIC_DIR = PACKAGE_DIR / "static"

app = FastAPI(title="Qwen Cyber Triage Agent", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/samples")
def samples() -> list[dict]:
    return json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))


@app.post("/api/triage")
def triage(incident: Incident) -> dict:
    try:
        return run_triage(incident).model_dump()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


def main() -> None:
    uvicorn.run("cyber_triage_agent.web:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
