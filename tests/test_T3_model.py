"""Kiểm tra số tham chiếu và sản phẩm T3 (paper/model, sim/t3_checks.py)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import t3_checks as t3  # noqa: E402

MODEL = ROOT / "paper" / "model" / "system_model.md"


def test_T3_2_bandwidth_consistent_with_plan_range() -> None:
    assert 20e6 <= t3.B <= 40e6
    assert math.isclose(t3.B, 30.72e6, rel_tol=1e-9)


def test_T3_7_quantization_loss_table() -> None:
    expected = {1: -3.92, 2: -0.91, 3: -0.22, 4: -0.056}
    for b, ref in expected.items():
        assert abs(t3.sinc2_loss_db(b) - ref) < 0.01, b


def test_T3_7_resolution_and_ambiguity() -> None:
    assert abs(t3.range_resolution() - 4.88) < 0.01
    assert abs(t3.velocity_resolution() - 4.85) < 0.01
    assert abs(t3.r_max() - 5000) < 10
    assert abs(t3.v_max() - 310) < 1


def test_T3_7_near_field_boundary() -> None:
    assert abs(t3.near_field_boundary() - 1.65) < 0.01


def test_T3_3_ambiguity_peak_and_first_null() -> None:
    assert abs(t3.ambiguity_delay(0.0) - 1.0) < 1e-12
    assert t3.ambiguity_delay(1.0 / t3.B) < 1e-9


def test_T3_6_configuration_count() -> None:
    assert abs(t3.log10_configs(64, 1) - 19.27) < 0.01


def test_T3_8_figures_exist_and_are_sources() -> None:
    for name in ("fig_system", "fig_timing"):
        assert (ROOT / "paper" / "model" / f"{name}.tex").exists()


def test_T3_model_doc_covers_all_subtasks_and_rq_mapping() -> None:
    text = MODEL.read_text(encoding="utf-8")
    for n in range(1, 10):
        assert f"## T3.{n}" in text, f"thiếu mục T3.{n}"
    for rq in ("RQ1", "RQ2", "RQ3"):
        assert rq in text
    assert "sinc²" in text
    assert "L1" in text and "L4" in text
