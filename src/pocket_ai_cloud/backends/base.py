"""Contrato comum do backend de inferência (plano, §7.1).

Interface pequena e suficiente para o MVP — sem sistema de plugins.
Quem implementa não conhece a interface do notebook nem gere histórico.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Protocol

from ..config import PocketAIConfig

STATE_EMPTY = "EMPTY"
STATE_LOADING = "LOADING"
STATE_READY = "READY"
STATE_FAILED = "FAILED"


class BackendError(Exception):
    """Erro base do backend, com mensagem accionável."""


class BackendUnavailable(BackendError):
    pass


class ModelLoadError(BackendError):
    pass


class GenerationError(BackendError):
    pass


@dataclass(frozen=True)
class GenerationResult:
    text: str
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    elapsed_seconds: Optional[float] = None


@dataclass(frozen=True)
class BackendInfo:
    name: str
    available: bool
    version: Optional[str]
    state: str
    model_path: Optional[str]
    device: str  # "cpu", "gpu" ou "desconhecido" — só o que foi confirmado


class InferenceBackend(Protocol):
    def check_availability(self) -> BackendInfo: ...
    def load_model(self, path: str | Path, config: PocketAIConfig) -> BackendInfo: ...
    def generate_text(self, prompt: str, config: PocketAIConfig) -> GenerationResult: ...
    def generate_chat(
        self, messages: list[dict[str, str]], config: PocketAIConfig
    ) -> GenerationResult: ...
    def unload_model(self) -> None: ...
    def is_loaded(self) -> bool: ...
    def get_runtime_info(self) -> BackendInfo: ...
