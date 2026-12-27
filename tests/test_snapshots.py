from pathlib import Path

from agent.dry_run import run_dry_run
from agent.snapshots import load_snapshot, save_snapshot
from schemas.hardware import GpuInfo, HardwareSnapshot
from schemas.tuning import TuningProposal


def test_save_and_load_snapshot(tmp_path: Path):
    hardware = HardwareSnapshot(
        os_name="Linux",
        is_wsl2=True,
        cpu_model="Intel i5",
        cpu_cores_logical=8,
        ram_total_mb=6188,
        gpus=[GpuInfo(name="NVIDIA GeForce MX110", vram_mb=2048, driver_version="582.66")],
    )
    proposal = TuningProposal(profile_name="balanced-1080p", texture_quality="high")
    dry_run = run_dry_run(hardware, proposal)

    saved_path = save_snapshot(dry_run.snapshot_id, hardware, dry_run, base_dir=tmp_path)
    loaded = load_snapshot(dry_run.snapshot_id, base_dir=tmp_path)

    assert saved_path.exists()
    assert loaded["snapshot_id"] == dry_run.snapshot_id
    assert loaded["dry_run"]["effective_proposal"]["texture_quality"] == "low"
