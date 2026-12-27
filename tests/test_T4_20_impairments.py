"""Kiểm tra T4.20: sai lệch RIS không lý tưởng (sim/impairments.py).

Ngưỡng: sai số tương đối ≤ 2% (yêu cầu của PM). Mức sai lệch pha 5°, 10°, 20° lấy từ PLAN T4.20.
Độ sâu biên độ 0.2, 0.5, 1.0 là THAM SỐ ĐẶT TRƯỚC, không chọn theo số đo.
Mọi Monte Carlo dùng seed cố định.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import impairments as imp  # noqa: E402
import ris  # noqa: E402

DEG = math.pi / 180.0
TOL = 0.02


@pytest.mark.parametrize("deg", [5.0, 10.0, 20.0])
def test_T4_20_phase_error_mean_matches_formula(deg: float) -> None:
    # Công thức: E[exp(jε)] = exp(−σ²/2) với ε ~ N(0, σ²). Kiểm bằng mẫu từ hàm của mô-đun.
    sigma = deg * DEG
    rng = np.random.default_rng(20260)
    eps = imp.phase_errors(200000, sigma, rng)
    mean = np.mean(np.exp(1j * eps))
    expected = math.exp(-sigma**2 / 2.0)
    assert abs(mean.real - expected) / expected <= TOL
    assert abs(mean.imag) <= 0.01


@pytest.mark.parametrize("deg", [5.0, 10.0, 20.0])
def test_T4_20_array_coherent_power_reduction(deg: float) -> None:
    # Công thức: |E[S]|² = S0²·exp(−σ²) với S = Σ g_n h_n·exp(j(φ_n+ε_n)) và φ_n làm tương hợp pha.
    sigma = deg * DEG
    N = 16
    M = 20000
    rng = np.random.default_rng(777)
    g = rng.standard_normal(N) + 1j * rng.standard_normal(N)
    h = rng.standard_normal(N) + 1j * rng.standard_normal(N)
    phi_ideal = np.exp(-1j * np.angle(g * h))
    S0 = ris.apply_ris(phi_ideal, g, h)
    acc = 0.0 + 0.0j
    for _ in range(M):
        eps = imp.phase_errors(N, sigma, rng)
        acc += ris.apply_ris(phi_ideal * np.exp(1j * eps), g, h)
    mean_S = acc / M
    ratio_power = abs(mean_S) ** 2 / abs(S0) ** 2
    expected = math.exp(-sigma**2)
    assert abs(ratio_power - expected) / expected <= TOL


@pytest.mark.parametrize("depth", [0.2, 0.5, 1.0])
def test_T4_20_amplitude_nonuniform_reduction(depth: float) -> None:
    # Công thức (giả định biên độ a = 1 − d·U, U ~ Uniform[0,1)):
    #   E[Σa/N] = 1 − d/2;  E[(Σa/N)²] = (1 − d/2)² + d²/(12N).
    N = 16
    M = 20000
    rng = np.random.default_rng(4242)
    gains = np.empty(M)
    for k in range(M):
        gains[k] = np.sum(imp.amplitude_errors(N, depth, rng)) / N
    mean_gain = gains.mean()
    power_gain = np.mean(gains**2)
    exp_mean = 1.0 - depth / 2.0
    exp_power = exp_mean**2 + depth**2 / (12.0 * N)
    assert abs(mean_gain - exp_mean) / exp_mean <= TOL
    assert abs(power_gain - exp_power) / exp_power <= TOL


def test_T4_20_amplitude_within_bounds() -> None:
    rng = np.random.default_rng(5)
    a = imp.amplitude_errors(5000, 0.4, rng)
    assert a.min() >= 0.6 - 1e-12
    assert a.max() <= 1.0 + 1e-12


def test_T4_20_quantization_reused_when_ideal() -> None:
    # Khi tắt mọi sai lệch, đầu ra phải đúng bằng lượng tử b-bit của ris.py.
    rng = np.random.default_rng(3)
    theta = rng.uniform(-10.0, 10.0, 64)
    for b in (1, 2, 3):
        v = imp.impaired_reflection(theta, b, rng=rng)
        assert np.array_equal(v, ris.quantized_unit_phasors(theta, b))


def test_T4_20_pure_phase_error_keeps_unit_modulus() -> None:
    # Chỉ bật sai lệch pha: |v_n| vẫn bằng 1 (hành vi thật của mô hình).
    rng = np.random.default_rng(9)
    theta = rng.uniform(0.0, 2 * math.pi, 128)
    v = imp.impaired_reflection(theta, 2, sigma=10 * DEG, rng=rng)
    assert np.allclose(np.abs(v), 1.0, atol=1e-12)
    ideal = ris.quantized_unit_phasors(theta, 2)
    assert not np.allclose(v, ideal)


def test_T4_20_invalid_parameters_raise() -> None:
    rng = np.random.default_rng(1)
    with pytest.raises(ValueError):
        imp.phase_errors(4, -0.1, rng)
    with pytest.raises(ValueError):
        imp.amplitude_errors(4, 1.5, rng)
    with pytest.raises(ValueError):
        imp.coupling_matrix(4, 0.5)


# --- Mô hình hai trạng thái không lệch đúng 180° (T4.20) ---------------------

def test_T4_20_two_state_gain_formula() -> None:
    # Công thức: E[v·x] = (1 + e^{jδ})/2 khi x = (+1, −1) cho bit (0, 1); |·| = |cos(δ/2)|.
    for delta in (0.0, math.pi / 2, 0.3, -0.7):
        v = imp.two_state_reflection(np.array([0, 1]), delta)
        ideal = np.array([1.0, -1.0])
        corr = np.mean(v * ideal)
        assert corr == pytest.approx((1.0 + np.exp(1j * delta)) / 2.0)
        assert abs(corr) == pytest.approx(imp.two_state_gain(delta))
        assert imp.two_state_gain(delta) == pytest.approx(abs(math.cos(delta / 2)))


def test_T4_20_two_state_zero_offset_is_ideal_binary() -> None:
    # δ = 0: hai trạng thái đúng là +1 và −1 (lệch 180° chính xác); công suất chuẩn = 1.
    v = imp.two_state_reflection(np.array([0, 1, 1, 0]), 0.0)
    assert np.allclose(v, [1.0, -1.0, -1.0, 1.0], atol=1e-15)
    assert imp.two_state_gain(0.0) == pytest.approx(1.0)


def test_T4_20_two_state_quadrature_power_drop() -> None:
    # δ = π/2: biên độ √2/2, công suất giảm còn 0.5 (≈ −3.01 dB), theo cos²(δ/2).
    assert imp.two_state_gain(math.pi / 2) ** 2 == pytest.approx(0.5)
    rng = np.random.default_rng(20260)
    bits = rng.integers(0, 2, size=200000)
    v = imp.two_state_reflection(bits, math.pi / 2)
    ideal = 1.0 - 2.0 * bits
    corr = np.mean(v * ideal)
    assert abs(abs(corr) ** 2 - 0.5) / 0.5 <= TOL


def test_T4_20_two_state_invalid_inputs_raise() -> None:
    with pytest.raises(ValueError):
        imp.two_state_reflection(np.array([0, 2]), 0.0)
    with pytest.raises(ValueError):
        imp.two_state_reflection(np.array([0, 1]), float("nan"))
