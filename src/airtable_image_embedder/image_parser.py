from __future__ import annotations

import re

AIRTABLE_URL_PATTERN = re.compile(r"\((https?://[^)\s]+)\)")
FALLBACK_URL_PATTERN = re.compile(r"(https?://\S+)")


def extract_first_url(cell_value: object) -> str | None:
    urls = extract_urls(cell_value, limit=1)
    return urls[0] if urls else None


def extract_urls(cell_value: object, limit: int | None = None) -> list[str]:
    if cell_value is None:
        return []

    text = str(cell_value).strip()
    if not text or text.lower() == "nan":
        return []

    urls = [match.group(1) for match in AIRTABLE_URL_PATTERN.finditer(text)]
    if not urls:
        urls = [match.group(1).rstrip("),]") for match in FALLBACK_URL_PATTERN.finditer(text)]

    deduped: list[str] = []
    seen: set[str] = set()
    for url in urls:
        if url in seen:
            continue
        seen.add(url)
        deduped.append(url)
        if limit is not None and len(deduped) >= limit:
            break
    return deduped
