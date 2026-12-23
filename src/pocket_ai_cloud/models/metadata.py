"""Metadados normalizados de um repositório de modelo.

Nunca inventa licença, formato ou tamanho: o que a fonte não declara fica
`None` e é apresentado como desconhecido (plano, §5.4). A quantização é
inferida do nome do ficheiro e identificada como inferência (plano, §5.2).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

_QUANT_RE = re.compile(
    r"(?<![A-Za-z0-9])(IQ\d_[A-Z0-9_]+|Q\d(?:_[A-Z0-9]+)*|F16|F32|BF16|FP16)(?![A-Za-z0-9])",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ModelFile:
    filename: str
    size_bytes: Optional[int] = None
    sha256: Optional[str] = None

    @property
    def quantization(self) -> Optional[str]:
        """Quantização inferida do nome do ficheiro (não é um facto da fonte)."""
        match = _QUANT_RE.search(self.filename)
        return match.group(1).upper() if match else None


@dataclass(frozen=True)
class ModelRepoInfo:
    repo_id: str
    author: Optional[str]
    gguf_files: tuple[ModelFile, ...]
    license: Optional[str] = None
    gated: bool = False
    last_modified: Optional[str] = None
    warnings: tuple[str, ...] = ()

    @property
    def url(self) -> str:
        return f"https://huggingface.co/{self.repo_id}"


def infer_quantization(filename: str) -> Optional[str]:
    return ModelFile(filename=filename).quantization
