from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class PipelineOptions:
    input_csv: Path
    image_column: str
    output_xlsx: Path | None = None
    image_height: int = 100
    preview_column_name: str = "图片预览"
    # 1-based index in final worksheet; None appends to the end.
    preview_column_position: int | None = None
    max_images_per_row: int = 1
    timeout: float = 15.0


@dataclass(slots=True)
class RowImageInfo:
    row_number: int
    source_value: str
    image_urls: list[str]
    local_paths: list[Path]
    warnings: list[str] = field(default_factory=list)


@dataclass(slots=True)
class RunSummary:
    total_rows: int
    embedded_count: int
    empty_image_count: int
    failed_image_count: int
    output_path: Path
    logs: list[str] = field(default_factory=list)
