from __future__ import annotations

import hashlib
import mimetypes
import os
import shutil
import uuid
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import httpx


def resolve_runtime_root() -> Path:
    configured = os.environ.get("AIE_RUNTIME_DIR", "").strip()
    if configured:
        return Path(configured)

    local_app_data = os.environ.get("LOCALAPPDATA", "").strip()
    if local_app_data:
        return Path(local_app_data) / "AirtableImageEmbedder" / "runtime"

    app_data = os.environ.get("APPDATA", "").strip()
    if app_data:
        return Path(app_data) / "AirtableImageEmbedder" / "runtime"

    return Path.home() / ".airtable-image-embedder" / "runtime"


@dataclass(slots=True)
class DownloadResult:
    url: str
    path: Path | None
    error: str | None = None

    @property
    def succeeded(self) -> bool:
        return self.path is not None and self.error is None


class ImageFetcher:
    def __init__(self, timeout: float = 15.0) -> None:
        self.timeout = timeout
        self._cache: dict[str, DownloadResult] = {}
        runtime_root = resolve_runtime_root()
        runtime_root.mkdir(parents=True, exist_ok=True)
        self._temp_dir = runtime_root / f"aie-images-{uuid.uuid4().hex[:12]}"
        self._temp_dir.mkdir(parents=True, exist_ok=True)
        self._client = httpx.Client(timeout=self.timeout, follow_redirects=True)

    def close(self) -> None:
        close = getattr(self._client, "close", None)
        if callable(close):
            close()
        shutil.rmtree(self._temp_dir, ignore_errors=True)

    def download(self, url: str) -> DownloadResult:
        cached = self._cache.get(url)
        if cached is not None:
            return cached

        try:
            response = self._client.get(url)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            result = DownloadResult(url=url, path=None, error=str(exc))
            self._cache[url] = result
            return result

        extension = _guess_extension(url, response.headers.get("content-type"))
        file_name = f"{hashlib.sha256(url.encode('utf-8')).hexdigest()}{extension}"
        file_path = self._temp_dir / file_name
        file_path.write_bytes(response.content)

        result = DownloadResult(url=url, path=file_path)
        self._cache[url] = result
        return result


def _guess_extension(url: str, content_type: str | None) -> str:
    if content_type:
        mime = content_type.split(";", 1)[0].strip().lower()
        guessed = mimetypes.guess_extension(mime)
        if guessed:
            return guessed

    suffix = Path(urlparse(url).path).suffix
    if suffix:
        return suffix
    return ".img"
