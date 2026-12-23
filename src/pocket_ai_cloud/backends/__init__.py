"""Backend de inferência GGUF (Fase 5)."""

from .base import (
    STATE_EMPTY,
    STATE_FAILED,
    STATE_LOADING,
    STATE_READY,
    BackendError,
    BackendInfo,
    BackendUnavailable,
    GenerationError,
    GenerationResult,
    ModelLoadError,
)
from .llama_cpp import (
    LlamaCppBackend,
    ensure_backend_installed,
    gpu_offload_supported,
    install_command,
)

__all__ = [
    "STATE_EMPTY",
    "STATE_FAILED",
    "STATE_LOADING",
    "STATE_READY",
    "BackendError",
    "BackendInfo",
    "BackendUnavailable",
    "GenerationError",
    "GenerationResult",
    "LlamaCppBackend",
    "ModelLoadError",
    "ensure_backend_installed",
    "gpu_offload_supported",
    "install_command",
]
