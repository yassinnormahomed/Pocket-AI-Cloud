"""Consulta de repositórios públicos do Hugging Face (só leitura).

Usa a API REST oficial documentada (`/api/models/{id}?blobs=true`) com a
biblioteca padrão — sem dependências novas e sem token para repositórios
públicos. Nunca executa código do repositório remoto nem começa downloads
(plano, §5.1/§5.3).
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Optional

from .metadata import ModelFile, ModelRepoInfo

_API_BASE = "https://huggingface.co/api/models"
_SEGMENT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

# fetch(url) -> (status_http, corpo_json_ou_None); injectável para testes.
Fetcher = Callable[[str], "tuple[int, Optional[dict[str, Any]]]"]


class ModelCatalogError(Exception):
    """Erro base do catálogo, com mensagem accionável para o utilizador."""


class InvalidRepoId(ModelCatalogError):
    pass


class RepoNotFound(ModelCatalogError):
    pass


class RepoAccessError(ModelCatalogError):
    pass


class CatalogNetworkError(ModelCatalogError):
    pass


class NoGGUFFiles(ModelCatalogError):
    pass


class InvalidSelection(ModelCatalogError):
    pass


def validate_repo_id(repo_id: str) -> str:
    repo_id = (repo_id or "").strip()
    parts = repo_id.split("/")
    if len(parts) != 2 or not all(_SEGMENT_RE.match(p) for p in parts):
        raise InvalidRepoId(
            f"Identificador inválido: {repo_id!r}. "
            "Usa o formato autor/nome-do-repositorio."
        )
    if ".." in repo_id:
        raise InvalidRepoId(f"Identificador inválido: {repo_id!r}.")
    return repo_id


def _default_fetch(url: str) -> "tuple[int, Optional[dict[str, Any]]]":
    request = urllib.request.Request(
        url, headers={"User-Agent": "pocket-ai-cloud/0.1", "Accept": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise CatalogNetworkError(
            "Não foi possível contactar o Hugging Face. "
            "Verifica a ligação à Internet e tenta outra vez."
        ) from exc


def _license_of(payload: dict[str, Any]) -> Optional[str]:
    card = payload.get("cardData") or {}
    license_value = card.get("license")
    if isinstance(license_value, str) and license_value.strip():
        return license_value.strip()
    for tag in payload.get("tags") or []:
        if isinstance(tag, str) and tag.startswith("license:"):
            return tag.split(":", 1)[1] or None
    return None


def parse_model_payload(repo_id: str, payload: dict[str, Any]) -> ModelRepoInfo:
    files: list[ModelFile] = []
    for sibling in payload.get("siblings") or []:
        name = sibling.get("rfilename") or ""
        if not name.lower().endswith(".gguf"):
            continue
        lfs = sibling.get("lfs") or {}
        size = sibling.get("size", lfs.get("size"))
        files.append(
            ModelFile(
                filename=name,
                size_bytes=int(size) if isinstance(size, (int, float)) else None,
                sha256=lfs.get("sha256"),
            )
        )
    files.sort(key=lambda f: (f.size_bytes is None, f.size_bytes or 0, f.filename))

    warnings: list[str] = []
    gated = bool(payload.get("gated"))
    if gated:
        warnings.append(
            "Repositório gated: pode exigir aceitar termos/autenticação no "
            "Hugging Face antes do download."
        )
    license_value = _license_of(payload)
    if license_value is None:
        warnings.append(
            "Licença não identificada no repositório; confirma os termos na "
            "página original antes de utilizar ou redistribuir o modelo."
        )
    if any(f.size_bytes is None for f in files):
        warnings.append("Tamanho de pelo menos um ficheiro não publicado.")

    return ModelRepoInfo(
        repo_id=payload.get("id") or repo_id,
        author=payload.get("author"),
        gguf_files=tuple(files),
        license=license_value,
        gated=gated,
        last_modified=payload.get("lastModified"),
        warnings=tuple(warnings),
    )


def fetch_model_info(repo_id: str, *, fetch: Optional[Fetcher] = None) -> ModelRepoInfo:
    """Consulta metadados e ficheiros GGUF. Não descarrega nada."""
    repo_id = validate_repo_id(repo_id)
    url = f"{_API_BASE}/{urllib.parse.quote(repo_id, safe='/')}?blobs=true"
    status, payload = (fetch or _default_fetch)(url)
    if status == 404:
        raise RepoNotFound(
            f"Repositório não encontrado: {repo_id}. "
            "Confirma o identificador autor/nome no Hugging Face."
        )
    if status in (401, 403):
        raise RepoAccessError(
            f"Sem acesso público a {repo_id} (HTTP {status}): pode ser privado "
            "ou gated. O Pocket AI Cloud só usa repositórios públicos."
        )
    if status == 429:
        raise CatalogNetworkError(
            "O Hugging Face limitou os pedidos (HTTP 429). Espera um pouco e tenta outra vez."
        )
    if status != 200 or payload is None:
        raise CatalogNetworkError(
            f"Resposta inesperada do Hugging Face (HTTP {status}). Tenta outra vez."
        )
    info = parse_model_payload(repo_id, payload)
    if not info.gguf_files:
        raise NoGGUFFiles(
            f"{repo_id} não publica ficheiros GGUF. "
            "Escolhe um repositório com modelos GGUF."
        )
    return info


def select_gguf_file(info: ModelRepoInfo, filename: str) -> ModelFile:
    """Selecção explícita do utilizador; nunca escolhe por ele (plano, §5.3)."""
    filename = (filename or "").strip()
    if not filename.lower().endswith(".gguf"):
        raise InvalidSelection(
            f"Ficheiro não suportado: {filename!r}. Só ficheiros .gguf são aceites."
        )
    for model_file in info.gguf_files:
        if model_file.filename == filename:
            return model_file
    available = ", ".join(f.filename for f in info.gguf_files)
    raise InvalidSelection(
        f"{filename!r} não está em {info.repo_id}. Disponíveis: {available}"
    )


def _fmt_size(size_bytes: Optional[int]) -> str:
    if size_bytes is None:
        return "tamanho desconhecido"
    return f"{size_bytes / 1024**3:.2f} GiB"


def format_model_info(info: ModelRepoInfo) -> str:
    lines = [
        f"Repositório: {info.repo_id} ({info.url})",
        f"Autor: {info.author or 'desconhecido'} | "
        f"Licença declarada: {info.license or 'não identificada'} | "
        f"Gated: {'sim' if info.gated else 'não'} | "
        f"Modificado: {info.last_modified or 'desconhecido'}",
        f"Ficheiros GGUF ({len(info.gguf_files)}), do menor para o maior:",
    ]
    for model_file in info.gguf_files:
        quant = model_file.quantization
        quant_text = f"quantização inferida do nome: {quant}" if quant else "quantização desconhecida"
        lines.append(f"  - {model_file.filename} ({_fmt_size(model_file.size_bytes)}, {quant_text})")
    lines += [f"Aviso: {w}" for w in info.warnings]
    lines.append(
        "A licença mostrada é a declarada no repositório, não uma validação "
        "jurídica. Nenhum download foi iniciado."
    )
    return "\n".join(lines)
