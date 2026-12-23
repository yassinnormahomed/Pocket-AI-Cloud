"""Motor de chat: valida, chama o backend e mantém o histórico (plano, §8.3)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from ..backends.base import GenerationError, GenerationResult, InferenceBackend
from ..config import PocketAIConfig
from .conversation import Conversation


@dataclass(frozen=True)
class ChatTurn:
    user_text: str
    result: GenerationResult

    @property
    def assistant_text(self) -> str:
        return self.result.text


def estimate_tokens(text: str) -> int:
    """Estimativa declarada (~4 caracteres/token); não é o tokenizer real."""
    return max(1, len(text) // 4)


class ChatEngine:
    def __init__(
        self,
        backend: InferenceBackend,
        config: Optional[PocketAIConfig] = None,
        conversation: Optional[Conversation] = None,
    ) -> None:
        self.backend = backend
        self.config = config or PocketAIConfig()
        self.conversation = conversation or Conversation()
        self.last_turn: Optional[ChatTurn] = None
        self.trimmed_messages = 0

    def _fit_context(self) -> None:
        """A6: corta os turnos mais antigos antes de exceder o contexto.

        Orçamento = contexto - reserva para a resposta - margem. A
        contagem é uma estimativa declarada; o corte é registado em
        `trimmed_messages` e nunca apaga a mensagem de sistema nem a
        pergunta actual.
        """
        budget = max(
            256,
            self.config.context_size - self.config.max_output_tokens - 128,
        )
        messages = self.conversation.to_messages()
        total = sum(estimate_tokens(m["content"]) + 4 for m in messages)
        while total > budget and len(self.conversation) > 1:
            oldest = self.conversation.messages[0]
            total -= estimate_tokens(oldest["content"]) + 4
            self.conversation.drop_oldest()
            self.trimmed_messages += 1

    def send(self, text: str) -> ChatTurn:
        text = (text or "").strip()
        if not text:
            raise GenerationError("Mensagem vazia. Escreve uma pergunta.")
        if not self.backend.is_loaded():
            raise GenerationError(
                "Nenhum modelo carregado. Carrega um modelo na secção do motor "
                "antes de conversar."
            )
        self.conversation.add_user(text)
        self._fit_context()
        try:
            result = self.backend.generate_chat(
                self.conversation.to_messages(), self.config
            )
        except Exception:
            # Não poluir o histórico com uma pergunta sem resposta.
            self.conversation.pop_last()
            raise
        self.conversation.add_assistant(result.text)
        self.last_turn = ChatTurn(user_text=text, result=result)
        return self.last_turn

    def clear(self) -> None:
        """Limpa só a conversa; o modelo continua carregado (plano, §8.5)."""
        self.conversation.clear()
        self.last_turn = None

    def status_line(self) -> str:
        info = self.backend.get_runtime_info()
        model = info.model_path or "nenhum"
        return (
            f"Modelo: {model} | estado: {info.state} | dispositivo: {info.device} | "
            f"mensagens na conversa: {len(self.conversation)}"
        )
