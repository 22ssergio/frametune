from dataclasses import asdict
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, RedirectResponse

from agent.dry_run import run_dry_run
from agent.hardware import collect_hardware_snapshot
from agent.snapshots import save_snapshot
from rag_engine import retrieve_rules
from schemas.hardware import HardwareSnapshot
from schemas.tuning import DryRunResult, TuningProposal

app = FastAPI(title="frametune", version="0.1.0")
UI_PATH = Path(__file__).resolve().parent / "static" / "index.html"


@app.get("/", include_in_schema=False)
def root() -> FileResponse:
    return FileResponse(UI_PATH)


@app.get("/ui", include_in_schema=False)
def ui() -> FileResponse:
    return FileResponse(UI_PATH)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/hardware", response_model=HardwareSnapshot)
def get_hardware() -> HardwareSnapshot:
    return collect_hardware_snapshot()


@app.get("/advice")
def get_advice(query: str = "", limit: int = Query(3, ge=1, le=20)) -> dict[str, Any]:
    snapshot = collect_hardware_snapshot()
    vram_mb = snapshot.gpus[0].vram_mb if snapshot.gpus else None
    matches = retrieve_rules(
        vram_mb=vram_mb,
        is_wsl2=snapshot.is_wsl2,
        query=query,
        limit=limit,
    )
    return {
        "hardware_summary": {
            "os_name": snapshot.os_name,
            "is_wsl2": snapshot.is_wsl2,
            "vram_mb": vram_mb,
        },
        "rules": [asdict(m) for m in matches],
    }


@app.post("/dry-run", response_model=DryRunResult)
def post_dry_run(proposal: TuningProposal) -> DryRunResult:
    snapshot = collect_hardware_snapshot()
    result = run_dry_run(snapshot, proposal)
    save_snapshot(result.snapshot_id, snapshot, result)
    return result
