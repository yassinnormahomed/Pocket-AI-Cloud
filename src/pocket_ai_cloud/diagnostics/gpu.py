"""Detecção de GPU NVIDIA via `nvidia-smi`, só leitura.

A presença de `nvidia-smi` não prova que o backend de inferência usa a
GPU; isso só se confirma na Fase 5 (plano, §4.2/§7.5).
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from typing import Callable, Optional

GPU_DETECTED = "GPU_DETECTED"
GPU_NOT_AVAILABLE = "GPU_NOT_AVAILABLE"
GPU_INFORMATION_UNAVAILABLE = "GPU_INFORMATION_UNAVAILABLE"

_QUERY = "name,memory.total,memory.free,driver_version"
Runner = Callable[[list[str]], "subprocess.CompletedProcess[str]"]


@dataclass(frozen=True)
class GpuInfo:
    status: str
    name: Optional[str] = None
    total_vram_bytes: Optional[int] = None
    free_vram_bytes: Optional[int] = None
    driver_version: Optional[str] = None


def _default_runner(args: list[str]) -> "subprocess.CompletedProcess[str]":
    return subprocess.run(args, capture_output=True, text=True, timeout=15)


def parse_nvidia_smi_csv(text: str) -> GpuInfo:
    """Interpreta a saída `--format=csv,noheader,nounits` (memória em MiB)."""
    for line in text.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 4 or not parts[0]:
            continue
        try:
            total = int(float(parts[1])) * 1024**2
            free = int(float(parts[2])) * 1024**2
        except ValueError:
            return GpuInfo(status=GPU_INFORMATION_UNAVAILABLE, name=parts[0])
        return GpuInfo(
            status=GPU_DETECTED,
            name=parts[0],
            total_vram_bytes=total,
            free_vram_bytes=free,
            driver_version=parts[3] or None,
        )
    return GpuInfo(status=GPU_INFORMATION_UNAVAILABLE)


def detect_gpu(
    runner: Optional[Runner] = None,
    which: Callable[[str], Optional[str]] = shutil.which,
) -> GpuInfo:
    if which("nvidia-smi") is None:
        return GpuInfo(status=GPU_NOT_AVAILABLE)
    run = runner or _default_runner
    try:
        result = run(
            ["nvidia-smi", f"--query-gpu={_QUERY}", "--format=csv,noheader,nounits"]
        )
    except (OSError, subprocess.SubprocessError):
        return GpuInfo(status=GPU_INFORMATION_UNAVAILABLE)
    if result.returncode != 0:
        # nvidia-smi existe mas não responde: sem GPU utilizável ou driver
        # em falta. Não inventar — informação indisponível.
        return GpuInfo(status=GPU_INFORMATION_UNAVAILABLE)
    return parse_nvidia_smi_csv(result.stdout or "")
