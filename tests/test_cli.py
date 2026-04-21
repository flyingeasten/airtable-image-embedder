from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image as PILImage
from typer.testing import CliRunner

from airtable_image_embedder.cli import app
from airtable_image_embedder.image_fetcher import DownloadResult


class CliFakeFetcher:
    def __init__(self, timeout: float = 15.0) -> None:
        self.timeout = timeout
        self.cache = {}
        self.calls = []
        self.closed = False

    def download(self, url: str) -> DownloadResult:
        cached = self.cache.get(url)
        if cached is not None:
            return cached
        self.calls.append(url)
        image_path = (Path.cwd() / "cli.png")
        PILImage.new("RGB", (20, 20), color="blue").save(image_path)
        result = DownloadResult(url=url, path=image_path)
        self.cache[url] = result
        return result

    def close(self) -> None:
        self.closed = True
        for result in self.cache.values():
            if result.path and result.path.exists():
                result.path.unlink()


def test_cli_embed_command_runs_successfully(tmp_path, monkeypatch) -> None:
    csv_path = tmp_path / "orders.csv"
    pd.DataFrame([{"sku": "A1", "image": "shoe.jpg (https://example.com/a.png)"}]).to_csv(
        csv_path,
        index=False,
        encoding="utf-8-sig",
    )

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("airtable_image_embedder.pipeline.ImageFetcher", CliFakeFetcher)

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["embed", "--input", str(csv_path), "--image-column", "image"],
    )

    assert result.exit_code == 0
    assert "Images embedded: 1" in result.output
    assert (tmp_path / "orders_带图.xlsx").exists()
