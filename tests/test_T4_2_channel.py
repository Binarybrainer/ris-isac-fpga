"""Kiểm tra T4.2 (sim/channel.py): công suất trung bình, suy hao, vector lái UPA, hình học LoS.

Seed cố định, mẫu Monte Carlo ≥ 20000. Mọi giá trị kỳ vọng tính từ công thức.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import channel as ch  # noqa: E402

SEED = 4202
N_MC = 200_000
TOL = 0.02


def test_a_rayleigh_mean_power_is_one() -> None:
    rng = np.random.default_rng(SEED)
    h = ch.rayleigh(N_MC, rng)
    assert abs(float(np.mean(np.abs(h) ** 2)) - 1.0) < TOL


def test_b_rician_unit_power_and_los_nlos_ratio() -> None:
    kappa = 3.0
    rng = np.random.default_rng(SEED)
    h_los = np.exp(1j * rng.uniform(0.0, 2.0 * math.pi, N_MC))
    los, nlos = ch.rician_components(N_MC, kappa, rng, h_los)
    p_total = float(np.mean(np.abs(los + nlos) ** 2))
    assert abs(p_total - 1.0) < TOL
    p_los = float(np.mean(np.abs(los) ** 2))
    p_nlos = float(np.mean(np.abs(nlos) ** 2))
    assert abs(p_los / p_nlos / kappa - 1.0) < TOL


def test_c_path_loss_formula_at_double_distance() -> None:
    d0 = 1.0
    for n_exp in (2.0, 2.5, 3.5):
        assert math.isclose(ch.path_loss(2.0 * d0, d0, n_exp), 2.0 ** (-n_exp), rel_tol=1e-12)
    assert math.isclose(ch.path_loss(d0, d0, 2.2), 1.0, rel_tol=1e-12)


def test_d_upa_steering_unit_modulus_and_boresight() -> None:
    nx, nz = 4, 3
    wavelength = 0.03
    rng = np.random.default_rng(SEED)
    for _ in range(50):
        az = rng.uniform(-math.pi, math.pi)
        el = rng.uniform(-math.pi / 2, math.pi / 2)
        a = ch.upa_steering(nx, nz, wavelength, az, el)
        assert a.shape == (nx * nz,)
        assert np.allclose(np.abs(a), 1.0, rtol=0.0, atol=1e-12)
    a0 = ch.upa_steering(nx, nz, wavelength, 0.0, 0.0)
    assert np.allclose(a0, np.ones(nx * nz), rtol=0.0, atol=1e-12)


def test_d_upa_steering_element_index_and_phase() -> None:
    nx, nz = 4, 3
    wavelength = 0.03
    az, el = 0.4, -0.2
    a = ch.upa_steering(nx, nz, wavelength, az, el)
    k = 2.0 * math.pi / wavelength
    uy = math.cos(el) * math.sin(az)
    uz = math.sin(el)
    for iz in range(nz):
        for ix in range(nx):
            py = ix * wavelength / 2.0
            pz = iz * wavelength / 2.0
            expected = np.exp(1j * k * (py * uy + pz * uz))
            assert abs(a[iz * nx + ix] - expected) < 1e-12


def test_e_los_geometry_euclidean_distance_and_angles() -> None:
    p_tx = np.array([1.0, 2.0, 3.0])
    p_rx = np.array([4.0, 6.0, 15.0])  # Δ = (3, 4, 12), d = 13
    d, az, el = ch.los_geometry(p_tx, p_rx)
    assert math.isclose(d, 13.0, rel_tol=1e-12)
    assert math.isclose(az, math.atan2(4.0, 3.0), abs_tol=1e-12)
    assert math.isclose(el, math.asin(12.0 / 13.0), abs_tol=1e-12)

    rng = np.random.default_rng(SEED)
    for _ in range(100):
        p1 = rng.uniform(-100.0, 100.0, 3)
        p2 = rng.uniform(-100.0, 100.0, 3)
        d_r, _, _ = ch.los_geometry(p1, p2)
        assert math.isclose(d_r, float(np.linalg.norm(p2 - p1)), rel_tol=1e-12)


def test_e_los_geometry_rejects_coincident_points() -> None:
    with pytest.raises(ValueError):
        ch.los_geometry(np.zeros(3), np.zeros(3))


def test_f_cascade_boresight_amplitude_product() -> None:
    # RIS tại gốc, Tx và Rx nằm trên trục x (boresight): mọi phần tử của v bằng sqrt(PL1·PL2).
    p_ris = np.zeros(3)
    p_tx = np.array([10.0, 0.0, 0.0])
    p_rx = np.array([20.0, 0.0, 0.0])
    v = ch.cascade_los(4, 3, p_tx, p_ris, p_rx, 0.03, d0=1.0, n_exp=2.0)
    expected = math.sqrt(ch.path_loss(10.0, 1.0, 2.0) * ch.path_loss(20.0, 1.0, 2.0))
    assert np.allclose(v, expected * np.ones(12), rtol=1e-12, atol=0.0)


def test_g_multipath_frequency_power_and_selectivity() -> None:
    import channel as ch
    L, K = 8, 64
    p = np.exp(-np.arange(L) / 2.0)
    p = p / p.sum()
    rng = np.random.default_rng(4242)
    acc = np.zeros(K)
    trials = 20000
    for _ in range(trials):
        H = ch.multipath_frequency(ch.multipath_taps(p, rng), K)
        acc += np.abs(H) ** 2
    mean_pow = acc / trials
    assert abs(mean_pow.mean() - 1.0) <= 0.02  # E|H_k|² = Σ p_l = 1
    one = ch.multipath_frequency(ch.multipath_taps(p, np.random.default_rng(1)), K)
    assert np.std(np.abs(one) ** 2) > 0.05  # chọn lọc tần số, không phẳng
