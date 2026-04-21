from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from PIL import Image as PILImage

from airtable_image_embedder.image_fetcher import DownloadResult
from airtable_image_embedder.models import PipelineOptions
from airtable_image_embedder.pipeline import run_embed_pipeline


class FakeFetcher:
    created_instances: list["FakeFetcher"] = []

    def __init__(self, timeout: float = 15.0) -> None:
        self.timeout = timeout
        self.cache: dict[str, DownloadResult] = {}
        self.calls: list[str] = []
        self.closed = False
        self.workspace = Path.cwd()
        type(self).created_instances.append(self)

    def download(self, url: str) -> DownloadResult:
        cached = self.cache.get(url)
        if cached is not None:
            return cached

        self.calls.append(url)
        if "fail" in url:
            result = DownloadResult(url=url, path=None, error="boom")
        else:
            image_path = self.workspace / f"{len(self.cache)}.png"
            PILImage.new("RGB", (32, 24), color="red").save(image_path)
            result = DownloadResult(url=url, path=image_path)
        self.cache[url] = result
        return result

    def close(self) -> None:
        self.closed = True
        for result in self.cache.values():
            if result.path and result.path.exists():
                result.path.unlink()


def test_run_embed_pipeline_generates_workbook_and_caches_duplicate_urls(tmp_path, monkeypatch) -> None:
    csv_path = tmp_path / "orders.csv"
    pd.DataFrame(
        [
            {"sku": "A1", "image": "shoe.jpg (https://example.com/a.png)"},
            {"sku": "A2", "image": "shoe.jpg (https://example.com/a.png)"},
            {"sku": "A3", "image": ""},
            {"sku": "A4", "image": "shoe.jpg (https://example.com/fail.png)"},
        ]
    ).to_csv(csv_path, index=False, encoding="utf-8-sig")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("airtable_image_embedder.pipeline.ImageFetcher", FakeFetcher)

    summary = run_embed_pipeline(
        PipelineOptions(
            input_csv=csv_path,
            image_column="image",
            image_height=80,
        )
    )

    assert summary.total_rows == 4
    assert summary.embedded_count == 2
    assert summary.empty_image_count == 1
    assert summary.failed_image_count == 1
    assert summary.output_path.exists()

    fake_instance = FakeFetcher.created_instances[-1]
    assert fake_instance.calls == ["https://example.com/a.png", "https://example.com/fail.png"]
    assert fake_instance.closed is True

    workbook = load_workbook(summary.output_path)
    sheet = workbook.active
    headers = [cell.value for cell in sheet[1]]
    assert headers == ["sku", "image", "图片预览"]
    assert len(sheet._images) == 2


def test_run_embed_pipeline_supports_custom_preview_column_position(tmp_path, monkeypatch) -> None:
    csv_path = tmp_path / "orders-custom-position.csv"
    pd.DataFrame(
        [
            {"sku": "A1", "image": "shoe.jpg (https://example.com/a.png)"},
        ]
    ).to_csv(csv_path, index=False, encoding="utf-8-sig")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("airtable_image_embedder.pipeline.ImageFetcher", FakeFetcher)

    summary = run_embed_pipeline(
        PipelineOptions(
            input_csv=csv_path,
            image_column="image",
            preview_column_position=1,
            image_height=80,
        )
    )

    workbook = load_workbook(summary.output_path)
    sheet = workbook.active
    headers = [cell.value for cell in sheet[1]]
    assert headers == ["图片预览", "sku", "image"]
    assert len(sheet._images) == 1


def test_run_embed_pipeline_supports_multiple_images_per_row(tmp_path, monkeypatch) -> None:
    csv_path = tmp_path / "orders-multi.csv"
    pd.DataFrame(
        [
            {
                "sku": "A1",
                "image": "a.jpg (https://example.com/a.png), b.jpg (https://example.com/b.png), c.jpg (https://example.com/c.png)",
            },
        ]
    ).to_csv(csv_path, index=False, encoding="utf-8-sig")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("airtable_image_embedder.pipeline.ImageFetcher", FakeFetcher)

    summary = run_embed_pipeline(
        PipelineOptions(
            input_csv=csv_path,
            image_column="image",
            max_images_per_row=2,
            image_height=80,
        )
    )

    workbook = load_workbook(summary.output_path)
    sheet = workbook.active
    headers = [cell.value for cell in sheet[1]]
    assert headers == ["sku", "image", "图片预览1", "图片预览2"]
    assert len(sheet._images) == 2
    assert summary.embedded_count == 2
