"""Download controlado de um único ficheiro GGUF (plano, §6.3/§6.4).

- Só começa com confirmação explícita (`confirm=True`).
- Descarrega apenas o ficheiro escolhido, para o disco temporário.
- Retoma com `Range` se existir um `.part` de uma tentativa anterior.
- Verifica tamanho e SHA-256 quando publicados; renomeia atomicamente.
- Sem shell, sem comandos do utilizador, sem tokens impressos.
"""

from __future__ import annotations

import hashlib
import shutil
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable, Optional

from .huggingface import ModelCatalogError
from .metadata import ModelFile, ModelRepoInfo

_CHUNK = 1024 * 256
ProgressCallback = Callable[[int, Optional[int]], None]
# opener(request) -> resposta com .status, .headers e .read(n)
Opener = Callable[[urllib.request.Request], object]


class ConfirmationRequired(ModelCatalogError):
    pass


class DownloadError(ModelCatalogError):
    pass


def _validate_filename(filename: str) -> str:
    parts = filename.split("/")
    if (
        not filename.lower().endswith(".gguf")
        or filename.startswith("/")
        or any(part in ("", ".", "..") for part in parts)
    ):
        raise DownloadError(f"Nome de ficheiro não aceite: {filename!r}")
    return filename


def download_url(repo_id: str, filename: str) -> str:
    return (
        f"https://huggingface.co/{repo_id}/resolve/main/"
        f"{urllib.parse.quote(filename, safe='/')}"
    )


def _default_opener(request: urllib.request.Request):
    return urllib.request.urlopen(request, timeout=60)


def _sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(_CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_gguf(
    info: ModelRepoInfo,
    model_file: ModelFile,
    dest_dir: str | Path,
    *,
    confirm: bool = False,
    opener: Optional[Opener] = None,
    progress: Optional[ProgressCallback] = None,
) -> Path:
    """Descarrega o ficheiro escolhido e devolve o caminho final."""
    if not confirm:
        raise ConfirmationRequired(
            "Download não confirmado. Confirma explicitamente a selecção "
            f"de {model_file.filename} antes de descarregar."
        )
    filename = _validate_filename(model_file.filename)
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    final = dest_dir / Path(filename).name
    part = final.with_suffix(final.suffix + ".part")

    expected = model_file.size_bytes
    if final.exists() and expected is not None and final.stat().st_size == expected:
        if model_file.sha256 is None or _sha256_of(final) == model_file.sha256:
            return final

    # A7: .part já completo (interrupção após o último byte) finaliza
    # sem pedir Range, que daria HTTP 416 em todas as tentativas.
    if part.exists() and expected is not None:
        part_size = part.stat().st_size
        if part_size == expected:
            if model_file.sha256 is None or _sha256_of(part) == model_file.sha256:
                part.replace(final)
                return final
            part.unlink(missing_ok=True)
        elif part_size > expected:
            part.unlink(missing_ok=True)

    free = shutil.disk_usage(dest_dir).free
    already = part.stat().st_size if part.exists() else 0
    if expected is not None and free < (expected - already):
        raise DownloadError(
            "Espaço livre insuficiente no disco temporário para este ficheiro. "
            "Escolhe uma quantização menor ou liberta espaço."
        )

    headers = {"User-Agent": "pocket-ai-cloud/0.1"}
    if already > 0:
        headers["Range"] = f"bytes={already}-"
    request = urllib.request.Request(download_url(info.repo_id, filename), headers=headers)
    open_url = opener or _default_opener
    try:
        response = open_url(request)
    except urllib.error.HTTPError as exc:
        if exc.code == 416 and already > 0:
            # Range para lá do fim: o parcial não serve; recomeçar limpo.
            part.unlink(missing_ok=True)
            raise DownloadError(
                "O ficheiro parcial estava inválido e foi descartado. "
                "Executa o download outra vez para recomeçar do zero."
            ) from exc
        raise DownloadError(
            f"O Hugging Face recusou o download (HTTP {exc.code}). "
            "O ficheiro pode ter sido removido ou exigir acesso gated."
        ) from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise DownloadError(
            "Falha de rede durante o download. O progresso parcial foi "
            "guardado e a próxima tentativa retoma de onde parou."
        ) from exc

    status = getattr(response, "status", 200)
    resuming = already > 0 and status == 206
    downloaded = already if resuming else 0
    mode = "ab" if resuming else "wb"
    try:
        with part.open(mode) as handle:
            while True:
                chunk = response.read(_CHUNK)
                if not chunk:
                    break
                handle.write(chunk)
                downloaded += len(chunk)
                if progress is not None:
                    progress(downloaded, expected)
    except (OSError, TimeoutError) as exc:
        raise DownloadError(
            "Download interrompido. O ficheiro parcial foi guardado e a "
            "próxima tentativa retoma de onde parou."
        ) from exc
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            close()

    actual = part.stat().st_size
    if expected is not None and actual != expected:
        raise DownloadError(
            f"Tamanho divergente: esperados {expected} bytes, recebidos {actual}. "
            "O ficheiro parcial foi guardado; tenta outra vez para retomar."
        )
    if model_file.sha256 is not None and _sha256_of(part) != model_file.sha256:
        part.unlink(missing_ok=True)
        raise DownloadError(
            "SHA-256 não corresponde ao publicado; ficheiro descartado. "
            "Tenta descarregar outra vez."
        )
    part.replace(final)
    return final
