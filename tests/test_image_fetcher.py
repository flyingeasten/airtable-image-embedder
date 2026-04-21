from __future__ import annotations

from pathlib import Path

import httpx

from airtable_image_embedder.image_fetcher import ImageFetcher
from airtable_image_embedder import image_fetcher as image_fetcher_module


def test_download_uses_per_run_cache(monkeypatch, sample_png_bytes: bytes) -> None:
    calls: list[str] = []

    class FakeResponse:
        def __init__(self, url: str) -> None:
            self.url = url
            self.content = sample_png_bytes
            self.headers = {"content-type": "image/png"}

        def raise_for_status(self) -> None:
            return None

    class FakeClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb) -> None:
            return None

        def get(self, url: str) -> FakeResponse:
            calls.append(url)
            return FakeResponse(url)

    monkeypatch.setattr(image_fetcher_module.httpx, "Client", FakeClient)

    fetcher = ImageFetcher(timeout=3)
    try:
        first = fetcher.download("https://example.com/image.png")
        second = fetcher.download("https://example.com/image.png")

        assert first.succeeded is True
        assert second.succeeded is True
        assert first.path == second.path
        assert first.path is not None and first.path.exists()
        assert calls == ["https://example.com/image.png"]
    finally:
        temp_dir = fetcher._temp_dir
        fetcher.close()

    assert not temp_dir.exists()


def test_failed_download_is_cached(monkeypatch) -> None:
    calls: list[str] = []

    class FakeClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb) -> None:
            return None

        def get(self, url: str):
            calls.append(url)
            raise httpx.ConnectError("boom", request=httpx.Request("GET", url))

    monkeypatch.setattr(image_fetcher_module.httpx, "Client", FakeClient)

    fetcher = ImageFetcher(timeout=3)
    try:
        first = fetcher.download("https://example.com/broken.png")
        second = fetcher.download("https://example.com/broken.png")

        assert first.succeeded is False
        assert second.succeeded is False
        assert first.error
        assert calls == ["https://example.com/broken.png"]
    finally:
        fetcher.close()
