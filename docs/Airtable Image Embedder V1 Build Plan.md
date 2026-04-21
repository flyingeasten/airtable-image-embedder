# Airtable Image Embedder V1 Build Plan

## Summary

Build a Python 3.14 project from scratch that converts an Airtable-exported CSV into an `.xlsx` file with one embedded preview image per row. V1 will ship `Core + CLI + Tkinter UI` in the same pass, with a shared pipeline so Agent, CLI, and UI all call the same application logic.

Default project style will be modern Python packaging with `pyproject.toml`, plus an `AGENT.md` that explains architecture, commands, conventions, and how future subagents should divide work.

## Implementation Changes

### Project foundation
- Create `src/airtable_image_embedder/` package layout instead of the draft `app/` layout, to match `pyproject.toml` packaging and console entry points.
- Add `pyproject.toml` with dependencies: `pandas`, `openpyxl`, `httpx`, `pillow`, `typer`, and optional dev dependency for tests such as `pytest`.
- Add `README.md` with install/run examples for CLI and UI.
- Add `AGENT.md` with:
  - project goal and current V1 scope
  - module map and ownership boundaries
  - recommended implementation order
  - run/test commands
  - coding conventions and extension notes

### Core modules
- `models.py`: define dataclasses for pipeline options and run summary.
- `csv_reader.py`: load CSV with fallback encodings in order `utf-8-sig`, `utf-8`, `gbk`; validate headers; return a DataFrame.
- `image_parser.py`: extract the first URL from Airtable-style cell content like `filename.jpg (https://...)`; treat empty/invalid values as no-image.
- `image_fetcher.py`: download images with `httpx`, timeout control, per-run URL cache, and temp-file management; do not fail the whole run on single-image errors.
- `excel_writer.py`: write original CSV columns plus a new preview column, insert images via `openpyxl`, scale by target height while preserving aspect ratio, and set matching row heights / preview column width.
- `pipeline.py`: orchestrate CSV read -> URL parse -> cached fetch -> Excel write -> summary stats; expose one stable function returning total rows, embedded count, empty count, failed count, and output path.

### Public interfaces
- CLI command:
  - `aie embed --input <csv> --image-column <name> [--output <xlsx>] [--image-height 100] [--preview-column-name 图片预览] [--timeout 15]`
- UI:
  - Tkinter desktop app with file picker, image-column dropdown populated from CSV headers, output path picker, image-height input, run button, and read-only log area.
- Console/UI behavior:
  - column missing is a hard error before processing
  - per-row image issues are warnings, not fatal
  - default output path is source filename plus `_带图.xlsx`

### Logging and error behavior
- Centralize human-readable status messages so CLI and UI can share them.
- Report:
  - total rows
  - successful embeds
  - empty image cells
  - download failures
  - output file path
- Keep per-row failures non-blocking; only input-file / schema / Excel-write failures should stop the run.

### Suggested subtask split for implementation
- Subtask 1: project bootstrap, packaging, models, README, AGENT
- Subtask 2: CSV parsing, Airtable URL extraction, downloader cache/error handling
- Subtask 3: Excel generation, image scaling, summary output
- Subtask 4: Typer CLI and Tkinter UI wiring
- Subtask 5: tests and sample fixtures

## Test Plan

- CSV reading succeeds for `utf-8-sig`, `utf-8`, and `gbk`.
- Missing `--image-column` header fails fast with a clear message.
- URL extraction works for:
  - normal Airtable cell text
  - empty cells
  - malformed text
  - cells containing more than one candidate image string, where only the first URL is used
- Duplicate URLs are downloaded once per run and reused.
- Failed downloads increment failure count and do not abort workbook generation.
- Generated workbook preserves original CSV columns, adds preview column, and embeds images in the correct row.
- CLI command works end to end on a small sample CSV.
- UI can load a CSV, populate columns, trigger the pipeline, and show final status.
- Smoke test on a CSV with mixed valid, empty, and broken image rows.

## Assumptions

- Repository is currently empty except for the two planning docs, so all code and structure will be created fresh.
- V1 targets local desktop usage on Windows with Python 3.14.3.
- Tkinter is acceptable for the first UI and does not need theming or installer packaging yet.
- Network access is available at runtime for image download, but the application must still produce Excel when some URLs fail.
- V1 supports one image source column and embeds only the first parsed image per row.