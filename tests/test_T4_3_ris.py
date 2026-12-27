"""Kiểm tra T4.3: mô hình RIS (sim/ris.py)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import ris  # noqa: E402

TWO_PI = 2.0 * math.pi


def _wrapped_diff(a, b):
    d = np.mod(a - b + math.pi, TWO_PI) - math.pi
    return np.abs(d)


@pytest.mark.parametrize("b", [1, 2, 3])
def test_T4_3_quantization_max_error(b: int) -> None:
    theta = np.linspace(0.0, TWO_PI, 200001)
    q = ris.quantize_phase(theta, b)
    err = _wrapped_diff(q, theta).max()
    assert err <= math.pi / 2**b + 1e-12


def test_T4_3_quantized_values_in_discrete_set() -> None:
    rng = np.random.default_rng(12345)
    theta = rng.uniform(-10.0, 10.0, 4000)
    for b in (1, 2, 3):
        q = ris.quantize_phase(theta, b)
        assert np.all(q >= 0.0) and np.all(q < TWO_PI)
        levels = TWO_PI * np.arange(2**b) / 2**b
        dist = np.min(_wrapped_diff(q[:, None], levels[None, :]), axis=1)
        assert dist.max() < 1e-9


def test_T4_3_quantize_wraps_modulo_2pi() -> None:
    # Pha gần 2π phải làm tròn về 0, không về 2π.
    assert ris.quantize_phase(TWO_PI - 1e-9, 2) == pytest.approx(0.0)
    assert ris.quantize_phase(-1e-9, 3) == pytest.approx(0.0)
    assert ris.quantize_phase(TWO_PI + 0.1, 2) == pytest.approx(0.0)


def test_T4_3_unit_phasors_modulus_one() -> None:
    rng = np.random.default_rng(7)
    phi = rng.uniform(0.0, TWO_PI, 256)
    for b in (1, 2, 3):
        u = ris.quantized_unit_phasors(phi, b)
        assert np.allclose(np.abs(u), 1.0, atol=1e-12)
        assert np.allclose(u, np.exp(1j * ris.quantize_phase(phi, b)))


def test_T4_3_aligned_phase_gives_sum_of_magnitudes() -> None:
    rng = np.random.default_rng(2024)
    N = 32
    g = rng.standard_normal(N) + 1j * rng.standard_normal(N)
    h = rng.standard_normal(N) + 1j * rng.standard_normal(N)
    phi = np.exp(-1j * np.angle(g * h))
    expected = np.sum(np.abs(g) * np.abs(h))
    assert abs(abs(ris.apply_ris(phi, g, h)) - expected) <= 1e-10 * expected


def test_T4_3_random_phase_mean_power_matches_sum_of_powers() -> None:
    rng = np.random.default_rng(99)
    N = 16
    g = rng.standard_normal(N) + 1j * rng.standard_normal(N)
    h = rng.standard_normal(N) + 1j * rng.standard_normal(N)
    M = 20000  # số mẫu Monte Carlo, seed cố định
    acc = 0.0
    for _ in range(M):
        phi = np.exp(1j * rng.uniform(0.0, TWO_PI, N))
        acc += abs(ris.apply_ris(phi, g, h)) ** 2
    mean_power = acc / M
    theory = np.sum(np.abs(g) ** 2 * np.abs(h) ** 2)
    assert abs(mean_power - theory) / theory <= 0.05


def test_T4_3_apply_ris_size_mismatch_raises() -> None:
    v4 = np.ones(4, dtype=complex)
    v5 = np.ones(5, dtype=complex)
    with pytest.raises(ValueError):
        ris.apply_ris(v4, v5, v4)
    with pytest.raises(ValueError):
        ris.apply_ris(v4, v4, v5)
    with pytest.raises(ValueError):
        ris.apply_ris(v5, v4, v4)


def test_T4_3_amplitude_within_bounds() -> None:
    theta = np.linspace(-3 * math.pi, 3 * math.pi, 20001)
    for a_min in (0.0, 0.2, 0.6):
        a = ris.amplitude_phase_response(theta, a_min, phase_dep=0.7)
        assert a.min() >= a_min - 1e-12
        assert a.max() <= 1.0 + 1e-12
        assert ris.amplitude_phase_response(0.7, a_min, 0.7) == pytest.approx(1.0)
        assert ris.amplitude_phase_response(0.7 + math.pi, a_min, 0.7) == pytest.approx(a_min)
