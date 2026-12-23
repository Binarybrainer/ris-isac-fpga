"""Kiểm tra ma trận so sánh tài liệu T2.1 (50 bài, cột bắt buộc, khớp metadata)."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIT = ROOT / "paper" / "literature"
MATRIX = LIT / "matrix.csv"
REF_JSON = LIT / "references_verified.json"

REQUIRED_COLUMNS = [
    "ref_id",
    "category",
    "title",
    "year",
    "venue",
    "doi",
    "work_type",
    "channel_model",
    "ris_type",
    "waveform",
    "algorithm",
    "metrics",
    "hardware",
    "hardware_detail",
    "open_source",
    "evidence_level",
]


def load_matrix() -> list[dict[str, str]]:
    with MATRIX.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return rows


def test_T2_1_matrix_has_at_least_40_rows_and_required_columns() -> None:
    rows = load_matrix()
    assert len(rows) >= 40, f"Chỉ có {len(rows)} dòng, yêu cầu tối thiểu 40"
    with MATRIX.open(encoding="utf-8", newline="") as handle:
        header = next(csv.reader(handle))
    assert header == REQUIRED_COLUMNS
    for row in rows:
        for column in REQUIRED_COLUMNS:
            assert row[column].strip(), f"{row['ref_id']} thiếu cột {column}"
        assert row["evidence_level"] == "metadata + abstract (OpenAlex), DOI verified"
        assert any(
            keyword in row["work_type"]
            for keyword in ("Lý thuyết", "Mô phỏng", "Prototype", "Khảo sát", "Đo", "Mô hình")
        ), f"work_type không hợp lệ: {row['work_type']}"


def test_T2_1_matrix_ids_dois_titles_match_verified_references() -> None:
    rows = load_matrix()
    refs = {r["ref_id"]: r for r in json.loads(REF_JSON.read_text(encoding="utf-8"))["papers"]}
    ids = [r["ref_id"] for r in rows]
    assert len(ids) == len(set(ids)) == 50
    assert set(ids) == set(refs)
    dois = [r["doi"].lower() for r in rows]
    assert len(dois) == len(set(dois))
    for row in rows:
        ref = refs[row["ref_id"]]
        assert row["title"] == ref["title"]
        assert row["year"] == str(ref["year"])
        assert row["venue"] == ref["venue"]
        assert row["doi"] == ref["doi"]
        assert row["doi"].startswith("10.")


def test_T2_1_matrix_covers_required_comparison_dimensions() -> None:
    rows = load_matrix()
    categories = Counter(r["category"] for r in rows)
    assert categories["RIS + ISAC / sensing"] == 24
    assert len(categories) == 5
    # Có cả RIS pha rời rạc, RIS pha liên tục/không lượng tử hóa và bài không RIS.
    assert any("rời rạc" in r["ris_type"] for r in rows)
    assert any("Không có RIS" == r["ris_type"] for r in rows)
    # Có bài nêu OFDM và có bài nêu FPGA/prototype.
    assert any("OFDM" in r["waveform"] and not r["waveform"].startswith("Chưa nêu") for r in rows)
    assert any(r["hardware"] == "Có" for r in rows)
    assert sum(1 for r in rows if r["open_source"].startswith("Có")) == 1
