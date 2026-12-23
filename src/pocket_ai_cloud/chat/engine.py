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

    def _messages_for_send(self) -> list:
        """A6: vista aparada para o backend; o histórico fica intacto.

        Corta pares completos (pergunta+resposta) mais antigos até caber
        no orçamento estimado, nunca começa por `assistant`, e regista
        quantas mensagens ficaram fora do envio em `trimmed_messages`.
        """
        budget = max(
            256,
            self.config.context_size - self.config.max_output_tokens - 128,
        )
        messages = self.conversation.to_messages()
        head = messages[:1] if messages and messages[0]["role"] == "system" else []
        body = messages[len(head):]
        def cost(ms):
            return sum(estimate_tokens(m["content"]) + 4 for m in ms)
        trimmed = 0
        while len(body) > 1 and cost(head + body) > budget:
            drop = 2 if len(body) > 2 else 1
            body = body[drop:]
            trimmed += drop
        while body and body[0]["role"] == "assistant" and len(body) > 1:
            body = body[1:]
            trimmed += 1
        self.trimmed_messages = trimmed
        return head + body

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
                self._messages_for_send(), self.config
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
        linha = (
            f"Modelo: {model} | estado: {info.state} | dispositivo: {info.device} | "
            f"mensagens na conversa: {len(self.conversation)}"
        )
        if self.trimmed_messages:
            linha += (
                f" | aviso: {self.trimmed_messages} mensagens antigas "
                "fora do envio (limite de contexto)"
            )
        return linha
