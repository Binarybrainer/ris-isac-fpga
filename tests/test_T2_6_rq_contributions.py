"""Kiểm tra ADR-002 và cập nhật PLAN mục 0.2–0.3 cho T2.6."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADR = ROOT / "docs" / "adr" / "ADR-002-rq-contributions.md"
PLAN = ROOT / "PLAN.md"


def test_T2_6_adr_has_final_rqs_contributions_gaps_and_limits() -> None:
    text = ADR.read_text(encoding="utf-8")
    assert "Trạng thái:** Đã chốt" in text
    for rq in ("RQ1", "RQ2", "RQ3", "RQ4"):
        assert f"### RQ" in text and f"**{rq}" in text
    for contribution in ("**C1:**", "**C2:**", "**C3:**"):
        assert contribution in text
    for gap in ("G-1", "G-2", "G-3", "G-4"):
        assert gap in text
    for limit in ("L1", "L2", "L3", "L4", "D1", "D2", "D3"):
        assert limit in text
    assert "mức A" in text
    assert "mismatch_rate == 0" in text
    assert "không kiểm chứng trong mức A" in text


def test_T2_6_plan_points_to_adr_without_changing_scope() -> None:
    plan = PLAN.read_text(encoding="utf-8")
    start = plan.index("### 0.2 Câu hỏi nghiên cứu")
    end = plan.index("### 0.4 Ba mức phạm vi")
    section = plan[start:end]
    assert "ADR-002" in section
    assert "đã chốt tại t2.6" in section.lower()
    assert "RQ1" in section and "RQ4" in section
    assert "C1" in section and "C3" in section
    # Không tự đổi phạm vi mức A/D2 khi chốt RQ/C.
    assert "Mức B chỉ xét" in plan
    assert "D2 đã hoãn" in plan
