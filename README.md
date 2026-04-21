# Airtable Image Embedder

Convert an Airtable-exported CSV into an Excel workbook with one embedded preview image per row.

## Features

- Preserves all original CSV columns
- Adds a configurable preview column
- Extracts the first Airtable-style image URL from each row
- Downloads images with per-run URL caching
- Stores runtime cache outside the project root by default
- Generates an `.xlsx` file usable from CLI, UI, or automation

## Requirements

- Python 3.14+

## Install

```powershell
python -m pip install -e .[dev]
```

## CLI Usage

```powershell
aie embed --input "Order基础资料.csv" --image-column "鞋图 (from Style)"
```

Optional flags:

- `--output "Order基础资料_带图.xlsx"`
- `--image-height 120`
- `--max-images-per-row 3` (最多提取并嵌入前 3 张图，按预览列横向展开)
- `--preview-column-name "图片预览"`
- `--preview-column-position 1` (1-based index, blank/default means append at end)
- `--timeout 20`

## Real Sample CSV

- Sample file: `examples/sample_airtable_orders.csv`
- Includes valid URLs, one empty image row, and one broken URL row

## One-Click Demo

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\one_click_demo.ps1
```

Demo output path: `demo-output/sample_airtable_orders_with_images.xlsx`
Generated demo CSV: `demo-output/sample_airtable_orders_local.csv`

Note: the one-click demo starts a local image server and generates local demo assets, so it works even if public internet access is restricted.

## UI Usage

```powershell
aie-ui
```

The polished UI includes a clearer layout, fixed action bar (so the run button stays visible), status label, progress bar, improved logs, a new field to control preview-column position, max-images-per-row setting, and a `Load Demo CSV` shortcut button.

## Build EXE

For Windows distribution, this project can be packaged into a single-file desktop executable with PyInstaller.

Install build dependency:

```powershell
python -m pip install -e .[dev]
```

Build command:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_exe.ps1
```

Or double-click:

```text
scripts\build_exe.bat
```

Build output:

```text
dist\AirtableImageEmbedder.exe
```

## Build Installer

This project also supports a lightweight Windows installer based on `IExpress` (built into Windows).

Build command:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_installer.ps1
```

Or double-click:

```text
scripts\build_installer.bat
```

Installer output:

```text
dist\AirtableImageEmbedder-Setup-0.1.0.exe
```

Installer behavior:

- Installs to `%LOCALAPPDATA%\Programs\AirtableImageEmbedder`
- Creates Desktop and Start Menu shortcuts
- Adds an uninstall entry for the current user

## Runtime Cache

- Default runtime cache path on Windows: `%LOCALAPPDATA%\AirtableImageEmbedder\runtime`
- If `%LOCALAPPDATA%` is unavailable, the app falls back to `%APPDATA%\AirtableImageEmbedder\runtime`
- You can override the location with environment variable `AIE_RUNTIME_DIR`
- Each run uses its own temp subfolder and cleans it up automatically after generation

## Development

```powershell
python -m compileall src
python -m pytest --basetemp .\pytest-local
```

## Project Layout

```text
src/airtable_image_embedder/
  cli.py
  csv_reader.py
  excel_writer.py
  image_fetcher.py
  image_parser.py
  messages.py
  models.py
  pipeline.py
  ui.py
  ui_helpers.py
tests/
```
