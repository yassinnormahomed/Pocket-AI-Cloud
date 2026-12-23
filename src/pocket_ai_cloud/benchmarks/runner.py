"""Benchmark repetível com condições registadas (plano, §9).

Números sem condições enganam: cada resultado guarda modelo, ficheiro,
quantização, backend/versão, CPU/GPU detectada, contexto, parâmetros,
cenário, timestamp e estado. Não compara hardware diferente como se
fosse equivalente nem afirma velocidade universal de uma só execução.
"""

from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Callable, Optional

from ..backends.base import InferenceBackend
from ..config import PocketAIConfig
from ..diagnostics import RuntimeDiagnostics, collect_runtime_diagnostics

SCENARIOS = {
    "curto": "Explica em duas frases o que é a fotossíntese.",
    "medio": (
        "Escreve um parágrafo curto sobre a importância de guardar água "
        "em casa durante a época seca, com três conselhos práticos."
    ),
}


@dataclass(frozen=True)
class BenchmarkResult:
    status: str  # PASS ou FAIL
    timestamp: str
    scenario: str
    prompt: str
    model_file: Optional[str]
    quantization: Optional[str]
    backend: str
    backend_version: Optional[str]
    device: str
    cpu_model: Optional[str]
    gpu_name: Optional[str]
    is_colab: bool
    context_size: int
    temperature: float
    max_output_tokens: int
    download_seconds: Optional[float] = None
    load_seconds: Optional[float] = None
    generation_seconds: Optional[float] = None
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    tokens_per_second: Optional[float] = None
    ram_available_before_bytes: Optional[int] = None
    ram_available_after_bytes: Optional[int] = None
    vram_free_before_bytes: Optional[int] = None
    vram_free_after_bytes: Optional[int] = None
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return asdict(self)


def run_benchmark(
    backend: InferenceBackend,
    config: PocketAIConfig,
    *,
    scenario: str = "curto",
    model_file: Optional[str] = None,
    quantization: Optional[str] = None,
    download_seconds: Optional[float] = None,
    load_seconds: Optional[float] = None,
    diagnostics_fn: Callable[[], RuntimeDiagnostics] = collect_runtime_diagnostics,
) -> BenchmarkResult:
    if scenario not in SCENARIOS:
        raise ValueError(f"Cenário desconhecido: {scenario!r}. Opções: {sorted(SCENARIOS)}")
    prompt = SCENARIOS[scenario]
    before = diagnostics_fn()
    info = backend.get_runtime_info()
    base = dict(
        timestamp=datetime.now(timezone.utc).isoformat(),
        scenario=scenario,
        prompt=prompt,
        model_file=model_file or info.model_path,
        quantization=quantization,
        backend=info.name,
        backend_version=info.version,
        device=info.device,
        cpu_model=before.cpu_model,
        gpu_name=before.gpu.name,
        is_colab=before.is_colab,
        context_size=config.context_size,
        temperature=config.temperature,
        max_output_tokens=config.max_output_tokens,
        download_seconds=download_seconds,
        load_seconds=load_seconds,
        ram_available_before_bytes=before.memory.available_bytes,
        vram_free_before_bytes=before.gpu.free_vram_bytes,
    )
    try:
        result = backend.generate_chat(
            [{"role": "user", "content": prompt}], config
        )
    except Exception as exc:
        after = diagnostics_fn()
        return BenchmarkResult(
            status="FAIL",
            error=str(exc),
            ram_available_after_bytes=after.memory.available_bytes,
            vram_free_after_bytes=after.gpu.free_vram_bytes,
            **base,
        )
    after = diagnostics_fn()
    elapsed = result.elapsed_seconds
    tokens = result.completion_tokens
    tps = tokens / elapsed if tokens and elapsed and elapsed > 0 else None
    return BenchmarkResult(
        status="PASS",
        generation_seconds=elapsed,
        prompt_tokens=result.prompt_tokens,
        completion_tokens=tokens,
        tokens_per_second=tps,
        ram_available_after_bytes=after.memory.available_bytes,
        vram_free_after_bytes=after.gpu.free_vram_bytes,
        **base,
    )


def format_benchmark(result: BenchmarkResult) -> str:
    lines = [
        f"Benchmark {result.status} — cenário '{result.scenario}' em {result.timestamp}",
        f"  Modelo: {result.model_file} ({result.quantization or 'quantização desconhecida'})",
        f"  Backend: {result.backend} {result.backend_version or ''} | "
        f"dispositivo: {result.device} | Colab: {'sim' if result.is_colab else 'não'}",
        f"  CPU: {result.cpu_model or 'desconhecido'} | GPU: {result.gpu_name or 'nenhuma'}",
        f"  Contexto: {result.context_size} | temperatura: {result.temperature} | "
        f"máx. tokens: {result.max_output_tokens}",
    ]
    if result.status == "PASS":
        tps = f"{result.tokens_per_second:.1f}" if result.tokens_per_second else "?"
        lines.append(
            f"  Geração: {result.completion_tokens} tokens em "
            f"{result.generation_seconds:.1f}s ({tps} tokens/s)"
        )
    else:
        lines.append(f"  Erro: {result.error}")
    lines.append(
        "  Uma execução não é uma velocidade universal; compara apenas "
        "resultados com as mesmas condições."
    )
    return "\n".join(lines)


def export_json(results: list[BenchmarkResult]) -> str:
    return json.dumps([r.to_dict() for r in results], ensure_ascii=False, indent=2)


def export_csv(results: list[BenchmarkResult]) -> str:
    if not results:
        return ""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(results[0].to_dict().keys()))
    writer.writeheader()
    for result in results:
        writer.writerow(result.to_dict())
    return buffer.getvalue()


def export_markdown(results: list[BenchmarkResult]) -> str:
    lines = ["# Benchmarks Pocket AI Cloud", ""]
    lines += [format_benchmark(r) + "\n" for r in results]
    return "\n".join(lines)
