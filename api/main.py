from dataclasses import asdict
from typing import Any

from fastapi import FastAPI

from agent.dry_run import run_dry_run
from agent.hardware import collect_hardware_snapshot
from agent.snapshots import save_snapshot
from rag_engine import retrieve_rules
from schemas.hardware import HardwareSnapshot
from schemas.tuning import DryRunResult, TuningProposal

app = FastAPI(title="frametune", version="0.1.0")


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "frametune", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/hardware", response_model=HardwareSnapshot)
def get_hardware() -> HardwareSnapshot:
    return collect_hardware_snapshot()


@app.get("/advice")
def get_advice(query: str = "", limit: int = 3) -> dict[str, Any]:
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
