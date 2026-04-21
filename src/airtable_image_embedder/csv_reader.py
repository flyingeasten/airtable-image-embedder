from __future__ import annotations

from pathlib import Path

import pandas as pd

CSV_ENCODINGS = ("utf-8-sig", "utf-8", "gbk")
BOM_UTF8 = b"\xef\xbb\xbf"


def read_csv_with_fallback(path: str | Path) -> tuple[pd.DataFrame, str]:
    csv_path = Path(path)
    header = csv_path.read_bytes()[:3]
    encodings = CSV_ENCODINGS if header.startswith(BOM_UTF8) else ("utf-8", "utf-8-sig", "gbk")
    last_error: UnicodeDecodeError | None = None
    for encoding in encodings:
        try:
            dataframe = pd.read_csv(
                csv_path,
                encoding=encoding,
                dtype=str,
                keep_default_na=False,
            )
            return dataframe, encoding
        except UnicodeDecodeError as exc:
            last_error = exc

    if last_error is not None:
        raise ValueError(
            f"Unable to decode CSV '{csv_path}' with supported encodings: {', '.join(encodings)}."
        ) from last_error
    raise ValueError(f"Unable to read CSV '{csv_path}'.")


def list_csv_columns(path: str | Path) -> list[str]:
    dataframe, _ = read_csv_with_fallback(path)
    return [str(column) for column in dataframe.columns]


def validate_image_column(dataframe: pd.DataFrame, image_column: str) -> None:
    if image_column not in dataframe.columns:
        available = ", ".join(str(column) for column in dataframe.columns)
        raise ValueError(
            f"Image column '{image_column}' was not found. Available columns: {available}"
        )
