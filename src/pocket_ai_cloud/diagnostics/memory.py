"""Detecção de RAM e disco temporário, só leitura.

Interfaces nativas primeiro (`/proc/meminfo`, `shutil`); `psutil` apenas
complementa se já estiver instalado. Valor não detectado é `None`,
nunca zero disfarçado (plano, §4.2).
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

LOW_DISK_BYTES = 2 * 1024**3  # abaixo disto, avisar DISK_SPACE_LOW


@dataclass(frozen=True)
class MemoryInfo:
    total_bytes: Optional[int] = None
    available_bytes: Optional[int] = None

    @property
    def used_bytes(self) -> Optional[int]:
        if self.total_bytes is None or self.available_bytes is None:
            return None
        return max(self.total_bytes - self.available_bytes, 0)


@dataclass(frozen=True)
class DiskInfo:
    path: str
    total_bytes: Optional[int] = None
    free_bytes: Optional[int] = None

    @property
    def low(self) -> bool:
        return self.free_bytes is not None and self.free_bytes < LOW_DISK_BYTES


def parse_meminfo(text: str) -> MemoryInfo:
    """Extrai MemTotal/MemAvailable de um texto tipo /proc/meminfo (kB)."""
    values: dict[str, int] = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, _, rest = line.partition(":")
        parts = rest.split()
        if key.strip() in ("MemTotal", "MemAvailable") and parts:
            try:
                values[key.strip()] = int(parts[0]) * 1024
            except ValueError:
                continue
    return MemoryInfo(
        total_bytes=values.get("MemTotal"),
        available_bytes=values.get("MemAvailable"),
    )


def detect_memory(meminfo_text: Optional[str] = None) -> MemoryInfo:
    if meminfo_text is not None:
        return parse_meminfo(meminfo_text)
    try:
        return parse_meminfo(Path("/proc/meminfo").read_text())
    except OSError:
        pass
    try:
        import psutil  # opcional; ausência não é erro

        vm = psutil.virtual_memory()
        return MemoryInfo(total_bytes=int(vm.total), available_bytes=int(vm.available))
    except Exception:
        return MemoryInfo()


def detect_disk(path: str = ".") -> DiskInfo:
    try:
        usage = shutil.disk_usage(path)
        return DiskInfo(path=path, total_bytes=usage.total, free_bytes=usage.free)
    except OSError:
        return DiskInfo(path=path)
