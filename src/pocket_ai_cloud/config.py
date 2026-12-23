"""Configuração por defeito do Pocket AI Cloud.

Responsabilidade única: valores por defeito e validação de configuração.
Nunca guarda tokens, palavras-passe ou outros segredos.
"""

from __future__ import annotations

from dataclasses import dataclass

REPO_URL = "https://github.com/yassinnormahomed/Pocket-AI-Cloud.git"
DEFAULT_BRANCH = "main"


@dataclass(frozen=True)
class PocketAIConfig:
    """Parâmetros seguros por defeito para carregamento e geração.

    Os limites são conservadores para o runtime gratuito e podem ser
    ajustados pelo utilizador dentro dos intervalos validados.
    """

    context_size: int = 4096
    temperature: float = 0.7
    top_p: float = 0.95
    max_output_tokens: int = 512

    def __post_init__(self) -> None:
        if not 512 <= self.context_size <= 32768:
            raise ValueError("context_size deve estar entre 512 e 32768")
        if not 0.0 <= self.temperature <= 2.0:
            raise ValueError("temperature deve estar entre 0.0 e 2.0")
        if not 0.0 < self.top_p <= 1.0:
            raise ValueError("top_p deve estar entre 0.0 (exclusivo) e 1.0")
        if not 1 <= self.max_output_tokens <= 8192:
            raise ValueError("max_output_tokens deve estar entre 1 e 8192")
        if self.max_output_tokens >= self.context_size:
            raise ValueError("max_output_tokens deve ser menor que context_size")
