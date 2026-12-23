"""Exportação da sessão em Markdown/JSON (plano, §10).

A exportação é sempre uma acção explícita do utilizador, nunca inclui
segredos (chaves sensíveis são removidas recursivamente) e nunca
sobrescreve ficheiros existentes em silêncio. O Google Drive é apenas
opcional e só é usado com confirmação explícita e Drive já montado
pelo utilizador; o runtime temporário pode desaparecer a qualquer
momento, por isso a exportação existe.
"""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from ..benchmarks.runner import BenchmarkResult, format_benchmark
from ..chat.conversation import Conversation
from ..config import PocketAIConfig
from ..diagnostics import RuntimeDiagnostics, format_diagnostics

_SENSITIVE = ("password", "secret", "api_key", "apikey",
              "authorization", "cookie", "credential")
# "token" sozinho apanhava campos legítimos como max_output_tokens e
# completion_tokens (bug apanhado na validação real no Colab); só são
# sensíveis chaves de credencial terminadas em _token ou iguais a token.
_SENSITIVE_SUFFIXES = ("_token",)


def _is_sensitive(key: object) -> bool:
    name = str(key).lower()
    return (
        name == "token"
        or name.endswith(_SENSITIVE_SUFFIXES)
        or any(word in name for word in _SENSITIVE)
    )


class ExportError(Exception):
    """Erro accionável de exportação."""


def redact(value: Any) -> Any:
    """Remove recursivamente chaves que pareçam segredos."""
    if isinstance(value, dict):
        return {
            key: redact(item)
            for key, item in value.items()
            if not _is_sensitive(key)
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


@dataclass(frozen=True)
class SessionRecord:
    timestamp: str
    model: dict[str, Any]
    config: dict[str, Any]
    diagnostics_summary: Optional[str]
    messages: list[dict[str, str]]
    benchmarks: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return redact({
            "timestamp": self.timestamp,
            "model": self.model,
            "config": self.config,
            "diagnostics_summary": self.diagnostics_summary,
            "messages": self.messages,
            "benchmarks": self.benchmarks,
        })


def build_session_record(
    *,
    model: dict[str, Any],
    config: PocketAIConfig,
    conversation: Conversation,
    diagnostics: Optional[RuntimeDiagnostics] = None,
    benchmarks: Optional[list[BenchmarkResult]] = None,
) -> SessionRecord:
    return SessionRecord(
        timestamp=datetime.now(timezone.utc).isoformat(),
        model=redact(model),
        config={
            "context_size": config.context_size,
            "temperature": config.temperature,
            "top_p": config.top_p,
            "max_output_tokens": config.max_output_tokens,
        },
        diagnostics_summary=(
            format_diagnostics(diagnostics) if diagnostics is not None else None
        ),
        messages=conversation.messages,
        benchmarks=[b.to_dict() for b in (benchmarks or [])],
    )


def export_session_json(record: SessionRecord) -> str:
    return json.dumps(record.to_dict(), ensure_ascii=False, indent=2)


def export_session_markdown(record: SessionRecord) -> str:
    data = record.to_dict()
    lines = [
        "# Sessão Pocket AI Cloud",
        "",
        f"- Data/hora (UTC): {data['timestamp']}",
        f"- Modelo: {data['model']}",
        f"- Configuração: {data['config']}",
        "",
    ]
    if data["diagnostics_summary"]:
        lines += ["## Ambiente", "", "```", data["diagnostics_summary"], "```", ""]
    lines += ["## Conversa", ""]
    if not data["messages"]:
        lines.append("_(sem mensagens)_")
    for message in data["messages"]:
        who = "Tu" if message["role"] == "user" else "Modelo"
        lines += [f"**{who}:** {message['content']}", ""]
    if data["benchmarks"]:
        lines += ["## Benchmarks", ""]
        for item in data["benchmarks"]:
            lines += ["```", format_benchmark(BenchmarkResult(**item)), "```", ""]
    return "\n".join(lines)


def save_export(
    record: SessionRecord,
    directory: str | Path,
    *,
    fmt: str = "markdown",
) -> Path:
    """Grava a exportação sem sobrescrever ficheiros existentes."""
    if fmt not in ("markdown", "json"):
        raise ExportError(f"Formato desconhecido: {fmt!r}. Usa 'markdown' ou 'json'.")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    extension = "md" if fmt == "markdown" else "json"
    content = (
        export_session_markdown(record) if fmt == "markdown"
        else export_session_json(record)
    )
    candidate = directory / f"pocket-ai-cloud-sessao-{stamp}.{extension}"
    counter = 1
    while candidate.exists():
        counter += 1
        candidate = directory / f"pocket-ai-cloud-sessao-{stamp}-{counter}.{extension}"
    candidate.write_text(content, encoding="utf-8")
    return candidate


def copy_to_drive(
    export_path: str | Path,
    *,
    drive_root: str | Path = "/content/drive/MyDrive",
    confirm: bool = False,
) -> Path:
    """Copia para o Drive apenas com confirmação e Drive já montado.

    Montar o Drive é uma acção do utilizador no notebook (com o seu
    consentimento no fluxo da Google); esta função nunca o monta nem
    guarda pesos de modelos por defeito.
    """
    if not confirm:
        raise ExportError(
            "Cópia para o Drive não confirmada. Confirma explicitamente "
            "antes de copiar."
        )
    drive_root = Path(drive_root)
    if not drive_root.is_dir():
        raise ExportError(
            "Google Drive não está montado. Monta-o primeiro na célula "
            "opcional do notebook, ou descarrega a exportação directamente."
        )
    export_path = Path(export_path)
    destination = drive_root / export_path.name
    if destination.exists():
        raise ExportError(
            f"Já existe {destination.name} no Drive; nada foi sobrescrito."
        )
    shutil.copyfile(export_path, destination)
    return destination
