"""Robustez e recuperação após reinício do runtime (plano, §11).

O runtime gratuito é temporário: pode reiniciar ou desaparecer sem
aviso, e com ele vão o modelo descarregado, o backend instalado e a
conversa em memória. Este módulo guarda um estado pequeno e sem
segredos (modelo escolhido, configuração, conversa) para o utilizador
exportar/descarregar e restaurar numa sessão nova, sem repetir todas
as escolhas. Restaurar nunca descarrega nem instala nada sozinho —
apenas repõe as escolhas; as acções continuam explícitas.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from ..chat.conversation import Conversation
from ..config import PocketAIConfig
from ..storage.exporters import redact

STATE_VERSION = 1


class RecoveryError(Exception):
    """Erro accionável de recuperação de estado."""


@dataclass(frozen=True)
class SessionState:
    model_repo: str
    model_file: str
    config: PocketAIConfig
    conversation: Conversation
    saved_at: str

    def to_dict(self) -> dict[str, Any]:
        return redact({
            "version": STATE_VERSION,
            "saved_at": self.saved_at,
            "model_repo": self.model_repo,
            "model_file": self.model_file,
            "config": {
                "context_size": self.config.context_size,
                "temperature": self.config.temperature,
                "top_p": self.config.top_p,
                "max_output_tokens": self.config.max_output_tokens,
            },
            "system_prompt": self.conversation.system_prompt,
            "messages": self.conversation.messages,
        })


def capture_state(
    *,
    model_repo: str,
    model_file: str,
    config: PocketAIConfig,
    conversation: Conversation,
) -> SessionState:
    return SessionState(
        model_repo=model_repo,
        model_file=model_file,
        config=config,
        conversation=conversation,
        saved_at=datetime.now(timezone.utc).isoformat(),
    )


def save_state(state: SessionState, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(state.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return path


def load_state(path: str | Path) -> SessionState:
    path = Path(path)
    if not path.is_file():
        raise RecoveryError(
            f"Ficheiro de estado não encontrado: {path}. Exporta o estado "
            "numa sessão anterior ou começa uma sessão nova."
        )
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RecoveryError(
            "O ficheiro de estado está ilegível ou corrompido. Começa uma "
            "sessão nova; nada foi alterado."
        ) from exc
    if not isinstance(data, dict) or data.get("version") != STATE_VERSION:
        raise RecoveryError(
            "Versão de estado não suportada. Começa uma sessão nova com "
            "esta versão do Pocket AI Cloud."
        )
    try:
        conversation = Conversation(system_prompt=data.get("system_prompt"))
        for message in data.get("messages", []):
            if message["role"] == "user":
                conversation.add_user(str(message["content"]))
            elif message["role"] == "assistant":
                conversation.add_assistant(str(message["content"]))
        return SessionState(
            model_repo=str(data["model_repo"]),
            model_file=str(data["model_file"]),
            config=PocketAIConfig(**data["config"]),
            conversation=conversation,
            saved_at=str(data.get("saved_at", "")),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise RecoveryError(
            "O ficheiro de estado está incompleto ou inválido. Começa uma "
            "sessão nova; nada foi alterado."
        ) from exc


_RECOVERY_STEPS = (
    "Se o runtime reiniciou ou desapareceu:",
    "1. Executa outra vez a célula de arranque (secção 1) — ela repõe o código.",
    "2. Verifica o ambiente (secção 3): CPU/GPU e memória podem ser diferentes.",
    "3. Se guardaste o estado da sessão, restaura-o na secção 11 para "
    "recuperar a conversa e as escolhas de modelo/configuração.",
    "4. Repete a escolha e pré-verificação do modelo (secções 4 e 5); o "
    "modelo descarregado desapareceu com o runtime.",
    "5. Descarrega outra vez (secção 6), reinstala o motor e recarrega "
    "o modelo (secção 7). Exportações anteriores ficam onde as guardaste.",
)


def recovery_instructions() -> str:
    return "\n".join(_RECOVERY_STEPS)


def explain_error(exc: BaseException) -> str:
    """Traduz uma falha em: o que aconteceu + próximo passo concreto."""
    text = str(exc)
    lowered = text.lower()
    if "out of memory" in lowered or "sem memória" in lowered or "cuda" in lowered:
        hint = ("Provável falta de memória. Escolhe uma quantização menor, "
                "reduz o contexto ou liberta o modelo actual antes de carregar outro.")
    elif "404" in lowered or "não encontrado" in lowered:
        hint = ("O recurso não foi encontrado. Confirma o identificador "
                "autor/nome do repositório e o nome exacto do ficheiro GGUF.")
    elif "403" in lowered or "401" in lowered or "gated" in lowered:
        hint = ("Acesso recusado: o repositório pode ser privado ou gated. "
                "O MVP só usa modelos públicos; escolhe outro repositório.")
    elif "429" in lowered or "limite" in lowered:
        hint = "Limite de pedidos atingido. Espera alguns minutos e tenta outra vez."
    elif "sha-256" in lowered or "integridade" in lowered:
        hint = ("A verificação de integridade falhou e o ficheiro foi "
                "descartado. Tenta o download outra vez; se persistir, "
                "escolhe outro ficheiro/modelo.")
    elif "rede" in lowered or "timeout" in lowered or "connection" in lowered:
        hint = ("Falha de ligação. Verifica a rede e repete a acção; "
                "downloads interrompidos retomam do ponto onde pararam.")
    else:
        hint = ("Repete a célula uma vez; se persistir, verifica o ambiente "
                "(secção 3) e guarda a mensagem completa para diagnóstico.")
    return f"O que aconteceu: {text}\nPróximo passo: {hint}"
