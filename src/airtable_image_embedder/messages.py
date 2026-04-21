from __future__ import annotations

from pathlib import Path

from .models import RunSummary


def info(message: str) -> str:
    return f"[OK] {message}"


def warn(message: str) -> str:
    return f"[WARN] {message}"


def error(message: str) -> str:
    return f"[ERROR] {message}"


def format_output_path(path: Path) -> str:
    return info(f"Output written to: {path}")


def format_summary(summary: RunSummary) -> list[str]:
    return [
        info(f"Total rows: {summary.total_rows}"),
        info(f"Images embedded: {summary.embedded_count}"),
        info(f"Empty image cells: {summary.empty_image_count}"),
        info(f"Image failures: {summary.failed_image_count}"),
        format_output_path(summary.output_path),
    ]

