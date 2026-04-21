from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from airtable_image_embedder.excel_writer import write_workbook
from airtable_image_embedder.models import RowImageInfo


def test_write_workbook_preserves_rows_and_embeds_preview_image(
    tmp_path: Path,
    write_png,
) -> None:
    dataframe = pd.DataFrame(
        [
            {"name": "alpha", "image": "one"},
            {"name": "beta", "image": ""},
        ]
    )
    image_path = write_png(tmp_path / "preview.png")
    output_path = tmp_path / "output.xlsx"

    written = write_workbook(
        dataframe=dataframe,
        image_rows=[
            RowImageInfo(
                row_number=2,
                source_value="one",
                image_urls=["https://example.com/one.png"],
                local_paths=[image_path],
            ),
            RowImageInfo(
                row_number=3,
                source_value="",
                image_urls=[],
                local_paths=[],
            ),
        ],
        output_path=output_path,
        preview_column_name="Preview",
        image_height=100,
    )

    assert written == output_path
    workbook = load_workbook(output_path)
    sheet = workbook.active

    assert [cell.value for cell in sheet[1]] == ["name", "image", "Preview"]
    assert sheet["A2"].value == "alpha"
    assert sheet["B3"].value in ("", None)
    assert len(sheet._images) == 1
    assert sheet.row_dimensions[2].height == 75.0
    assert sheet.column_dimensions["C"].width >= 18
