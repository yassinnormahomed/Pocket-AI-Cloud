"""Catálogo de modelos do Hugging Face (Fase 3): consulta e selecção."""

from .huggingface import (
    CatalogNetworkError,
    InvalidRepoId,
    InvalidSelection,
    ModelCatalogError,
    NoGGUFFiles,
    RepoAccessError,
    RepoNotFound,
    fetch_model_info,
    format_model_info,
    select_gguf_file,
    validate_repo_id,
)
from .metadata import ModelFile, ModelRepoInfo, infer_quantization

__all__ = [
    "CatalogNetworkError",
    "InvalidRepoId",
    "InvalidSelection",
    "ModelCatalogError",
    "ModelFile",
    "ModelRepoInfo",
    "NoGGUFFiles",
    "RepoAccessError",
    "RepoNotFound",
    "fetch_model_info",
    "format_model_info",
    "infer_quantization",
    "select_gguf_file",
    "validate_repo_id",
]
