from __future__ import annotations

from pathlib import Path

from .csv_reader import list_csv_columns
from .models import PipelineOptions
from .pipeline import build_default_output_path


def suggest_output_path(input_csv: str) -> str:
    if not input_csv:
        return ""
    return str(build_default_output_path(Path(input_csv)))


def find_demo_csv_path(base_dir: str | Path | None = None) -> Path | None:
    if base_dir is None:
        repo_root = Path(__file__).resolve().parents[2]
    else:
        repo_root = Path(base_dir)

    candidates = [
        repo_root / "demo-output" / "sample_airtable_orders_local.csv",
        repo_root / "examples" / "sample_airtable_orders.csv",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def build_pipeline_options(
    input_csv: str,
    image_column: str,
    output_xlsx: str,
    image_height: int,
    preview_column_name: str = "图片预览",
    preview_column_position: int | None = None,
    timeout: float = 15.0,
) -> PipelineOptions:
    return PipelineOptions(
        input_csv=Path(input_csv),
        image_column=image_column,
        output_xlsx=Path(output_xlsx) if output_xlsx else None,
        image_height=image_height,
        preview_column_name=preview_column_name,
        preview_column_position=preview_column_position,
        timeout=timeout,
    )


def load_image_columns(input_csv: str) -> list[str]:
    return list_csv_columns(input_csv)

