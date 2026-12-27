from pydantic import BaseModel, Field


class TuningProposal(BaseModel):
    profile_name: str
    target_fps: int = Field(default=60, ge=15, le=360)
    resolution_scale: float = Field(default=1.0, ge=0.25, le=2.0)
    shadows_quality: str = Field(default="medium")
    texture_quality: str = Field(default="medium")


class DryRunResult(BaseModel):
    allowed: bool
    snapshot_id: str
    warnings: list[str] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    rollback_steps: list[str] = Field(default_factory=list)
    effective_proposal: TuningProposal
