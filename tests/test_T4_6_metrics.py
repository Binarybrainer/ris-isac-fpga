"""Kiểm tra T4.6: sim/metrics.py (BER, EVM, rate, RMSE, P_d, CRB).

Nguồn kỳ vọng: giá trị tính tay (BER 2/8, EVM 5 %, rate log2(1+γ), RMSE sqrt(4/3)) và công thức CRB
Liu et al. 2022 Eq. 23. Dung sai rel=1e-12 là sai số làm tròn số thực ([Giả định], không có nguồn).
Dung sai 1e-9 của Q/Q_inv và pd(0)=Pfa là [Giả định]: giới hạn hội tụ của bisection trong sim/metrics.py,
không phải ngưỡng từ PLAN/tài liệu. Lưới p và Pfa chọn tùy ý để phủ đuôi/giữa/gần 1 ([Giả định]).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import metrics as m  # noqa: E402


def test_ber_known_small_sample() -> None:
    bits = np.array([0, 1, 1, 0, 1, 0, 0, 1])
    hat = bits.copy()
    hat[[2, 5]] ^= 1  # 2 lỗi trên 8 bit
    assert m.ber(hat, bits) == pytest.approx(0.25, abs=0)
    assert m.ber(bits, bits) == 0.0


def test_ber_shape_mismatch_raises() -> None:
    with pytest.raises(ValueError):
        m.ber(np.zeros(3), np.zeros(4))


def test_evm_zero_when_equal() -> None:
    s = np.array([1 + 1j, -1 + 1j, 1 - 1j, -1 - 1j])
    assert m.evm_percent(s, s) == 0.0


def test_evm_matches_formula_with_known_noise() -> None:
    s_ref = np.array([1 + 0j, 0 + 1j, -1 + 0j, 0 - 1j])  # Σ|s|² = 4
    noise = np.array([0.1, 0.0, 0.0, 0.0])               # Σ|n|² = 0.01
    expected = 100.0 * math.sqrt(0.01 / 4.0)              # = 5 %
    assert m.evm_percent(s_ref + noise, s_ref) == pytest.approx(expected, rel=1e-12)
    assert m.evm_percent(s_ref + noise, s_ref) == pytest.approx(5.0, rel=1e-12)


def test_rate_unit_snr_is_one_bit_per_hz() -> None:
    assert m.rate(np.ones(16)) == pytest.approx(1.0, rel=1e-12)


def test_rate_average_over_subcarriers() -> None:
    gamma = np.array([0.0, 3.0])  # log2(1)=0, log2(4)=2 -> trung bình 1
    assert m.rate(gamma) == pytest.approx(1.0, rel=1e-12)


def test_rmse_known_value() -> None:
    assert m.rmse([1.0, 2.0, 3.0], [1.0, 2.0, 5.0]) == pytest.approx(
        math.sqrt(4.0 / 3.0), rel=1e-12
    )


def test_Q_inv_bisection_converges() -> None:
    for p in [1e-6, 1e-3, 0.01, 0.2, 0.5, 0.8, 0.99, 1 - 1e-6]:
        assert abs(m.Q(m.Q_inv(p)) - p) < 1e-9


def test_pd_zero_snr_equals_pfa() -> None:
    for pfa in [1e-4, 0.01, 0.1, 0.5]:
        assert m.pd_gaussian(0.0, pfa) == pytest.approx(pfa, abs=1e-9)


def test_pd_monotonic_increasing_in_snr() -> None:
    snr = np.array([0.0, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0])
    pd = m.pd_gaussian(snr, 1e-2)
    assert np.all(np.diff(pd) > 0)
    assert 0.0 <= pd[0] <= 1.0 and pd[-1] <= 1.0


def test_crb_delay_formula() -> None:
    # kiểm công thức CRB đã viết (nguồn: Liu et al. 2022 Eq. 23), không kiểm dữ liệu đo
    # β² = 4 Hz², γ_tot = 2  ->  1 / (8 π² · 4 · 2) s²
    expected = 1.0 / (8.0 * math.pi ** 2 * 4.0 * 2.0)
    assert m.crb_delay(2.0, 4.0) == pytest.approx(expected, rel=1e-12)
