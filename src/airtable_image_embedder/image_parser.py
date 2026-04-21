from __future__ import annotations

import re

AIRTABLE_URL_PATTERN = re.compile(r"\((https?://[^)\s]+)\)")
FALLBACK_URL_PATTERN = re.compile(r"(https?://\S+)")


def extract_first_url(cell_value: object) -> str | None:
    if cell_value is None:
        return None

    text = str(cell_value).strip()
    if not text or text.lower() == "nan":
        return None

    match = AIRTABLE_URL_PATTERN.search(text)
    if match:
        return match.group(1)

    match = FALLBACK_URL_PATTERN.search(text)
    if match:
        return match.group(1).rstrip("),]")

    return None

