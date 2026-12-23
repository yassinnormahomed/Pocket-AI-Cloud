"""Backend GGUF via llama-cpp-python (llama.cpp), dentro do runtime.

Instalação sob demanda, só quando o utilizador escolhe executar um GGUF
(plano, §7.3): wheel CPU pré-compilada do índice oficial do projecto,
versão fixada após prova local. A variante GPU (CUDA) existe no mesmo
índice, mas está `NOT_TESTED` até ser provada num Colab com GPU real;
se falhar, o caminho CPU continua disponível.
"""

from __future__ import annotations

import gc
import importlib
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable, Optional

from ..config import PocketAIConfig
from .base import (
    STATE_EMPTY,
    STATE_FAILED,
    STATE_LOADING,
    STATE_READY,
    BackendInfo,
    BackendUnavailable,
    GenerationError,
    GenerationResult,
    ModelLoadError,
)

PINNED_VERSION = "0.3.38"
_CPU_INDEX = "https://abetlen.github.io/llama-cpp-python/whl/cpu"
_CUDA_INDEX = "https://abetlen.github.io/llama-cpp-python/whl/cu124"


def install_command(*, gpu: bool = False) -> list[str]:
    """Comando pip exacto da instalação sob demanda (sem shell)."""
    return [
        sys.executable, "-m", "pip", "install", "-q",
        f"llama-cpp-python=={PINNED_VERSION}",
        "--extra-index-url", _CUDA_INDEX if gpu else _CPU_INDEX,
    ]


def gpu_offload_supported() -> bool:
    """True só se o llama_cpp instalado declarar suporte a offload GPU."""
    module = _import_llama_cpp()
    check = getattr(module, "llama_supports_gpu_offload", None)
    try:
        return bool(check()) if callable(check) else False
    except Exception:
        return False


def ensure_backend_installed(
    *, gpu: bool = False, runner: Optional[Callable[..., Any]] = None
) -> None:
    """Instala o backend se faltar; levanta BackendUnavailable se falhar.

    Com gpu=True e uma variante CPU já instalada, reinstala a variante
    CUDA (antes era ignorado silenciosamente — achado A2 da auditoria).
    """
    if _import_llama_cpp() is not None:
        if not gpu or gpu_offload_supported():
            return
        raise BackendUnavailable(
            "A variante CPU do backend já está carregada neste runtime; "
            "reinstalar a CUDA não a substitui em memória. Reinicia o "
            "runtime (Runtime > Reiniciar sessão), marca USAR_GPU antes "
            "da primeira carga e executa as secções outra vez."
        )
    run = runner or subprocess.run
    result = run(install_command(gpu=gpu), capture_output=True, text=True)
    if getattr(result, "returncode", 1) != 0 or _import_llama_cpp() is None:
        variant = "GPU/CUDA" if gpu else "CPU"
        raise BackendUnavailable(
            f"Não foi possível instalar o backend {variant} "
            f"(llama-cpp-python {PINNED_VERSION}). "
            + ("Tenta a variante CPU." if gpu else "Verifica a ligação e tenta outra vez.")
        )


def _import_llama_cpp():
    try:
        return importlib.import_module("llama_cpp")
    except Exception:
        return None


