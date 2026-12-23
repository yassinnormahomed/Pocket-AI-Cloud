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
