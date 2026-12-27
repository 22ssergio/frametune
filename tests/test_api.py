from pathlib import Path
from fastapi.testclient import TestClient

import api.main as api_main
from agent import snapshots


def test_api_endpoints(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(snapshots, "DEFAULT_SNAPSHOT_DIR", tmp_path)
    monkeypatch.setattr(
        api_main,
        "save_snapshot",
        lambda snap_id, hw, dr: snapshots.save_snapshot(snap_id, hw, dr, base_dir=tmp_path),
    )

    client = TestClient(api_main.app)

    assert client.get("/").status_code == 200
    assert client.get("/health").json() == {"status": "ok"}

    hw_res = client.get("/hardware")
    assert hw_res.status_code == 200
    assert "gpus" in hw_res.json()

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
    assert (tmp_path / f"{body['snapshot_id']}.json").exists()