class LlamaCppBackend:
    """Um modelo de cada vez, estados explícitos, erros sem traceback cru."""

    def __init__(self, llama_factory: Optional[Callable[..., Any]] = None) -> None:
        self._factory = llama_factory
        self._llm: Any = None
        self._state = STATE_EMPTY
        self._model_path: Optional[str] = None
        self._n_gpu_layers = 0

    # -- disponibilidade -------------------------------------------------
    def check_availability(self) -> BackendInfo:
        module = _import_llama_cpp() if self._factory is None else object()
        version = getattr(module, "__version__", None) if module else None
        return BackendInfo(
            name="llama.cpp (llama-cpp-python)",
            available=module is not None,
            version=version,
            state=self._state,
            model_path=self._model_path,
            device=self._device(),
        )

    def _device(self) -> str:
        if self._llm is None:
            return "desconhecido"
        return "gpu" if self._n_gpu_layers else "cpu"

    def is_loaded(self) -> bool:
        return self._llm is not None and self._state == STATE_READY

    def get_runtime_info(self) -> BackendInfo:
        return self.check_availability()

    # -- carga/descarga ----------------------------------------------------
    def load_model(
        self,
        path: str | Path,
        config: PocketAIConfig,
        *,
        n_gpu_layers: int = 0,
    ) -> BackendInfo:
        path = Path(path)
        if not path.is_file():
            self._state = STATE_FAILED
            raise ModelLoadError(
                f"Ficheiro do modelo não encontrado: {path}. "
                "Descarrega-o outra vez na secção de download."
            )
        with path.open("rb") as handle:
            magic = handle.read(4)
        if magic != b"GGUF":
            self._state = STATE_FAILED
            raise ModelLoadError(
                f"{path.name} não é um ficheiro GGUF válido. "
                "Escolhe outro ficheiro ou descarrega outra vez."
            )
        factory = self._factory
        if factory is None:
            module = _import_llama_cpp()
            if module is None:
                self._state = STATE_FAILED
                raise BackendUnavailable(
                    "Backend llama.cpp não instalado. Executa a célula de "
                    "preparação do motor antes de carregar o modelo."
                )
            factory = module.Llama
        if self._llm is not None:
            self.unload_model()
        self._state = STATE_LOADING
        try:
            self._llm = factory(
                model_path=str(path),
                n_ctx=config.context_size,
                n_gpu_layers=n_gpu_layers,
                verbose=False,
            )
        except Exception as exc:  # memória, incompatibilidade, etc.
            self._llm = None
            self._state = STATE_FAILED
            raise ModelLoadError(
                "Não foi possível carregar o modelo (memória insuficiente ou "
                "ficheiro incompatível são as causas habituais). Tenta uma "
                "quantização menor ou contexto mais curto."
            ) from exc
        self._model_path = str(path)
        self._n_gpu_layers = n_gpu_layers
        self._state = STATE_READY
        return self.get_runtime_info()

    def unload_model(self) -> None:
        self._llm = None
        self._model_path = None
        self._n_gpu_layers = 0
        self._state = STATE_EMPTY
        gc.collect()

    # -- geração -----------------------------------------------------------
    def _require_loaded(self) -> Any:
        if not self.is_loaded():
            raise GenerationError(
                "Nenhum modelo carregado. Carrega um modelo antes de conversar."
            )
        return self._llm

    def generate_text(self, prompt: str, config: PocketAIConfig) -> GenerationResult:
        llm = self._require_loaded()
        if not prompt.strip():
            raise GenerationError("Mensagem vazia.")
        start = time.monotonic()
        try:
            output = llm(
                prompt,
                max_tokens=config.max_output_tokens,
                temperature=config.temperature,
                top_p=config.top_p,
            )
        except Exception as exc:
            raise GenerationError(
                "A geração falhou. Tenta contexto mais curto ou recarrega o modelo."
            ) from exc
        return self._result(output, start)

    def generate_chat(
        self, messages: list[dict[str, str]], config: PocketAIConfig
    ) -> GenerationResult:
        llm = self._require_loaded()
        if not messages:
            raise GenerationError("Conversa vazia.")
        start = time.monotonic()
        try:
            output = llm.create_chat_completion(
                messages=messages,
                max_tokens=config.max_output_tokens,
                temperature=config.temperature,
                top_p=config.top_p,
            )
        except Exception as exc:
            raise GenerationError(
                "A geração falhou (o modelo pode não ter template de chat). "
                "Tenta outro modelo ou recarrega."
            ) from exc
        return self._result(output, start)

    @staticmethod
    def _result(output: dict[str, Any], start: float) -> GenerationResult:
        choice = (output.get("choices") or [{}])[0]
        text = choice.get("text")
        if text is None:
            text = (choice.get("message") or {}).get("content", "")
        usage = output.get("usage") or {}
        return GenerationResult(
            text=text,
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            elapsed_seconds=time.monotonic() - start,
        )
