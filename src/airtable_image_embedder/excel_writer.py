from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

import pandas as pd
from openpyxl import Workbook
from openpyxl.drawing.image import Image as ExcelImage
from openpyxl.utils import get_column_letter
from PIL import Image as PILImage

from .models import RowImageInfo


def write_workbook(
    dataframe: pd.DataFrame,
    image_rows: Iterable[RowImageInfo],
    output_path: str | Path,
    preview_column_name: str,
    image_height: int,
    preview_column_position: int | None = None,
    max_images_per_row: int = 1,
) -> Path:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Sheet1"

    headers = [str(column) for column in dataframe.columns]
    preview_column_index = resolve_preview_column_index(
        len(headers),
        preview_column_position,
    )
    preview_headers = build_preview_headers(preview_column_name, max_images_per_row)
    for offset, header in enumerate(preview_headers):
        headers.insert(preview_column_index - 1 + offset, header)
    sheet.append(headers)
    for offset in range(max_images_per_row):
        preview_letter = get_column_letter(preview_column_index + offset)
        sheet.column_dimensions[preview_letter].width = max(18, round(image_height / 7))

    for excel_row_number, (row_values, image_info) in enumerate(
        zip(dataframe.itertuples(index=False, name=None), image_rows, strict=True),
        start=2,
    ):
        normalized_values = ["" if value is None else str(value) for value in row_values]
        for offset in range(max_images_per_row):
            normalized_values.insert(preview_column_index - 1 + offset, "")
        sheet.append(normalized_values)

        if not image_info.local_paths:
            continue

        for image_offset, path in enumerate(image_info.local_paths[:max_images_per_row]):
            preview_letter = get_column_letter(preview_column_index + image_offset)
            image = ExcelImage(path)
            width_px, height_px = _image_dimensions(path)
            scale = image_height / height_px if height_px else 1
            image.height = image_height
            image.width = max(1, math.floor(width_px * scale))
            image.anchor = f"{preview_letter}{excel_row_number}"
            sheet.add_image(image)
        sheet.row_dimensions[excel_row_number].height = image_height * 0.75

    workbook.save(output_path)
    return Path(output_path)


def _image_dimensions(path: Path) -> tuple[int, int]:
    with PILImage.open(path) as image:
        return image.size


def resolve_preview_column_index(total_source_columns: int, requested: int | None) -> int:
    max_position = total_source_columns + 1
    if requested is None:
        return max_position
    if requested < 1 or requested > max_position:
        raise ValueError(
            f"Preview column position must be between 1 and {max_position}, got {requested}."
        )
    return requested


def build_preview_headers(base_name: str, count: int) -> list[str]:
    if count <= 1:
        return [base_name]
    return [f"{base_name}{index}" for index in range(1, count + 1)]
