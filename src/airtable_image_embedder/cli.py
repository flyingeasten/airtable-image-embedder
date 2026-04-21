from __future__ import annotations

from pathlib import Path

import typer

from .models import PipelineOptions
from .pipeline import run_embed_pipeline

app = typer.Typer(
    help="Convert Airtable CSV exports into Excel files with embedded image previews.",
    no_args_is_help=True,
)


@app.callback()
def root() -> None:
    """CLI entrypoint."""


@app.command()
def embed(
    input: Path = typer.Option(..., "--input", exists=True, file_okay=True, dir_okay=False),
    image_column: str = typer.Option(..., "--image-column"),
    output: Path | None = typer.Option(None, "--output"),
    image_height: int = typer.Option(100, "--image-height", min=20),
    preview_column_name: str = typer.Option("图片预览", "--preview-column-name"),
    preview_column_position: int | None = typer.Option(
        None,
        "--preview-column-position",
        min=1,
        help="1-based position of preview column in output sheet (default: append at end).",
    ),
    max_images_per_row: int = typer.Option(
        1,
        "--max-images-per-row",
        min=1,
        max=10,
        help="Maximum images to embed for each row.",
    ),
    timeout: float = typer.Option(15.0, "--timeout", min=1.0),
) -> None:
    options = PipelineOptions(
        input_csv=input,
        image_column=image_column,
        output_xlsx=output,
        image_height=image_height,
        preview_column_name=preview_column_name,
        preview_column_position=preview_column_position,
        max_images_per_row=max_images_per_row,
        timeout=timeout,
    )
    try:
        summary = run_embed_pipeline(options)
    except Exception as exc:
        typer.echo(f"[ERROR] {exc}")
        raise typer.Exit(code=1) from exc

    for line in summary.logs:
        typer.echo(line)


def main() -> None:
    app()
