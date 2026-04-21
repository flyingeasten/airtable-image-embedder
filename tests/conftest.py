from __future__ import annotations

import sys
from pathlib import Path

import pytest
from PIL import Image as PILImage


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"

if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))


@pytest.fixture
def sample_png_bytes() -> bytes:
    image_path = PROJECT_ROOT / ".pytest_tmp_fixture.png"
    PILImage.new("RGB", (24, 24), color="green").save(image_path)
    try:
        return image_path.read_bytes()
    finally:
        if image_path.exists():
            image_path.unlink()


@pytest.fixture
def write_png():
    def _write_png(path: Path, color: str = "green") -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        PILImage.new("RGB", (24, 24), color=color).save(path)
        return path

    return _write_png
