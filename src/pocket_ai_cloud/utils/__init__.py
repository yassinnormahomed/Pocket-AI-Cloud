"""Robustez, segurança e recuperação (Fase 9)."""

from .recovery import (
    RecoveryError,
    SessionState,
    capture_state,
    explain_error,
    load_state,
    recovery_instructions,
    save_state,
)

__all__ = [
    "RecoveryError",
    "SessionState",
    "capture_state",
    "explain_error",
    "load_state",
    "recovery_instructions",
    "save_state",
]
