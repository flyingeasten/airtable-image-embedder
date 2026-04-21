from __future__ import annotations

from pathlib import Path

from .csv_reader import read_csv_with_fallback, validate_image_column
from .excel_writer import write_workbook
from .image_fetcher import ImageFetcher
from .image_parser import extract_first_url
from .messages import format_summary, info, warn
from .models import PipelineOptions, RowImageInfo, RunSummary


def build_default_output_path(input_csv: str | Path) -> Path:
    csv_path = Path(input_csv)
    return csv_path.with_name(f"{csv_path.stem}_带图.xlsx")


def run_embed_pipeline(options: PipelineOptions) -> RunSummary:
    dataframe, encoding = read_csv_with_fallback(options.input_csv)
    validate_image_column(dataframe, options.image_column)

    logs: list[str] = [
        info(f"Loaded CSV with encoding: {encoding}"),
        info(f"Using image column: {options.image_column}"),
    ]

    fetcher = ImageFetcher(timeout=options.timeout)
    image_rows: list[RowImageInfo] = []
    embedded_count = 0
    empty_count = 0
    failed_count = 0

    try:
        for row_index, raw_value in enumerate(dataframe[options.image_column].tolist(), start=2):
            text_value = "" if raw_value is None else str(raw_value)
            image_url = extract_first_url(raw_value)
            if image_url is None:
                empty_count += 1
                image_rows.append(
                    RowImageInfo(
                        row_number=row_index,
                        source_value=text_value,
                        image_url=None,
                        local_path=None,
                    )
                )
                continue

            result = fetcher.download(image_url)
            if result.succeeded and result.path is not None:
                embedded_count += 1
                image_rows.append(
                    RowImageInfo(
                        row_number=row_index,
                        source_value=text_value,
                        image_url=image_url,
                        local_path=result.path,
                    )
                )
                continue

            failed_count += 1
            warning = warn(f"Row {row_index}: failed to download image from {image_url}")
            logs.append(warning)
            image_rows.append(
                RowImageInfo(
                    row_number=row_index,
                    source_value=text_value,
                    image_url=image_url,
                    local_path=None,
                    warning=result.error,
                )
            )

        output_path = options.output_xlsx or build_default_output_path(options.input_csv)
        written_path = write_workbook(
            dataframe=dataframe,
            image_rows=image_rows,
            output_path=output_path,
            preview_column_name=options.preview_column_name,
            image_height=options.image_height,
            preview_column_position=options.preview_column_position,
        )
    finally:
        fetcher.close()

    summary = RunSummary(
        total_rows=len(dataframe.index),
        embedded_count=embedded_count,
        empty_image_count=empty_count,
        failed_image_count=failed_count,
        output_path=written_path,
        logs=logs,
    )
    summary.logs.extend(format_summary(summary))
    return summary
