"""Kiểm tra bản nháp related work T2.4 (độ dài 3–5 trang, trích dẫn hợp lệ)."""

from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIT = ROOT / "paper" / "literature"
DRAFT = LIT / "related_work_draft.md"
MATRIX = LIT / "matrix.csv"


def test_T2_4_draft_length_and_sections() -> None:
    text = DRAFT.read_text(encoding="utf-8")
    words = len(text.split())
    assert 1500 <= words <= 3500, f"Độ dài {words} từ không nằm trong khoảng 3–5 trang ước tính"
    for heading in ("## 1.", "## 2.", "## 3.", "## 4.", "## 5."):
        assert heading in text
    assert "bản nháp" in text.lower()
    assert "chưa đọc toàn văn" in text.lower()
    assert "Bảng tóm tắt: Bài của tôi khác gì?" in text
    tail = text[text.index("## 5.") :]
    assert "| Tiêu chí |" in tail
    assert "| --- | --- |" in tail
    assert "Đề tài mức A này" in tail


def test_T2_4_all_citations_exist_in_matrix_and_cover_wide_literature() -> None:
    text = DRAFT.read_text(encoding="utf-8")
    rows = list(csv.DictReader(MATRIX.open(encoding="utf-8")))
    known = {r["ref_id"] for r in rows}
    cited = set(re.findall(r"P\d{2}", text))
    assert cited <= known, f"Trích dẫn không có trong ma trận: {sorted(cited - known)}"
    assert len(cited) >= 35, f"Chỉ trích {len(cited)} bài; cần bao quát tài liệu"


def test_T2_4_draft_mentions_key_gaps_and_limitations() -> None:
    text = DRAFT.read_text(encoding="utf-8")
    for needle in (
        "OFDM",
        "CRB",
        "FPGA",
        "cycle counter",
        "bit-exact",
        "fixed-point",
        "OpenISAC",
        "L1–L4",
        "mã nguồn",
    ):
        assert needle in text, f"Thiếu nội dung {needle!r}"
