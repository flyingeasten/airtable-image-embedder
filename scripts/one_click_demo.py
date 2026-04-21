from __future__ import annotations

import csv
import functools
import http.server
import os
import socketserver
import sys
import threading
from pathlib import Path


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    src_path = repo_root / "src"
    if str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))

    try:
        from airtable_image_embedder.image_fetcher import resolve_runtime_root
        from airtable_image_embedder.models import PipelineOptions
        from airtable_image_embedder.pipeline import run_embed_pipeline
    except ModuleNotFoundError as exc:
        print(f"[ERROR] Missing dependency: {exc}")
        print("[INFO] Run: python -m pip install -e .[dev]")
        return 2

    output_dir = repo_root / "demo-output"
    output_dir.mkdir(parents=True, exist_ok=True)
    demo_runtime_dir = resolve_runtime_root() / "demo"
    demo_runtime_dir.mkdir(parents=True, exist_ok=True)
    os.environ["AIE_RUNTIME_DIR"] = str(demo_runtime_dir)
    assets_dir = output_dir / "demo-assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    demo_csv = output_dir / "sample_airtable_orders_local.csv"
    output_xlsx = output_dir / "sample_airtable_orders_with_images.xlsx"

    try:
        from PIL import Image, ImageDraw
    except ModuleNotFoundError as exc:
        print(f"[ERROR] Missing dependency: {exc}")
        print("[INFO] Run: python -m pip install -e .[dev]")
        return 2

    for index, color in enumerate(("royalblue", "seagreen", "tomato"), start=1):
        image = Image.new("RGB", (640, 400), color=color)
        draw = ImageDraw.Draw(image)
        draw.text((20, 20), f"Demo Shoe {index}", fill="white")
        image.save(assets_dir / f"shoe-{index}.png")

    httpd: socketserver.TCPServer | None = None
    try:
        # Serve generated images locally so the demo is independent from public internet.
        handler = functools.partial(QuietHandler, directory=str(assets_dir))
        httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
        port = httpd.server_address[1]
        server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        server_thread.start()

        with demo_csv.open("w", newline="", encoding="utf-8") as file_obj:
            writer = csv.writer(file_obj)
            writer.writerow(
                ["Order ID", "Style Code", "Color", "Size Run", "Shoe Image (from Style)", "Qty"]
            )
            writer.writerow(
                [
                    "PO-2001",
                    "ST-Demo-01",
                    "Blue",
                    "39/40/41",
                    f"shoe-1.png (http://127.0.0.1:{port}/shoe-1.png)",
                    "120",
                ]
            )
            writer.writerow(
                [
                    "PO-2002",
                    "ST-Demo-02",
                    "Green",
                    "40/41/42",
                    f"shoe-2.png (http://127.0.0.1:{port}/shoe-2.png)",
                    "90",
                ]
            )
            writer.writerow(
                [
                    "PO-2003",
                    "ST-Demo-03",
                    "Red",
                    "41/42/43",
                    f"shoe-3.png (http://127.0.0.1:{port}/shoe-3.png)",
                    "75",
                ]
            )
            writer.writerow(["PO-2004", "ST-Demo-04", "Gray", "41/42/43", "", "50"])

        options = PipelineOptions(
            input_csv=demo_csv,
            image_column="Shoe Image (from Style)",
            output_xlsx=output_xlsx,
            image_height=110,
            preview_column_name="Image Preview",
            timeout=20.0,
        )

        print("[INFO] Running one-click demo...")
        summary = run_embed_pipeline(options)
        for line in summary.logs:
            print(line)
        if output_xlsx.exists():
            print(f"[OK] Demo output generated: {output_xlsx}")
            print(f"[OK] Demo CSV generated: {demo_csv}")
            return 0

        print("[ERROR] Demo finished but output file was not found.")
        return 1
    finally:
        if httpd is not None:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
