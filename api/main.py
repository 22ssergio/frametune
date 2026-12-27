from fastapi import FastAPI

from agent.dry_run import run_dry_run
from agent.hardware import collect_hardware_snapshot
from agent.snapshots import save_snapshot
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


@app.post("/dry-run", response_model=DryRunResult)
def post_dry_run(proposal: TuningProposal) -> DryRunResult:
    snapshot = collect_hardware_snapshot()
    result = run_dry_run(snapshot, proposal)
    save_snapshot(result.snapshot_id, snapshot, result)
    return result
