from hashlib import sha256
import json

from schemas.hardware import HardwareSnapshot
from schemas.tuning import DryRunResult, TuningProposal


def run_dry_run(snapshot: HardwareSnapshot, proposal: TuningProposal) -> DryRunResult:
    warnings: list[str] = []
    blockers: list[str] = []
    effective = proposal.model_copy(deep=True)

    if snapshot.is_wsl2:
        warnings.append("WSL2 detectado: los ajustes gráficos/driver se simulan sin aplicar al host.")

    primary_vram = snapshot.gpus[0].vram_mb if snapshot.gpus and snapshot.gpus[0].vram_mb is not None else None
    if primary_vram is not None and primary_vram <= 2048 and effective.texture_quality.lower() in {"high", "ultra"}:
        warnings.append("VRAM <= 2 GB: degradando texturas a 'low' para evitar stutters.")
        effective.texture_quality = "low"

    if effective.resolution_scale > 1.25 and (primary_vram is None or primary_vram <= 4096):
        blockers.append("Escalado de resolución > 1.25x bloqueado por margen de VRAM.")

    payload = json.dumps(
        {"hw": snapshot.model_dump(), "proposal": effective.model_dump()},
        sort_keys=True,
    ).encode("utf-8")
    snapshot_id = sha256(payload).hexdigest()[:12]

    rollback_steps = [
        f"Restaurar snapshot previo a {snapshot_id}",
        "Revertir variables de perfil y escala de resolución al estado base",
    ]

    return DryRunResult(
        allowed=len(blockers) == 0,
        snapshot_id=snapshot_id,
        warnings=warnings,
        blockers=blockers,
        rollback_steps=rollback_steps,
        effective_proposal=effective,
    )
