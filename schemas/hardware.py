from pydantic import BaseModel, Field


class GpuInfo(BaseModel):
    name: str
    vram_mb: int | None = Field(default=None, ge=0)
    driver_version: str | None = None


class HardwareSnapshot(BaseModel):
    os_name: str
    is_wsl2: bool = False
    cpu_model: str
    cpu_cores_logical: int = Field(ge=1)
    ram_total_mb: int = Field(ge=1)
    gpus: list[GpuInfo] = Field(default_factory=list)
