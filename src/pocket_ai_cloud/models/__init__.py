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
from .files import ConfirmationRequired, DownloadError, download_gguf, download_url
from .metadata import ModelFile, ModelRepoInfo, infer_quantization
from .preflight import (
    LIKELY_FITS,
    NOT_RECOMMENDED,
    UNCERTAIN,
    PreflightResult,
    format_preflight,
    preflight,
)

__all__ = [
    "LIKELY_FITS",
    "NOT_RECOMMENDED",
    "UNCERTAIN",
    "ConfirmationRequired",
    "DownloadError",
    "PreflightResult",
    "download_gguf",
    "download_url",
    "format_preflight",
    "preflight",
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
