"""Kiểm tra trang positioning T2.5: số đếm khớp ma trận, không tự nhận đã duyệt."""

from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIT = ROOT / "paper" / "literature"
POS = LIT / "positioning.md"
MATRIX = LIT / "matrix.csv"


def test_T2_5_positioning_page_structure_and_required_scope() -> None:
    text = POS.read_text(encoding="utf-8")
    assert len(text.split()) >= 450
    assert "Bài của tôi khác gì" in text
    assert "G-1" in text and "G-4" in text
    assert "RQ1" in text and "RQ4" in text
    for limit in ("L1", "L2", "L3", "L4"):
        assert limit in text
    assert "Chờ thầy hướng dẫn/đồng nghiệp xem qua" in text
    assert "chưa có người duyệt" in text.lower()


def test_T2_5_counts_match_matrix_and_are_traceable() -> None:
    rows = list(csv.DictReader(MATRIX.open(encoding="utf-8")))
    ris_isac = [r for r in rows if r["category"] == "RIS + ISAC / sensing"]
    assert len(ris_isac) == 24
    assert all(r["hardware"] == "Không" for r in ris_isac)
    discrete = [r["ref_id"] for r in rows if re.search(r"rời rạc|1-bit|2-bit", r["ris_type"])]
    assert discrete == ["P05", "P08", "P12", "P13", "P33"]
    assert sum(1 for r in rows if r["hardware"] == "Có") == 15
    assert Counter(r["open_source"] for r in rows)["Không nêu trong abstract"] == 49
    text = POS.read_text(encoding="utf-8")
    for needle in ("24/50", "24/24", "5/50", "15 dòng", "49/50", "P33", "P47"):
        assert needle in text, f"Positioning thiếu số liệu {needle!r}"
