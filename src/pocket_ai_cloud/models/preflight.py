"""Pré-verificação conservadora de recursos antes do download (plano, §6).

O tamanho do ficheiro não é a memória total da inferência: há cache KV,
buffers e overhead do backend, que dependem da arquitectura do modelo.
Por isso a estimativa é deliberadamente conservadora e apresentada como
aproximada, com três estados e nunca como garantia:

- `LIKELY_FITS` — recursos detectados parecem adequados;
- `UNCERTAIN` — informação insuficiente ou recursos perto do limite;
- `NOT_RECOMMENDED` — recursos claramente insuficientes.

Informação essencial em falta dá `UNCERTAIN`, nunca `LIKELY_FITS` (§6.1).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from ..diagnostics import RuntimeDiagnostics
from .metadata import ModelFile

LIKELY_FITS = "LIKELY_FITS"
UNCERTAIN = "UNCERTAIN"
NOT_RECOMMENDED = "NOT_RECOMMENDED"

# Overhead mínimo assumido além dos pesos (cache KV/buffers/backend).
_MIN_OVERHEAD = 256 * 1024**2
# Margem de segurança sobre a RAM disponível para declarar LIKELY_FITS.
_RAM_MARGIN = 0.85


@dataclass(frozen=True)
class PreflightResult:
    status: str
    filename: str
    file_size_bytes: Optional[int]
    estimated_memory_bytes: Optional[int]
    ram_available_bytes: Optional[int]
    vram_free_bytes: Optional[int]
    disk_free_bytes: Optional[int]
    context_size: int
    reasons: tuple[str, ...]


def estimate_memory_bytes(file_size_bytes: int, context_size: int) -> int:
    """Estimativa conservadora: pesos + 10% + overhead de contexto."""
    overhead = max(_MIN_OVERHEAD, context_size * 64 * 1024)
    return int(file_size_bytes * 1.10) + overhead


def preflight(
    model_file: ModelFile,
    diagnostics: RuntimeDiagnostics,
    *,
    context_size: int = 4096,
) -> PreflightResult:
    size = model_file.size_bytes
    ram = diagnostics.memory.available_bytes
    vram = diagnostics.gpu.free_vram_bytes
    disk = diagnostics.disk.free_bytes
    reasons: list[str] = []

    if size is None:
        return PreflightResult(
            status=UNCERTAIN,
            filename=model_file.filename,
            file_size_bytes=None,
            estimated_memory_bytes=None,
            ram_available_bytes=ram,
            vram_free_bytes=vram,
            disk_free_bytes=disk,
            context_size=context_size,
            reasons=("Tamanho do ficheiro não publicado; impossível estimar.",),
        )

    estimated = estimate_memory_bytes(size, context_size)
    status = LIKELY_FITS

    # Disco temporário
    if disk is None:
        status = UNCERTAIN
        reasons.append("Espaço livre no disco temporário desconhecido.")
    elif disk < int(size * 1.05):
        status = NOT_RECOMMENDED
        reasons.append("Disco temporário livre insuficiente para o ficheiro.")
    else:
        reasons.append("Disco temporário suficiente para o ficheiro.")

    # Memória (RAM, com VRAM como possível offload parcial)
    if ram is None and vram is None:
        if status != NOT_RECOMMENDED:
            status = UNCERTAIN
        reasons.append("RAM e VRAM desconhecidas; compatibilidade incerta.")
    elif ram is not None and estimated <= ram * _RAM_MARGIN:
        reasons.append("Estimativa de memória dentro da RAM disponível com margem.")
    elif vram is not None and size <= vram * 0.9 and (ram or 0) + vram >= estimated:
        if status != NOT_RECOMMENDED:
            status = UNCERTAIN
        reasons.append(
            "Pesos cabem na VRAM livre, mas o offload depende do backend; "
            "compatibilidade incerta até testar."
        )
    elif ram is not None and estimated > ram * 1.5 and (vram is None or size > vram):
        status = NOT_RECOMMENDED
        reasons.append("Estimativa de memória muito acima da RAM disponível.")
    else:
        if status != NOT_RECOMMENDED:
            status = UNCERTAIN
        reasons.append("Estimativa de memória perto do limite detectado.")

    reasons.append(
        "Estimativa aproximada (pesos + 10% + overhead de contexto); "
        "o tamanho do ficheiro não é a memória total da inferência."
    )
    return PreflightResult(
        status=status,
        filename=model_file.filename,
        file_size_bytes=size,
        estimated_memory_bytes=estimated,
        ram_available_bytes=ram,
        vram_free_bytes=vram,
        disk_free_bytes=disk,
        context_size=context_size,
        reasons=tuple(reasons),
    )


def _fmt(value: Optional[int]) -> str:
    return "desconhecido" if value is None else f"{value / 1024**3:.2f} GiB"


def format_preflight(result: PreflightResult) -> str:
    lines = [
        f"Pré-verificação: {result.status} — {result.filename}",
        f"  Ficheiro: {_fmt(result.file_size_bytes)} | "
        f"memória estimada: {_fmt(result.estimated_memory_bytes)} "
        f"(contexto {result.context_size})",
        f"  RAM disponível: {_fmt(result.ram_available_bytes)} | "
        f"VRAM livre: {_fmt(result.vram_free_bytes)} | "
        f"disco livre: {_fmt(result.disk_free_bytes)}",
    ]
    lines += [f"  - {reason}" for reason in result.reasons]
    return "\n".join(lines)
