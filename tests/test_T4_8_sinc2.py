"""Kiểm tra T4.8: mất mát lượng tử hóa pha b-bit so với sinc²(π/2^b).

Nguồn tham chiếu: sim/t3_checks.py (sinc2_loss_db) và số làm tròn trong PLAN.md
(−3,92; −0,91; −0,22; −0,056 dB cho b = 1..4). Đo bằng sim/ris.py quantize_phase.

Phép đo: pha lý tưởng θ phân bố đều trên [0, 2π) (lưới dày, lệch 0,37 bước để
tránh điểm hòa). Độ lợi biên độ = |E[exp(j·(θ_q − θ))]|; độ lợi dB = 20·log10
của độ lợi biên độ, bằng 10·log10(sinc²(π/2^b)).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import ris  # noqa: E402
import t3_checks  # noqa: E402

TWO_PI = 2.0 * math.pi
N_GRID = 2**20
OFFSET = 0.37
PLAN_REF_DB = {1: -3.92, 2: -0.91, 3: -0.22, 4: -0.056}
B_INF = 20  # đại diện cho b → ∞; sai lệch lý thuyết cỡ 1e-11 dB


def _measured_gain_db(b: int) -> float:
    k = np.arange(N_GRID)
    theta = TWO_PI * (k + OFFSET) / N_GRID
    q = ris.quantize_phase(theta, b)
    err = q - theta
    amp_gain = abs(np.mean(np.exp(1j * err)))
    return 20.0 * math.log10(amp_gain)


@pytest.mark.parametrize("b", [1, 2, 3])
def test_T4_8_quantization_loss_matches_sinc2(b: int) -> None:
    measured = _measured_gain_db(b)
    expected = t3_checks.sinc2_loss_db(b)
    assert measured == pytest.approx(expected, abs=0.005), (b, measured, expected)


@pytest.mark.parametrize("b", [1, 2, 3, 4])
def test_T4_8_matches_plan_reference_values(b: int) -> None:
    measured = _measured_gain_db(b)
    assert measured == pytest.approx(PLAN_REF_DB[b], abs=0.005), (b, measured)


def test_T4_8_loss_vanishes_as_b_grows() -> None:
    measured = _measured_gain_db(B_INF)
    assert abs(measured) < 1e-3, measured
    assert abs(t3_checks.sinc2_loss_db(B_INF)) < 1e-3
