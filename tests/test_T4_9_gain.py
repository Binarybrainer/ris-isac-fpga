"""Kiểm tra T4.9: độ lợi RIS N² (pha căn chỉnh) và N (pha ngẫu nhiên).

Dùng sim/ris.py apply_ris với |g_n| = |h_n| = 1.
- Căn chỉnh lý tưởng: phi_n = exp(−j(arg g_n + arg h_n)), công suất |c|² = N².
- Pha ngẫu nhiên: phi_n có pha đều ngẫu nhiên, E|c|² = N.
Số đo: độ dốc log-log của công suất theo N với N = 4, 16, 64.
Ngưỡng: độ dốc 2 (căn chỉnh) và 1 (ngẫu nhiên) trong sai số 5%.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import ris  # noqa: E402

TWO_PI = 2.0 * math.pi
SEED = 20240927
N_VALUES = (4, 16, 64)
N_TRIALS = 20000


def _unit_phasors(rng: np.random.Generator, n: int) -> np.ndarray:
    return np.exp(1j * rng.uniform(0.0, TWO_PI, n))


def _aligned_power(n: int, rng: np.random.Generator) -> float:
    g = _unit_phasors(rng, n)
    h = _unit_phasors(rng, n)
    phi = np.exp(-1j * (np.angle(g) + np.angle(h)))
    c = ris.apply_ris(phi, g, h)
    return abs(c) ** 2


def _random_power(n: int, rng: np.random.Generator) -> float:
    total = 0.0
    for _ in range(N_TRIALS):
        g = _unit_phasors(rng, n)
        h = _unit_phasors(rng, n)
        phi = _unit_phasors(rng, n)
        total += abs(ris.apply_ris(phi, g, h)) ** 2
    return total / N_TRIALS


def _loglog_slope(ns, powers) -> float:
    return float(np.polyfit(np.log(ns), np.log(powers), 1)[0])


def test_T4_9_aligned_power_scales_as_n_squared() -> None:
    rng = np.random.default_rng(SEED)
    powers = [_aligned_power(n, rng) for n in N_VALUES]
    for n, p in zip(N_VALUES, powers):
        assert p == np.float64(n) ** 2 or abs(p - n**2) < 1e-9 * n**2, (n, p)
    slope = _loglog_slope(N_VALUES, powers)
    assert abs(slope - 2.0) <= 0.05 * 2.0, slope


def test_T4_9_random_power_scales_as_n() -> None:
    rng = np.random.default_rng(SEED + 1)
    powers = [_random_power(n, rng) for n in N_VALUES]
    slope = _loglog_slope(N_VALUES, powers)
    assert abs(slope - 1.0) <= 0.05 * 1.0, slope
