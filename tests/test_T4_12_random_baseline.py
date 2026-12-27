"""Kiểm tra T4.12: baseline pha ngẫu nhiên (sim/baselines.py).

Lý thuyết: E|Σ g_n φ_n h_n|² = Σ|g_n|²|h_n|² khi φ_n độc lập đều pha (công thức,
không phải kiểm trên dữ liệu đo). Phần Monte Carlo đi qua ris.apply_ris thật.
Ngưỡng 4·SE (SE = sai số chuẩn ước lượng từ mẫu): [Giả định] quy ước thống kê (~99,99 % hai phía
nếu trung bình mẫu xấp xỉ chuẩn); không có nguồn trong PLAN. Ngưỡng 5σ ở test phân bố pha cũng là
[Giả định] cùng loại. Seed/TRIALS cố định trong file.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import baselines  # noqa: E402

N = 64
SEED = 20240612
TRIALS = 20000


def _rayleigh(n, rng):
    return (rng.standard_normal(n) + 1j * rng.standard_normal(n)) / np.sqrt(2.0)


def test_T4_12_random_phases_unit_modulus_and_uniform() -> None:
    rng = np.random.default_rng(SEED)
    n = 200000
    phi = baselines.random_phases(n, rng)
    assert np.allclose(np.abs(phi), 1.0, atol=1e-12)
    theta = np.angle(phi)
    # Kiểm thống kê (không phải công thức): |trung bình exp(jθ)| cỡ 1/sqrt(n).
    assert abs(np.mean(phi)) <= 5.0 / np.sqrt(n)
    # Phần tư đều nhau trên [0, 2π): tỉ lệ mỗi phần tư xấp xỉ 1/4.
    counts = np.histogram(np.mod(theta, 2 * np.pi), bins=4, range=(0, 2 * np.pi))[0]
    assert np.all(np.abs(counts / n - 0.25) <= 5.0 * np.sqrt(0.25 * 0.75 / n))


def test_T4_12_mean_power_matches_sum_gn_hn_squared() -> None:
    rng = np.random.default_rng(SEED)
    g = _rayleigh(N, rng)
    h = _rayleigh(N, rng)
    mean, se = baselines.random_phase_power(g, h, TRIALS, rng)
    expected = baselines.expected_random_power(g, h)
    assert abs(mean - expected) <= 4.0 * se, (mean, expected, se)


def test_T4_12_unit_channels_random_power_is_N() -> None:
    # |g_n| = |h_n| = 1 ⇒ Σ|g|²|h|² = N; kiểm công suất trung bình xấp xỉ N.
    rng = np.random.default_rng(SEED + 1)
    g = np.exp(1j * rng.uniform(0.0, 2 * np.pi, N))
    h = np.exp(1j * rng.uniform(0.0, 2 * np.pi, N))
    mean, se = baselines.random_phase_power(g, h, TRIALS, rng)
    assert abs(mean - N) <= 4.0 * se, (mean, se)
    # Pha ngẫu nhiên luôn kém căn pha lý tưởng (N²) khi N ≥ 2.
    assert mean < N**2
