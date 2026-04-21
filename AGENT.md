# AGENT.md

## Goal

Build and extend a local Python tool that converts Airtable CSV exports into Excel workbooks with embedded image previews.

## Current V1 Scope

- One input CSV
- One configured image column
- First image URL only
- Shared core pipeline for CLI and Tkinter UI
- Local `.xlsx` output with row-level failure tolerance

## Architecture

- `csv_reader.py`: CSV loading, encoding fallback, header validation
- `image_parser.py`: parse Airtable-style image URL text
- `image_fetcher.py`: download and cache image files for one run
- `excel_writer.py`: build workbook and embed scaled images
- `pipeline.py`: orchestration and summary reporting
- `cli.py`: Typer command surface
- `ui.py` and `ui_helpers.py`: Tkinter UI and testable helpers

## Ownership Boundaries For Parallel Work

- Core logic changes: `src/airtable_image_embedder/*.py`
- Docs and packaging: `README.md`, `AGENT.md`, `pyproject.toml`
- Tests only: `tests/`
- When multiple agents work in parallel, assign disjoint file sets and do not revert unrelated edits.

## Recommended Implementation Order

1. Models and pipeline contract
2. CSV parsing and URL extraction
3. Download cache and Excel writer
4. CLI and UI integration
5. Tests and docs

## Commands

```powershell
python -m pip install -e .[dev]
python -m compileall src
pytest
aie embed --input "Order基础资料.csv" --image-column "鞋图 (from Style)"
aie-ui
```

## Conventions

- Prefer ASCII in code unless user-facing text is already Chinese
- Keep CLI and UI thin; shared behavior belongs in `pipeline.py`
- Row-level image issues should warn, not abort the whole run
- Tests should avoid real network calls and use monkeypatch/fakes

## Extension Notes

- Multi-image layout is intentionally out of V1
- Airtable API sync and write-back are out of scope for now
- If adding new frontends, reuse `PipelineOptions` and `run_embed_pipeline`
