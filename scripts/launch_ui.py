from __future__ import annotations

import sys
from pathlib import Path


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    src_path = repo_root / "src"
    dep_path = Path(r"D:\Codex Project\tools\python-site")

    if dep_path.exists():
        sys.path.insert(0, str(dep_path))
    sys.path.insert(0, str(src_path))

    from airtable_image_embedder.ui import main as ui_main

    ui_main()


if __name__ == "__main__":
    main()

