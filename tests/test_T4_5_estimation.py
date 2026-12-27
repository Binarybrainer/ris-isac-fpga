"""Kiem tra T4.5: sim/estimation.py (LS/MMSE, range-Doppler FFT).

Nguon nguong:
  - 0,5 bin (RD va goc): gioi han lam tron cua luoi FFT (ly thuyet); sai so thuc do ~0,23 bin.
    Cau hinh SNR 30 dB, 5 seed, M=32, K=256, N=16, luoi goc 64N la [Gia dinh] (chon tuy y, khong co nguon).
  - LS khong nhieu: atol 1e-12 la sai so lam tron so thuc [Gia dinh].
  - MMSE <= LS (SNR 0 dB, 300 lan lap, khong dem): dua tren ly thuyet MMSE toi uu ve MSE trung binh voi
    thong ke kenh dung; 300 lan va seed 11 la [Gia dinh]. Khong co nguong thong ke (khong 4*SE), nen co the
    nhay voi seed.
  - Test chi kiem estimate_range_doppler (luoi nguyen + parabol); estimate_range_doppler_zp duoc kiem o T4.10.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import estimation as est  # noqa: E402
import radar as rd  # noqa: E402
from waveform import qam_map  # noqa: E402

K_CH, L_CH, DECAY = 64, 8, 2.0


def _qpsk(n: int, seed: int) -> np.ndarray:
    return qam_map(np.random.default_rng(seed).integers(0, 2, 2 * n), 4)


def test_ls_noiseless_recovers_channel_exactly() -> None:
    H = est.draw_channel(K_CH, L_CH, DECAY, np.random.default_rng(3))
    x_p = _qpsk(K_CH, 4)
    assert np.allclose(est.ls_estimate(x_p * H, x_p), H, atol=1e-12)


def test_mmse_not_worse_than_ls_low_snr() -> None:
    rng = np.random.default_rng(11)
    R = est.freq_covariance(K_CH, L_CH, DECAY)
    sigma2 = 1.0  # SNR tham chieu 0 dB vi E|H_k|^2 = 1
    mse_ls = mse_mmse = 0.0
    trials = 300
    for t in range(trials):
        H = est.draw_channel(K_CH, L_CH, DECAY, rng)
        x_p = _qpsk(K_CH, 100 + t)
        y_p = est.observe_pilot(H, x_p, sigma2, rng)
        mse_ls += np.mean(np.abs(est.ls_estimate(y_p, x_p) - H) ** 2)
        mse_mmse += np.mean(np.abs(est.mmse_estimate(y_p, x_p, R, sigma2) - H) ** 2)
    assert mse_mmse / trials <= mse_ls / trials


def test_rd_error_below_half_bin_high_snr() -> None:
    M, K = 32, 256
    tau_true, dop_true = 37.4, 5.3  # bin thap phan, kiem tra sai so < 0,5 bin
    worst = 0.0
    for seed in range(5):
        X = qam_map(np.random.default_rng(seed).integers(0, 2, 2 * M * K), 4).reshape(M, K)
        Y = rd.simulate_echo(X, [(1.0, tau_true, dop_true)], snr_db=30, rng=np.random.default_rng(50 + seed))
        d_hat, n_hat = est.estimate_range_doppler(Y, X)
        e_d = abs((d_hat - dop_true + M / 2) % M - M / 2)
        e_n = abs((n_hat - tau_true + K / 2) % K - K / 2)
        worst = max(worst, e_d, e_n)
    assert worst < 0.5  # nửa bin: giới hạn làm tròn của lưới FFT; đo ~0,23 bin


def test_rd_integer_bin_without_refinement() -> None:
    M, K = 32, 256
    X = qam_map(np.random.default_rng(9).integers(0, 2, 2 * M * K), 4).reshape(M, K)
    Y = rd.simulate_echo(X, [(1.0, 37, 5)])
    assert est.estimate_range_doppler(Y, X, refine=False) == (5.0, 37.0)


def test_angle_fft_on_grid_error_below_half_bin() -> None:  # mục tiêu trùng bin nguyên, sai số đo do nhiễu
    N = 16
    G = 64 * N
    k_true = 153  # bin nguyên trên lưới G; sinθ = 2k/G
    sin_true = 2.0 * k_true / G
    n = np.arange(N)
    worst = 0.0
    for seed in range(5):
        rng = np.random.default_rng(70 + seed)
        noise = np.sqrt(10 ** (-30 / 10) / 2) * (rng.standard_normal(N) + 1j * rng.standard_normal(N))
        y = np.exp(1j * np.pi * n * sin_true) + noise  # ULA nửa bước sóng, SNR 30 dB
        err_bins = abs(est.estimate_angle_fft(y, grid=G) - sin_true) / (2.0 / G)
        worst = max(worst, err_bins)
    assert worst < 0.5  # nửa bin: giới hạn làm tròn của lưới FFT


def test_angle_fft_off_grid_refined_error() -> None:
    N = 16
    G = 64 * N
    sin_true = 2.0 * 153.37 / G  # lệch bin, ngoài lưới FFT
    n = np.arange(N)
    worst = 0.0
    for seed in range(5):
        rng = np.random.default_rng(90 + seed)
        noise = np.sqrt(10 ** (-30 / 10) / 2) * (rng.standard_normal(N) + 1j * rng.standard_normal(N))
        y = np.exp(1j * np.pi * n * sin_true) + noise  # ULA nửa bước sóng, SNR 30 dB
        err_bins = abs(est.estimate_angle_fft(y, grid=G) - sin_true) / (2.0 / G)
        worst = max(worst, err_bins)
    assert worst < 0.5  # tiêu chí đặt trước: dưới nửa bin sau nội suy
