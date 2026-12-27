from pathlib import Path

from fastapi.testclient import TestClient
import pytest

import api.main as api_main
from agent import snapshots
from schemas.hardware import GpuInfo, HardwareSnapshot


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Aísla la API del hardware real y del directorio de snapshots del repo."""
    fake_hardware = HardwareSnapshot(
        os_name="Linux",
        is_wsl2=True,
        cpu_model="Intel(R) Core(TM) i5-1035G1 CPU @ 1.00GHz",
        cpu_cores_logical=8,
        ram_total_mb=6188,
        gpus=[GpuInfo(name="NVIDIA GeForce MX110", vram_mb=2048, driver_version="582.66")],
    )
    monkeypatch.setattr(api_main, "collect_hardware_snapshot", lambda: fake_hardware)
    monkeypatch.setattr(
        api_main,
        "save_snapshot",
        lambda snap_id, hw, dr: snapshots.save_snapshot(snap_id, hw, dr, base_dir=tmp_path),
    )
    return TestClient(api_main.app)


def test_api_endpoints(client: TestClient, tmp_path: Path):
    assert client.get("/").status_code == 200
    assert client.get("/ui").status_code == 200
    assert client.get("/health").json() == {"status": "ok"}

    hw_res = client.get("/hardware")
    assert hw_res.status_code == 200
    assert hw_res.json()["gpus"][0]["vram_mb"] == 2048

    advice_res = client.get("/advice?query=texturas%20fps")
    assert advice_res.status_code == 200
    assert {r["id"] for r in advice_res.json()["rules"]} == {
        "vram-2gb-textures",
        "fps-60-scaling",
        "wsl2-simulation",
    }

    dry_res = client.post(
        "/dry-run",
        json={
            "profile_name": "balanced-1080p",
            "target_fps": 60,
            "resolution_scale": 1.0,
            "shadows_quality": "medium",
            "texture_quality": "high",
        },
    )
    assert dry_res.status_code == 200
    body = dry_res.json()
    assert body["allowed"] is True
    assert body["effective_proposal"]["texture_quality"] == "low"
    assert body["blockers"] == []
    assert body["rollback_steps"]
    assert (tmp_path / f"{body['snapshot_id']}.json").exists()


def test_advice_limit_validation(client: TestClient):
    assert client.get("/advice?limit=-1").status_code == 422
    assert client.get("/advice?limit=0").status_code == 422
    assert client.get("/advice?limit=21").status_code == 422
    assert len(client.get("/advice?limit=2").json()["rules"]) == 2


def test_advice_excludes_low_vram_rules_on_large_gpu(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    big_gpu = HardwareSnapshot(
        os_name="Linux",
        is_wsl2=False,
        cpu_model="Test",
        cpu_cores_logical=16,
        ram_total_mb=32768,
        gpus=[GpuInfo(name="NVIDIA RTX 4070", vram_mb=8192, driver_version="1")],
    )
    monkeypatch.setattr(api_main, "collect_hardware_snapshot", lambda: big_gpu)
    res = client.get("/advice?query=memoria%20de%20v%C3%ADdeo&limit=20")
    assert res.status_code == 200
    ids = [r["id"] for r in res.json()["rules"]]
    assert "vram-2gb-textures" not in ids


def test_dry_run_blocked_returns_blockers_and_rollback(client: TestClient, tmp_path: Path):
    dry_res = client.post(
        "/dry-run",
        json={
            "profile_name": "too-sharp",
            "target_fps": 60,
            "resolution_scale": 1.5,
            "shadows_quality": "high",
            "texture_quality": "high",
        },
    )
    assert dry_res.status_code == 200
    body = dry_res.json()
    assert body["allowed"] is False
    assert body["blockers"] and "1.25x" in body["blockers"][0]
    assert body["rollback_steps"]
    assert (tmp_path / f"{body['snapshot_id']}.json").exists()


def test_tuning_proposal_validation(client: TestClient):
    base = {
        "profile_name": "balanced-1080p",
        "target_fps": 60,
        "resolution_scale": 1.0,
        "shadows_quality": "medium",
        "texture_quality": "high",
    }
    assert client.post("/dry-run", json={**base, "shadows_quality": "ultra"}).status_code == 422
    assert client.post("/dry-run", json={**base, "texture_quality": "invalid"}).status_code == 422
    assert client.post("/dry-run", json={**base, "profile_name": "x" * 65}).status_code == 422
    assert client.post("/dry-run", json={**base, "profile_name": ""}).status_code == 422
