"""Kiểm tra bảng ngân sách T1.6 có đủ mục và không hứa mua ngoài mức A."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUDGET = ROOT / "docs" / "BUDGET.md"


def test_T1_6_budget_document_exists_and_has_board_cable_power_logic_analyzer() -> None:
    text = BUDGET.read_text(encoding="utf-8")
    for needle in ("Arty A7-100", "Cáp USB", "Nguồn", "Logic analyzer"):
        assert needle in text, f"Thiếu mục {needle!r}"


def test_T1_6_no_ris_sdr_purchase_in_level_a() -> None:
    text = BUDGET.read_text(encoding="utf-8")
    assert "D2 đã hoãn" in text
    assert "Mức A không có RF" in text
    assert "RIS vật lý | 0 | Không mua" in text
    assert "SDR (USRP/LimeSDR/Pluto...) | 0 | Không mua" in text


def test_T1_6_no_fabricated_prices() -> None:
    text = BUDGET.read_text(encoding="utf-8")
    assert "[Cần khảo giá]" in text
    assert "[Cần xác nhận]" in text
    # Không được tự bịa đơn giá VND/USD cụ thể khi chưa có báo giá.
    for token in ("$", "USD", "VND", "₫"):
        assert token not in text, f"Không nên có giá cụ thể {token!r} khi chưa khảo giá"
