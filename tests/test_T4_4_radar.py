"""Kiem tra T4.4: sim/radar.py (echo OFDM, ban do RD, CA-CFAR 2D)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import radar as rd  # noqa: E402
from waveform import qam_map  # noqa: E402

K = 256
M = 32
TRUE_TAU, TRUE_DOP = 37, 5  # bin nguyen: khong ro ri pho


def _tx(seed: int = 1) -> np.ndarray:
    bits = np.random.default_rng(seed).integers(0, 2, 2 * M * K)
    return qam_map(bits, 4).reshape(M, K)


def test_rd_peak_at_true_bins_noiseless() -> None:
    X = _tx()
    RD = rd.range_doppler_map(rd.simulate_echo(X, [(1.0, TRUE_TAU, TRUE_DOP)]), X)
    P = np.abs(RD)
    assert np.unravel_index(np.argmax(P), P.shape) == (TRUE_DOP, TRUE_TAU)
    # Bien do dinh = M*|a| theo cong thuc (IFFT 1/K, FFT khong chuan hoa theo M)
    assert P[TRUE_DOP, TRUE_TAU] == pytest.approx(M, rel=1e-9)
    off = P.copy()
    off[TRUE_DOP, TRUE_TAU] = 0.0
    assert off.max() < 1e-9 * M


def test_negative_doppler_wraps_to_M_minus_bin() -> None:
    X = _tx()
    RD = rd.range_doppler_map(rd.simulate_echo(X, [(1.0, TRUE_TAU, -3)]), X)
    assert np.unravel_index(np.argmax(np.abs(RD)), (M, K)) == (M - 3, TRUE_TAU)


def test_cfar_detects_only_true_peak_high_snr() -> None:
    X = _tx()
    Y = rd.simulate_echo(X, [(1.0, TRUE_TAU, TRUE_DOP)], snr_db=10, rng=np.random.default_rng(7))
    P = np.abs(rd.range_doppler_map(Y, X)) ** 2
    mask, _ = rd.ca_cfar_2d(P, pfa=1e-6, guard=(1, 1), train=(4, 4))
    assert rd.detections(mask) == [(TRUE_DOP, TRUE_TAU)]


def test_cfar_noise_only_few_false_alarms() -> None:
    # Ky vong bao dong nham ~ Pfa * so o = 1e-6 * 8192 ~ 0.008 (truoc khi lay cuc dai cuc bo)
    X = _tx()
    Y = rd.simulate_echo(X, [(0.0, 0, 0)], snr_db=0, rng=np.random.default_rng(7))
    P = np.abs(rd.range_doppler_map(Y, X)) ** 2
    mask, _ = rd.ca_cfar_2d(P, pfa=1e-6, guard=(1, 1), train=(4, 4))
    assert rd.detections(mask) == []


def test_cfar_alpha_matches_pfa_formula() -> None:
    n_train = (2 * 4 + 1) ** 2 - (2 * 1 + 1) ** 2
    alpha = rd.ca_cfar_alpha(n_train, 1e-6)
    assert (1 + alpha / n_train) ** (-n_train) == pytest.approx(1e-6, rel=1e-9)


def test_seed_reproducible() -> None:
    X = _tx()
    a = rd.range_doppler_map(rd.simulate_echo(X, [(1.0, TRUE_TAU, TRUE_DOP)], 5, np.random.default_rng(3)), X)
    b = rd.range_doppler_map(rd.simulate_echo(X, [(1.0, TRUE_TAU, TRUE_DOP)], 5, np.random.default_rng(3)), X)
    assert np.array_equal(a, b)


def test_bins_to_physical_formula_only() -> None:  # kiểm công thức đã viết, không kiểm vật lý độc lập
    R, v = rd.bins_to_physical(TRUE_TAU, TRUE_DOP, K, M, delta_f=1e6, T_s=1e-5, f_c=1e9)
    assert R == pytest.approx(rd.C_LIGHT * TRUE_TAU / (K * 1e6) / 2)
    assert v == pytest.approx((rd.C_LIGHT / 1e9) * (TRUE_DOP / (M * 1e-5)) / 2)


def test_physical_echo_peak_matches_bins_and_roundtrip() -> None:
    X = _tx()
    dF, Ts, fc = 1e6, 1e-5, 1e9
    R, v = rd.bins_to_physical(TRUE_TAU, TRUE_DOP, K, M, dF, Ts, fc)
    Y = rd.simulate_echo_physical(X, [(1.0, R, v)], dF, Ts, fc)
    P = np.abs(rd.range_doppler_map(Y, X))
    assert np.unravel_index(np.argmax(P), P.shape) == (TRUE_DOP, TRUE_TAU)
    n_tau, n_d = rd.physical_to_bins(R, v, dF, Ts, fc, K, M)
    assert n_tau == pytest.approx(TRUE_TAU, rel=1e-12)
    assert n_d == pytest.approx(TRUE_DOP, rel=1e-12)


def test_physical_echo_fractional_peak_at_nearest_bin() -> None:  # chỉ kiểm bin nguyên gần nhất, không đo sai số
    X = _tx()
    dF, Ts, fc = 1e6, 1e-5, 1e9
    R, v = rd.bins_to_physical(37.4, 5.3, K, M, dF, Ts, fc)
    Y = rd.simulate_echo_physical(X, [(1.0, R, v)], dF, Ts, fc)
    P = np.abs(rd.range_doppler_map(Y, X))
    # Muc tieu o bin thap phan: dinh nam o bin nguyen gan nhat (sai so <= 0,5 bin = gioi han luoi)
    assert np.unravel_index(np.argmax(P), P.shape) == (5, 37)
