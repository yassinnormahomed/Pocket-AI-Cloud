"""Histórico de conversa em memória (plano, §8.5).

Sem mensagens de sistema silenciosas: a mensagem de sistema só existe se
o utilizador a definir explicitamente. Limpar a conversa não descarrega
o modelo — são acções separadas.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Conversation:
    system_prompt: Optional[str] = None
    _messages: list[dict[str, str]] = field(default_factory=list)

    def add_user(self, content: str) -> None:
        self._messages.append({"role": "user", "content": content})

    def add_assistant(self, content: str) -> None:
        self._messages.append({"role": "assistant", "content": content})

    def drop_oldest(self) -> None:
        if self._messages:
            self._messages.pop(0)

    def pop_last(self) -> None:
        if self._messages:
            self._messages.pop()

    def clear(self) -> None:
        self._messages.clear()

    @property
    def messages(self) -> list[dict[str, str]]:
        return [dict(m) for m in self._messages]

    def to_messages(self) -> list[dict[str, str]]:
        head = (
            [{"role": "system", "content": self.system_prompt}]
            if self.system_prompt
            else []
        )
        return head + self.messages

    def __len__(self) -> int:
        return len(self._messages)
