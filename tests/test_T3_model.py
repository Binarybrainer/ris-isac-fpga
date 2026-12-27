"""Kiểm tra số tham chiếu của mô hình T3 (paper/model/system_model.md) bằng công thức."""

from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "paper" / "model" / "system_model.md"
C = 299_792_458.0
FC = 5.8e9
LAM = C / FC
DF = 30e3
K = 1024
B = K * DF
NU = 0.25
TS = (1 + NU) / DF
M = 128
NX = 8
D = NX * LAM / 2


def test_T3_2_bandwidth_consistent_with_plan_range() -> None:
    assert 20e6 <= B <= 40e6
    assert math.isclose(B, 30.72e6, rel_tol=1e-9)


def test_T3_7_quantization_loss_table() -> None:
    expected = {1: -3.92, 2: -0.91, 3: -0.22, 4: -0.056}
    for b, ref in expected.items():
        x = math.pi / 2**b
        got = 10 * math.log10((math.sin(x) / x) ** 2)
        assert abs(got - ref) < 0.01, (b, got, ref)


def test_T3_7_resolution_and_ambiguity() -> None:
    assert abs(C / (2 * B) - 4.88) < 0.01
    assert abs(LAM / (2 * M * TS) - 4.85) < 0.01
    assert abs(C / (2 * DF) - 5000) < 10
    assert abs(LAM / (4 * TS) - 310) < 1


def test_T3_7_near_field_boundary() -> None:
    assert abs(2 * D * D / LAM - 1.65) < 0.01


def test_T3_model_doc_covers_all_subtasks_and_rq_mapping() -> None:
    text = MODEL.read_text(encoding="utf-8")
    for n in range(1, 10):
        assert f"## T3.{n}" in text, f"thiếu mục T3.{n}"
    for rq in ("RQ1", "RQ2", "RQ3"):
        assert rq in text
    assert "sinc²" in text
    assert "chưa biên dịch" in text.lower()
    assert "L1" in text and "L4" in text
