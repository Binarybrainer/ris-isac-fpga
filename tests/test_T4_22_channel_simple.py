"""Kiểm tra T4.22 (sim/channel_simple.py): clutter, PDP mũ, kênh radar tổng hợp.

Đây KHÔNG phải kiểm chứng 3GPP TR 38.901: mô hình đơn giản, mọi tham số [Giả định].
Seed cố định; Monte Carlo đủ lớn để sai số thống kê nhỏ hơn 3% với xác suất rất cao.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import channel_simple as simp  # noqa: E402

SEED = 22022
TOL = 0.03


def test_a_clutter_mean_total_power_matches_sigma2() -> None:
    # Hành vi: công suất clutter Monte Carlo (Σ_r |h|² trung bình theo m) so với σ_c².
    rng = np.random.default_rng(SEED)
    sigma2 = 2.5
    n_trials, n_c, n_range, n_sym = 4000, 8, 32, 16
    acc = 0.0
    for _ in range(n_trials):
        h = simp.clutter_slowtime(n_c, sigma2, n_range, n_sym, rng, doppler=0.0)
        acc += float(np.sum(np.abs(h) ** 2)) / n_sym
    mean_p = acc / n_trials
    assert abs(mean_p / sigma2 - 1.0) < TOL


def test_b_pdp_tap_power_matches_p_l() -> None:
    # Hành vi: E|h_l|² (Monte Carlo) so với p_l của PDP mũ, tap 0 là Rician với κ = 3.
    rng = np.random.default_rng(SEED)
    pdp = simp.exp_pdp(6, tau_step=1.5)
    taps = simp.multipath_taps(pdp, kappa=3.0, rng=rng, n_trials=200_000)
    p_mc = np.mean(np.abs(taps) ** 2, axis=0)
    rel = np.abs(p_mc / pdp - 1.0)
    assert np.all(rel < TOL), rel


def test_c_static_clutter_peaks_at_doppler_bin_zero() -> None:
    # Hành vi: với Doppler = 0, FFT theo ký hiệu đặt toàn bộ năng lượng vào bin Doppler 0.
    rng = np.random.default_rng(SEED)
    n_sym, n_range = 64, 32
    h = simp.clutter_slowtime(6, 1.0, n_range, n_sym, rng, doppler=0.0)
    power = np.abs(np.fft.fft(h, axis=0)) ** 2
    checked = 0
    for r in range(n_range):
        total = power[:, r].sum()
        if total <= 0.0:
            continue
        checked += 1
        assert int(np.argmax(power[:, r])) == 0
        assert power[0, r] / total > 1.0 - 1e-9
    assert checked > 0


def test_d_nonzero_doppler_moves_peak_to_expected_bin() -> None:
    # Hành vi: Doppler f = 5/M (không jitter) đẩy đỉnh FFT về bin 5.
    rng = np.random.default_rng(SEED)
    n_sym, n_range = 64, 32
    h = simp.clutter_slowtime(4, 1.0, n_range, n_sym, rng, doppler=5.0 / n_sym)
    power = np.abs(np.fft.fft(h, axis=0)) ** 2
    r = int(np.argmax(power.sum(axis=0)))
    assert int(np.argmax(power[:, r])) == 5


def test_e_radar_channel_target_only_when_no_clutter() -> None:
    # Hành vi: không clutter, mục tiêu biên độ 1 ở bin 3 với Doppler 2/M; các bin khác bằng 0.
    n_sym, n_range = 16, 8
    h0 = np.zeros((n_sym, n_range), dtype=complex)
    h = simp.radar_channel(h0, 1.0, target_bin=3, target_doppler=2.0 / n_sym)
    assert np.allclose(np.abs(h[:, 3]), 1.0, atol=1e-12)
    others = np.delete(h, 3, axis=1)
    assert np.allclose(others, 0.0, atol=1e-12)
    phase = np.angle(h[:, 3] * np.exp(-1j * 2.0 * np.pi * 2.0 * np.arange(n_sym) / n_sym))
    assert np.allclose(phase, 0.0, atol=1e-9)
