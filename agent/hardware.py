from pathlib import Path
import os
import platform
import shutil
import subprocess

from schemas.hardware import GpuInfo, HardwareSnapshot


def _is_wsl2() -> bool:
    version_path = Path("/proc/version")
    if not version_path.exists():
        return False
    content = version_path.read_text(encoding="utf-8", errors="ignore").lower()
    return "microsoft" in content or "wsl" in content


def _cpu_model() -> str:
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        for line in cpuinfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    return platform.processor() or "Unknown CPU"


def _ram_total_mb() -> int:
    meminfo = Path("/proc/meminfo")
    if meminfo.exists():
        for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("MemTotal:"):
                kb = int(line.split()[1])
                return max(1, kb // 1024)
    return 1


def _detect_gpus() -> list[GpuInfo]:
    nvidia_smi = shutil.which("nvidia-smi")
    if not nvidia_smi:
        return []
    try:
        proc = subprocess.run(
            [
                nvidia_smi,
                "--query-gpu=name,memory.total,driver_version",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=3,
            check=True,
        )
    except (subprocess.SubprocessError, OSError):
        return []

    gpus: list[GpuInfo] = []
    for line in proc.stdout.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if not parts or not parts[0]:
            continue
        vram = int(float(parts[1])) if len(parts) > 1 and parts[1].replace(".", "", 1).isdigit() else None
        driver = parts[2] if len(parts) > 2 and parts[2] else None
        gpus.append(GpuInfo(name=parts[0], vram_mb=vram, driver_version=driver))
    return gpus


def collect_hardware_snapshot() -> HardwareSnapshot:
    return HardwareSnapshot(
        os_name=platform.system() or "Linux",
        is_wsl2=_is_wsl2(),
        cpu_model=_cpu_model(),
        cpu_cores_logical=os.cpu_count() or 1,
        ram_total_mb=_ram_total_mb(),
        gpus=_detect_gpus(),
    )
