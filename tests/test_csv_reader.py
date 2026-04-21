from __future__ import annotations

import pandas as pd
import pytest

from airtable_image_embedder.csv_reader import read_csv_with_fallback, validate_image_column


@pytest.mark.parametrize(
    ("encoding", "expected_name"),
    [
        ("utf-8-sig", "测试"),
        ("utf-8", "plain"),
        ("gbk", "国标"),
    ],
)
def test_read_csv_with_fallback_supports_multiple_encodings(tmp_path, encoding: str, expected_name: str) -> None:
    csv_path = tmp_path / f"sample-{encoding}.csv"
    frame = pd.DataFrame([{"name": expected_name, "image": "shoe.jpg (https://example.com/a.jpg)"}])
    frame.to_csv(csv_path, index=False, encoding=encoding)

    dataframe, used_encoding = read_csv_with_fallback(csv_path)

    assert dataframe.iloc[0]["name"] == expected_name
    assert used_encoding == encoding


def test_validate_image_column_raises_clear_error() -> None:
    dataframe = pd.DataFrame([{"name": "sample"}])

    with pytest.raises(ValueError) as exc:
        validate_image_column(dataframe, "image")

    assert "Image column 'image' was not found" in str(exc.value)
