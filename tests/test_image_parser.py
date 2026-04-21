from __future__ import annotations

from airtable_image_embedder.image_parser import extract_first_url, extract_urls


def test_extract_first_url_from_airtable_style_cell() -> None:
    assert extract_first_url("shoe.jpg (https://example.com/shoe.jpg)") == "https://example.com/shoe.jpg"


def test_extract_first_url_returns_none_for_empty_or_malformed_values() -> None:
    assert extract_first_url("") is None
    assert extract_first_url(None) is None
    assert extract_first_url("shoe.jpg without link") is None


def test_extract_first_url_uses_first_match_when_multiple_urls_exist() -> None:
    cell = "a.jpg (https://example.com/1.jpg), b.jpg (https://example.com/2.jpg)"
    assert extract_first_url(cell) == "https://example.com/1.jpg"


def test_extract_urls_returns_multiple_urls_with_limit() -> None:
    cell = "a.jpg (https://example.com/1.jpg), b.jpg (https://example.com/2.jpg), c.jpg (https://example.com/3.jpg)"
    assert extract_urls(cell, limit=2) == ["https://example.com/1.jpg", "https://example.com/2.jpg"]
