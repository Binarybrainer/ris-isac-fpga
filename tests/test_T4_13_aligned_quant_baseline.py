"""Kiểm tra T4.13: căn pha lý tưởng và lượng tử b-bit (sim/baselines.py).

Tham chiếu: sinc²(π/2^b) từ sim/t3_checks.py; PLAN: −3,92; −0,91; −0,22; −0,056 dB (b=1..4).
Phân loại:
- Hành vi thật: căn pha đi qua ris.apply_ris; tỉ lệ công suất trên lưới pha tất định.
- Công thức hữu hạn-N (có nhãn): kênh ngẫu nhiên unit-modulus, pha lỗi độc lập
  ⇒ E[|Σ e^{je_n}|²]/N² = 1/N + (1−1/N)·sinc²(π/2^b). Đây là lý thuyết, không phải tham chiếu cứng.
- Ngưỡng 4·SE (test hữu hạn-N): [Giả định] quy ước thống kê (~99,99 % hai phía, trung bình mẫu xấp xỉ chuẩn);
  SE ước lượng từ mẫu; không có nguồn trong PLAN. TOL_DB = 0,01 dB: [Giả định], xem chú thích ở hằng số.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import baselines  # noqa: E402
import t3_checks  # noqa: E402

TWO_PI = 2.0 * np.pi
SEED = 20240613
# [Giả định] 0,01 dB: dung sai cho so sánh lưới tất định với sinc² (không có nguồn trong PLAN; PLAN chỉ
# cho -3,92; -0,91; -0,22; -0,056 dB làm tròn). Được DÙNG ở test_..._matches_sinc2. Sai lệch đo: 3,5e-3 dB
# (N=64, do hiệu ứng hữu hạn N), 8,5e-7 dB (N=4096).
TOL_DB = 0.01


def _unit_channels(n, rng):
    g = np.exp(1j * rng.uniform(0.0, TWO_PI, n))
    h = np.exp(1j * rng.uniform(0.0, TWO_PI, n))
    return g, h


def _grid_ratio_db(n, b) -> float:
    """Tỉ lệ công suất (lượng tử / lý tưởng) dB trên lưới residual tất định ψ_n = 2π(k+0.37)/n."""
    psi = TWO_PI * (np.arange(n) + 0.37) / n
    h = np.ones(n, dtype=complex)
    g = np.exp(-1j * psi)  # ⇒ θ_n = −arg(g_n h_n) = ψ_n
    ideal = baselines.cascade_power(baselines.aligned_phases(g, h), g, h)
    quant = baselines.cascade_power(baselines.aligned_quantized_phases(g, h, b), g, h)
    return 10.0 * np.log10(quant / ideal)


def test_T4_13_ideal_alignment_gives_N_squared() -> None:
    rng = np.random.default_rng(SEED)
    n = 64
    g, h = _unit_channels(n, rng)
    p = baselines.cascade_power(baselines.aligned_phases(g, h), g, h)
    assert p == pytest.approx(n**2, rel=1e-12)


def test_T4_13_ideal_alignment_rayleigh_gives_sum_magnitudes_squared() -> None:
    rng = np.random.default_rng(SEED + 1)
    n = 64
    g = (rng.standard_normal(n) + 1j * rng.standard_normal(n)) / np.sqrt(2)
    h = (rng.standard_normal(n) + 1j * rng.standard_normal(n)) / np.sqrt(2)
    p = baselines.cascade_power(baselines.aligned_phases(g, h), g, h)
    assert p == pytest.approx(np.sum(np.abs(g * h)) ** 2, rel=1e-12)


@pytest.mark.parametrize("n", [64, 4096])
def test_T4_13_grid_quantized_ratio_matches_sinc2(n: int) -> None:
    prev = None
    for b in (1, 2, 3, 4):
        measured = _grid_ratio_db(n, b)
        assert measured == pytest.approx(t3_checks.sinc2_loss_db(b), abs=TOL_DB), (n, b, measured)
        if prev is not None:
            assert measured > prev  # lượng tử mịn hơn ⇒ mất mát ít hơn
        prev = measured


def test_T4_13_random_unit_channels_match_finite_N_formula() -> None:
    # Công thức hữu hạn-N (lý thuyết, có nhãn); ngưỡng 4·SE từ mẫu, đặt trước.
    rng = np.random.default_rng(SEED + 2)
    n, b, trials = 64, 2, 4000
    vals = np.empty(trials)
    for i in range(trials):
        g, h = _unit_channels(n, rng)
        vals[i] = baselines.cascade_power(baselines.aligned_quantized_phases(g, h, b), g, h) / n**2
    mu2 = 10.0 ** (t3_checks.sinc2_loss_db(b) / 10.0)
    expected = 1.0 / n + (1.0 - 1.0 / n) * mu2
    se = vals.std(ddof=1) / np.sqrt(trials)
    assert abs(vals.mean() - expected) <= 4.0 * se, (vals.mean(), expected, se)
