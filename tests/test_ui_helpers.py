from __future__ import annotations

import pandas as pd

from airtable_image_embedder.ui_helpers import (
    build_pipeline_options,
    find_demo_csv_path,
    load_image_columns,
    suggest_output_path,
)


def test_suggest_output_path_uses_expected_suffix(tmp_path) -> None:
    input_path = tmp_path / "orders.csv"
    assert suggest_output_path(str(input_path)).endswith("orders_带图.xlsx")


def test_build_pipeline_options_normalizes_paths(tmp_path) -> None:
    input_path = tmp_path / "orders.csv"
    options = build_pipeline_options(str(input_path), "image", "", 100)
    assert options.input_csv == input_path
    assert options.output_xlsx is None
    assert options.image_column == "image"


def test_build_pipeline_options_accepts_preview_position(tmp_path) -> None:
    input_path = tmp_path / "orders.csv"
    options = build_pipeline_options(
        str(input_path),
        "image",
        "",
        100,
        preview_column_position=1,
    )
    assert options.preview_column_position == 1


def test_load_image_columns_reads_headers_without_gui(tmp_path) -> None:
    csv_path = tmp_path / "orders.csv"
    pd.DataFrame([{"sku": "A1", "image": ""}]).to_csv(csv_path, index=False, encoding="utf-8")
    assert load_image_columns(str(csv_path)) == ["sku", "image"]


def test_find_demo_csv_path_prefers_generated_demo_output(tmp_path) -> None:
    demo_output = tmp_path / "demo-output"
    examples = tmp_path / "examples"
    demo_output.mkdir(parents=True)
    examples.mkdir(parents=True)
    generated = demo_output / "sample_airtable_orders_local.csv"
    fallback = examples / "sample_airtable_orders.csv"
    generated.write_text("a,b\n1,2\n", encoding="utf-8")
    fallback.write_text("a,b\n3,4\n", encoding="utf-8")

    found = find_demo_csv_path(tmp_path)
    assert found == generated


def test_find_demo_csv_path_falls_back_to_examples(tmp_path) -> None:
    examples = tmp_path / "examples"
    examples.mkdir(parents=True)
    fallback = examples / "sample_airtable_orders.csv"
    fallback.write_text("a,b\n3,4\n", encoding="utf-8")

    found = find_demo_csv_path(tmp_path)
    assert found == fallback

