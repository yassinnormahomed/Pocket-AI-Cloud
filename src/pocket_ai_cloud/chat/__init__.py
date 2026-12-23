"""Chat integrado no notebook (Fase 6)."""

from .conversation import Conversation
from .engine import ChatEngine, ChatTurn

__all__ = ["ChatEngine", "ChatTurn", "Conversation"]
