"""Diagnóstico central do runtime: `collect_runtime_diagnostics()`.

Só leitura: não instala pacotes, não descarrega modelos, não monta Drive
nem altera opções do runtime (plano, §4.4). Devolve dados estruturados
com estados normalizados para a interface consumir (plano, §4.3).
"""

from __future__ import annotations

import importlib.util
import os
import platform
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping, Optional

from .gpu import GPU_DETECTED, GpuInfo, Runner, detect_gpu
from .memory import DiskInfo, MemoryInfo, detect_disk, detect_memory

RUNTIME_NOT_COLAB = "RUNTIME_NOT_COLAB"
RAM_INFORMATION_UNAVAILABLE = "RAM_INFORMATION_UNAVAILABLE"
DISK_SPACE_LOW = "DISK_SPACE_LOW"
DIAGNOSTICS_PARTIAL = "DIAGNOSTICS_PARTIAL"

_LIBRARIES = ("psutil", "huggingface_hub", "llama_cpp")


@dataclass(frozen=True)
class RuntimeDiagnostics:
    is_colab: bool
    os_name: str
    python_version: str
    architecture: str
    cpu_model: Optional[str]
    logical_cpus: Optional[int]
    memory: MemoryInfo
    disk: DiskInfo
    gpu: GpuInfo
    libraries: dict[str, bool] = field(default_factory=dict)
    states: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()


def _is_colab(environ: Mapping[str, str]) -> bool:
    return any(
        key in environ
        for key in ("COLAB_RELEASE_TAG", "COLAB_BACKEND_VERSION", "COLAB_GPU")
    )


def _cpu_model(cpuinfo_text: Optional[str] = None) -> Optional[str]:
    if cpuinfo_text is None:
        try:
            cpuinfo_text = Path("/proc/cpuinfo").read_text()
        except OSError:
            cpuinfo_text = ""
    for line in cpuinfo_text.splitlines():
        if line.lower().startswith("model name") and ":" in line:
            name = line.split(":", 1)[1].strip()
            if name:
                return name
    return platform.processor() or None


def collect_runtime_diagnostics(
    *,
    environ: Optional[Mapping[str, str]] = None,
    disk_path: str = ".",
    gpu_runner: Optional[Runner] = None,
    meminfo_text: Optional[str] = None,
    cpuinfo_text: Optional[str] = None,
    disk: Optional[DiskInfo] = None,
    logical_cpus: Optional[int] = None,
) -> RuntimeDiagnostics:
    env = os.environ if environ is None else environ
    is_colab = _is_colab(env)
    memory = detect_memory(meminfo_text)
    disk_info = disk if disk is not None else detect_disk(disk_path)
    gpu = detect_gpu(runner=gpu_runner)
    libraries = {name: importlib.util.find_spec(name) is not None for name in _LIBRARIES}

    states: list[str] = [gpu.status]
    warnings: list[str] = []
    if not is_colab:
        states.append(RUNTIME_NOT_COLAB)
        warnings.append("Não foi detectado ambiente Google Colab.")
    if memory.total_bytes is None or memory.available_bytes is None:
        states.append(RAM_INFORMATION_UNAVAILABLE)
        warnings.append("RAM total/disponível não detectável neste runtime.")
    if disk_info.free_bytes is None:
        warnings.append("Espaço livre no disco temporário não detectável.")
    elif disk_info.low:
        states.append(DISK_SPACE_LOW)
        warnings.append("Pouco espaço livre no disco temporário (< 2 GiB).")
    if gpu.status != GPU_DETECTED:
        warnings.append(
            "GPU não detectada ou sem informação; o caminho CPU continua possível "
            "para modelos pequenos."
        )
    if warnings:
        states.append(DIAGNOSTICS_PARTIAL)

    return RuntimeDiagnostics(
        is_colab=is_colab,
        os_name=f"{platform.system()} {platform.release()}".strip(),
        python_version=platform.python_version(),
        architecture=platform.machine() or "desconhecida",
        cpu_model=_cpu_model(cpuinfo_text),
        logical_cpus=os.cpu_count() if logical_cpus is None else logical_cpus,
        memory=memory,
        disk=disk_info,
        gpu=gpu,
        libraries=libraries,
        states=tuple(states),
        warnings=tuple(warnings),
    )


def _fmt_bytes(value: Optional[int]) -> str:
    if value is None:
        return "desconhecido"
    return f"{value / 1024**3:.1f} GiB"


def format_diagnostics(diag: RuntimeDiagnostics) -> str:
    """Resumo legível em português para apresentar no notebook."""
    gpu_line = (
        f"{diag.gpu.name} (VRAM {_fmt_bytes(diag.gpu.free_vram_bytes)} livre de "
        f"{_fmt_bytes(diag.gpu.total_vram_bytes)}, driver {diag.gpu.driver_version or 'desconhecido'})"
        if diag.gpu.status == GPU_DETECTED
        else f"não detectada/sem informação ({diag.gpu.status})"
    )
    lines = [
        f"Ambiente: {'Google Colab' if diag.is_colab else 'não-Colab'} | "
        f"{diag.os_name} | Python {diag.python_version} | {diag.architecture}",
        f"CPU: {diag.cpu_model or 'desconhecido'} "
        f"({diag.logical_cpus if diag.logical_cpus is not None else '?'} processadores lógicos)",
        f"RAM: {_fmt_bytes(diag.memory.available_bytes)} disponível de "
        f"{_fmt_bytes(diag.memory.total_bytes)}",
        f"Disco temporário: {_fmt_bytes(diag.disk.free_bytes)} livre de "
        f"{_fmt_bytes(diag.disk.total_bytes)}",
        f"GPU: {gpu_line}",
        "Bibliotecas: "
        + ", ".join(f"{k}={'sim' if v else 'não'}" for k, v in diag.libraries.items()),
        f"Estados: {', '.join(diag.states)}",
    ]
    lines += [f"Aviso: {w}" for w in diag.warnings]
    return "\n".join(lines)
