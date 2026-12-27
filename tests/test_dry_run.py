from agent.dry_run import run_dry_run
from schemas.hardware import GpuInfo, HardwareSnapshot
from schemas.tuning import TuningProposal


def test_dry_run_downgrades_textures_on_low_vram():
    snap = HardwareSnapshot(
        os_name="Linux",
        is_wsl2=True,
        cpu_model="Intel i5",
        cpu_cores_logical=8,
        ram_total_mb=6188,
        gpus=[GpuInfo(name="NVIDIA GeForce MX110", vram_mb=2048, driver_version="582.66")],
    )
    proposal = TuningProposal(profile_name="balanced-1080p", texture_quality="high")

    result = run_dry_run(snap, proposal)

    assert result.allowed is True
    assert result.effective_proposal.texture_quality == "low"
    assert len(result.snapshot_id) == 12
