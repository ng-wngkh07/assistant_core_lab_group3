"""Lab 8 Part H1: edge-case tests for `format_sources` in `ui/logic.py`."""

from __future__ import annotations

import pytest

from ui.logic import format_sources


def test_format_sources_empty_and_blank_entries():
    """Rỗng: empty list, empty dicts, and whitespace-only id/title must return '' without crashing."""
    assert format_sources([]) == ""
    assert format_sources([{}]) == ""
    assert format_sources([{"id": "", "title": ""}, {"id": "   ", "title": "   "}]) == ""
    assert format_sources([{}, {"id": "S26#1", "title": "1 Library borrowing"}]) == (
        "Sources: S26#1 — 1 Library borrowing"
    )


def test_format_sources_zero_values():
    """Số 0: numeric 0 as an id/title must not be dropped as falsy, while bare 0 / [0] must not crash."""
    assert format_sources([{"id": 0, "title": "0"}]) == "Sources: 0 — 0"
    assert format_sources(0) == ""  # type: ignore[arg-type]
    assert format_sources([0]) == ""  # type: ignore[list-item]


def test_format_sources_very_large_input():
    """Số rất lớn: huge integer ID and large source list (1,000 items) format cleanly."""
    huge_id = 10**18
    assert format_sources([{"id": huge_id, "title": "Large ID"}]) == f"Sources: {huge_id} — Large ID"

    many = [{"id": f"H26#{i}", "title": f"Section {i}"} for i in range(1000)]
    out = format_sources(many)
    assert out.startswith("Sources: H26#0 — Section 0; ")
    assert out.endswith("H26#999 — Section 999")


def test_format_sources_vietnamese_diacritics():
    """Tiếng Việt có dấu: UTF-8 diacritics in id and title must be preserved intact."""
    sources = [
        {"id": "QĐ26#5.3", "title": "Quy định đăng ký khóa luận tốt nghiệp — Đủ 120 tín chỉ"},
        {"id": "HP26#1", "title": "Học phí 18 tín chỉ và 2 môn học lại"},
    ]
    assert format_sources(sources) == (
        "Sources: QĐ26#5.3 — Quy định đăng ký khóa luận tốt nghiệp — Đủ 120 tín chỉ; "
        "HP26#1 — Học phí 18 tín chỉ và 2 môn học lại"
    )


@pytest.mark.parametrize("bad_container", [None, 123, "H26#5.3", {"id": "H26#5.3", "title": "Dict"}])
def test_format_sources_wrong_container_type(bad_container):
    """Sai kiểu (container): non-list inputs must return '' instead of raising TypeError/KeyError."""
    assert format_sources(bad_container) == ""


def test_format_sources_wrong_item_type_and_missing_keys():
    """Sai kiểu (phần tử / thiếu key): malformed entries must be skipped safely."""
    assert format_sources(["not-a-dict", None, 42]) == ""  # type: ignore[list-item]
    assert format_sources([{"id": "H26#5.3"}, {"title": "Missing ID"}, {"id": None, "title": None}]) == ""
    assert (
        format_sources([{"id": "H26#5.3"}, {"id": "S26#3", "title": "3 Student card replacement"}])
        == "Sources: S26#3 — 3 Student card replacement"
    )


def test_format_sources_strips_surrounding_whitespace():
    """Biên khoảng trắng: surrounding whitespace on valid id/title is stripped cleanly."""
    assert (
        format_sources([{"id": " H26#5.3 ", "title": " 5.3 Thesis registration "}])
        == "Sources: H26#5.3 — 5.3 Thesis registration"
    )
