"""Kiểm tra danh sách tiêu đề đã xác minh T2.2."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIT = ROOT / "paper" / "literature"
REF_JSON = LIT / "references_verified.json"
TITLES = LIT / "verified_titles.md"
MATRIX = LIT / "matrix.csv"


def test_T2_2_fifty_papers_with_dois_and_independent_verification() -> None:
    refs = json.loads(REF_JSON.read_text(encoding="utf-8"))
    papers = refs["papers"]
    assert len(papers) == 50
    assert len({p["doi"].lower() for p in papers}) == 50
    assert refs["snapshot_date"] == "2026-12-24"
    crossref = [p for p in papers if p["verification"]["source"] == "Crossref"]
    arxiv = [p for p in papers if p["verification"]["source"] == "arXiv API"]
    assert len(crossref) == 49
    assert len(arxiv) == 1
    for paper in papers:
        assert paper["verification"]["verified"] is True
        assert paper["title"].strip() and paper["authors"] and paper["venue"]
        assert paper["doi"].startswith("10.")
        assert 2000 <= paper["year"] <= 2030
    for paper in crossref:
        assert paper["verification"]["title_similarity"] >= 0.92
        assert paper["verification"]["crossref_title"]


def test_T2_2_verified_titles_markdown_lists_all_papers_and_all_dois() -> None:
    text = TITLES.read_text(encoding="utf-8")
    refs = {p["ref_id"]: p for p in json.loads(REF_JSON.read_text(encoding="utf-8"))["papers"]}
    for ref_id, paper in refs.items():
        assert f"[{ref_id}]" in text
        assert paper["title"] in text
        assert paper["doi"] in text
    assert text.count("- **[P") == 50
    assert "Crossref" in text and "arXiv API" in text


def test_T2_2_titles_match_matrix_and_warn_abstract_only() -> None:
    text = TITLES.read_text(encoding="utf-8")
    rows = list(csv.DictReader(MATRIX.open(encoding="utf-8")))
    for row in rows:
        assert f"[{row['ref_id']}]" in text
        assert row["title"] in text
    assert "chưa đọc toàn văn" in text
    assert "similarity=1.0" in text
