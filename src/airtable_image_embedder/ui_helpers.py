from __future__ import annotations

from pathlib import Path

from .csv_reader import list_csv_columns
from .excel_writer import build_preview_headers, resolve_preview_column_index
from .models import PipelineOptions
from .pipeline import build_default_output_path

POSITION_APPEND = "末尾（默认）"
POSITION_FIRST = "最前（第1列）"
POSITION_AFTER_IMAGE = "在图片列后"
POSITION_CUSTOM = "自定义列号"
POSITION_MODE_VALUES = [
    POSITION_APPEND,
    POSITION_FIRST,
    POSITION_AFTER_IMAGE,
    POSITION_CUSTOM,
]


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
    max_images_per_row: int = 1,
    timeout: float = 15.0,
) -> PipelineOptions:
    return PipelineOptions(
        input_csv=Path(input_csv),
        image_column=image_column,
        output_xlsx=Path(output_xlsx) if output_xlsx else None,
        image_height=image_height,
        preview_column_name=preview_column_name,
        preview_column_position=preview_column_position,
        max_images_per_row=max_images_per_row,
        timeout=timeout,
    )


def load_image_columns(input_csv: str) -> list[str]:
    return list_csv_columns(input_csv)


def parse_preview_position(
    mode: str,
    current_columns: list[str],
    image_column: str,
    custom_value: str,
) -> int | None:
    normalized_mode = mode.strip()
    if normalized_mode == POSITION_APPEND:
        return None
    if normalized_mode == POSITION_FIRST:
        return 1
    if normalized_mode == POSITION_AFTER_IMAGE:
        if not image_column:
            raise ValueError("请先选择 Image Column。")
        if image_column not in current_columns:
            raise ValueError("当前 Image Column 不在已加载列中，请先点 Reload Columns。")
        return current_columns.index(image_column) + 2
    if normalized_mode == POSITION_CUSTOM:
        raw_value = custom_value.strip()
        if not raw_value:
            raise ValueError("请输入自定义列号。")
        try:
            parsed = int(raw_value)
        except ValueError as exc:
            raise ValueError("自定义列号必须是整数。") from exc
        if parsed < 1:
            raise ValueError("自定义列号必须大于或等于 1。")
        return parsed
    return None


def describe_preview_layout(
    current_columns: list[str],
    image_column: str,
    preview_column_name: str,
    max_images_per_row: int,
    preview_column_position: int | None,
) -> str:
    safe_count = max(1, max_images_per_row)
    safe_name = (preview_column_name or "图片预览").strip() or "图片预览"
    preview_headers = build_preview_headers(safe_name, safe_count)

    if current_columns:
        start_index = resolve_preview_column_index(len(current_columns), preview_column_position)
        end_index = start_index + safe_count - 1
        header_text = "、".join(preview_headers)

        if safe_count == 1:
            position_text = f"会生成列 {header_text}，放在第 {start_index} 列"
        else:
            position_text = f"会生成列 {header_text}，放在第 {start_index} 到第 {end_index} 列"

        if preview_column_position is None:
            return f"预计效果：{position_text}（追加到最后）。"
        if preview_column_position == 1:
            return f"预计效果：{position_text}（放在最前面）。"
        if image_column and image_column in current_columns and preview_column_position == current_columns.index(image_column) + 2:
            return f"预计效果：{position_text}（紧跟 {image_column} 后面）。"
        return f"预计效果：{position_text}。"

    range_text = preview_headers[0] if safe_count == 1 else f"{preview_headers[0]} ~ {preview_headers[-1]}"
    return f"预计效果：会生成 {range_text}，加载列名后会显示准确插入位置。"
