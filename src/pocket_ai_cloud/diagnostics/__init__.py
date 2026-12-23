"""Diagnóstico do runtime (Fase 2): só leitura, estados normalizados."""

from .gpu import GPU_DETECTED, GPU_INFORMATION_UNAVAILABLE, GPU_NOT_AVAILABLE, GpuInfo
from .memory import DiskInfo, MemoryInfo
from .runtime import RuntimeDiagnostics, collect_runtime_diagnostics, format_diagnostics

__all__ = [
    "GPU_DETECTED",
    "GPU_INFORMATION_UNAVAILABLE",
    "GPU_NOT_AVAILABLE",
    "DiskInfo",
    "GpuInfo",
    "MemoryInfo",
    "RuntimeDiagnostics",
    "collect_runtime_diagnostics",
    "format_diagnostics",
]
