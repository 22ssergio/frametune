from datetime import datetime, timezone
import json
from pathlib import Path

from schemas.hardware import HardwareSnapshot
from schemas.tuning import DryRunResult

DEFAULT_SNAPSHOT_DIR = Path("snapshots")


def save_snapshot(
    snapshot_id: str,
    hardware: HardwareSnapshot,
    dry_run: DryRunResult,
    base_dir: Path = DEFAULT_SNAPSHOT_DIR,
) -> Path:
    base_dir.mkdir(parents=True, exist_ok=True)
    target = base_dir / f"{snapshot_id}.json"
    payload = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "snapshot_id": snapshot_id,
        "hardware": hardware.model_dump(),
        "dry_run": dry_run.model_dump(),
    }
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return target


def load_snapshot(snapshot_id: str, base_dir: Path = DEFAULT_SNAPSHOT_DIR) -> dict:
    target = base_dir / f"{snapshot_id}.json"
    return json.loads(target.read_text(encoding="utf-8"))
