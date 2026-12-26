"""Kiểm tra ghi chú đọc tài liệu T2.3 (đủ bài, đủ mục, trung thực về mức đọc)."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIT = ROOT / "paper" / "literature"
NOTES = LIT / "reading_notes.md"
REF_JSON = LIT / "references_verified.json"


def test_T2_3_notes_cover_all_papers_with_required_fields() -> None:
    text = NOTES.read_text(encoding="utf-8")
    refs = json.loads(REF_JSON.read_text(encoding="utf-8"))["papers"]
    ids = re.findall(r"^### (P\d{2}) —", text, flags=re.M)
    assert len(ids) == 50
    assert len(set(ids)) == 50
    assert set(ids) == {r["ref_id"] for r in refs}
    for ref in refs:
        assert f"`{ref['doi']}`" in text, f"Thiếu DOI {ref['ref_id']}"
    assert text.count("- **Giả thiết:**") >= 50
    assert text.count("- **Công thức/ý chính (abstract):**") + text.count("- **Công thức/ý chính:**") >= 50
    assert text.count("- **Hạn chế") >= 50
    assert text.count("- **Khoảng trống:**") >= 50


def test_T2_3_notes_are_honest_about_abstract_only_reading() -> None:
    text = NOTES.read_text(encoding="utf-8")
    assert "chưa đọc toàn văn PDF" in text
    assert "metadata + abstract" in text
    assert "Không chép công thức không có trong abstract" in text
    assert "chưa xác minh toàn văn" in text
    # Không để lại từ nháp không liên quan nhập nhầm.
    assert "helicopter" not in text
    assert "TODO" not in text and "TBD" not in text


def test_T2_3_notes_have_no_fabricated_formula_claims_for_abstract_only() -> None:
    text = NOTES.read_text(encoding="utf-8")
    # Các bài không nêu công thức trong abstract phải nói rõ thay vì bịa công thức.
    for phrase in ("không nêu công thức cụ thể trong abstract", "abstract không nêu công thức"):
        assert phrase in text


def _entries(text: str) -> dict[str, str]:
    parts = re.split(r"(?m)^(?=### P\d{2} —)", text)
    out: dict[str, str] = {}
    for p in parts:
        m = re.match(r"### (P\d{2}) —", p)
        if m:
            out[m.group(1)] = p
    return out


def test_T2_3_each_entry_has_one_reading_level_and_fulltext_citation() -> None:
    entries = _entries(NOTES.read_text(encoding="utf-8"))
    assert len(entries) == 50
    for pid, block in entries.items():
        assert block.count("- **Mức đọc:**") == 1, f"{pid}: cần đúng một dòng Mức đọc"
        if "chưa đọc toàn văn PDF" not in block:
            assert f"fulltext/{pid}.pdf" in block, f"{pid}: thiếu trích dẫn fulltext/{pid}.pdf"


def test_T2_3_header_count_matches_entries() -> None:
    text = NOTES.read_text(encoding="utf-8")
    entries = _entries(text)
    assert "50/50 bài đã được **đọc toàn văn PDF**" in text
    assert len(entries) == 50
