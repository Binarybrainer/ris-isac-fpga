"""Kiểm tra ghi chú đọc tài liệu T2.3 (đủ bài, đủ mục, trung thực về mức đọc)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIT = ROOT / "paper" / "literature"
NOTES = LIT / "reading_notes.md"
REF_JSON = LIT / "references_verified.json"
FULLTEXT = LIT / "fulltext"
NO_PDF_TAG = "**Chưa kiểm chứng trên máy lab:**"


def _entries(text: str) -> dict[str, str]:
    parts = re.split(r"(?m)^(?=### P\d{2} —)", text)
    out: dict[str, str] = {}
    for p in parts:
        m = re.match(r"### (P\d{2}) —", p)
        if m:
            out[m.group(1)] = p
    return out


def _pdf_pages(path: Path) -> int | None:
    if shutil.which("pdfinfo") is None:
        return None
    out = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True).stdout
    m = re.search(r"^Pages:\s+(\d+)", out, flags=re.M)
    return int(m.group(1)) if m else None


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
    assert "chưa đọc toàn văn PDF" in text or "chưa kiểm chứng" in text
    assert "metadata + abstract" in text
    assert "Không chép công thức không có trong abstract" in text
    assert "chưa xác minh toàn văn" in text
    assert "helicopter" not in text
    assert "TODO" not in text and "TBD" not in text


def test_T2_3_notes_have_no_fabricated_formula_claims_for_abstract_only() -> None:
    text = NOTES.read_text(encoding="utf-8")
    for phrase in ("không nêu công thức cụ thể trong abstract", "abstract không nêu công thức"):
        assert phrase in text


def test_T2_3_no_vague_reading_labels() -> None:
    text = NOTES.read_text(encoding="utf-8")
    for word in ("lướt", "chỉ lược", "lược đọc", "đọc có chọn lọc"):
        assert word not in text, f"Nhãn mơ hồ còn lại: {word}"


def test_T2_3_each_entry_has_one_reading_level_and_fulltext_citation() -> None:
    entries = _entries(NOTES.read_text(encoding="utf-8"))
    assert len(entries) == 50
    for pid, block in entries.items():
        assert block.count("- **Mức đọc:**") == 1, f"{pid}: cần đúng một dòng Mức đọc"
        if "chưa đọc toàn văn PDF" not in block:
            assert f"fulltext/{pid}.pdf" in block, f"{pid}: thiếu trích dẫn fulltext/{pid}.pdf"


def test_T2_3_cited_pdfs_exist_and_page_counts_match() -> None:
    entries = _entries(NOTES.read_text(encoding="utf-8"))
    for pid, block in entries.items():
        if "chưa đọc toàn văn PDF" in block:
            continue
        pdf = FULLTEXT / f"{pid}.pdf"
        assert pdf.exists(), f"{pid}: ghi toàn văn nhưng không có {pdf.name} trên máy này"
        m = re.search(r"\((\d+) trang", block)
        pages = _pdf_pages(pdf)
        if m and pages is not None:
            assert int(m.group(1)) == pages, f"{pid}: ghi {m.group(1)} trang, PDF có {pages}"


def test_T2_3_header_count_matches_entries() -> None:
    text = NOTES.read_text(encoding="utf-8")
    entries = _entries(text)
    assert len(entries) == 50
    assert "50/50 bài có PDF toàn văn" in text
    flagged = [pid for pid, b in entries.items() if NO_PDF_TAG in b]
    assert flagged == [], f"Mục còn nhãn chưa kiểm chứng: {flagged}"
    assert "**P19 đọc toàn bộ text layer trừ tài liệu tham khảo**" in text


def test_T2_3_no_review_or_process_wording_in_notes():
    text = (Path(__file__).resolve().parents[1] / "paper/literature/reading_notes.md").read_text(encoding="utf-8")
    for phrase in ["ghi chú cũ", "Đã sửa", "Lập luận cũ", "Đối chiếu bản cũ", "chấp nhận đọc", "xác nhận ghi chú", "đã sửa", "Việc còn lại"]:
        assert phrase not in text, phrase
