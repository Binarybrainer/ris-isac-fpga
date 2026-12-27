"""Sai so uoc luong kenh tu pilot co nhieu (T4.25). Chi doc sim/estimation.py.

Quy uoc:
  - Kenh: E|H_k|^2 = 1 (PDP chuan hoa). SNR pilot (dB): sigma2 = 10^(-snr_db/10).
  - Pilot x_k co |x_k|^2 thuoc {0,5; 1; 2} (khong thu nguyen), pha QPSK. Quan sat y = x H + n, E|n|^2 = sigma2.
  - LS: H_ls = y/x, sai so e = n/x. MSE ly thuyet = sigma2 * mean_k(1/|x_k|^2)  [cong thuc].
  - MMSE: dung prior bac hai oracle (PDP biet truoc), nen day la can tren hieu suat, khong kha thi thuc te.
  - Suy giam do loi (dinh nghia cua module, khong phai chuan): L = |<H, Hhat>|^2 / (||H||^2 ||Hhat||^2),
    gain_loss_db = 10 log10 L <= 0. La ti le do loi kieu MRT (trong so Hhat) so voi trong so H ly tuong,
    tinh tren vector K song mang.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estimation as est  # noqa: E402

PILOT_POWERS = np.array([0.5, 1.0, 2.0])  # |x_k|^2 duoc chon ngau nhien tu day


def sigma2_from_snr_db(snr_db):
    """Phuong sai nhieu pilot khi E|H_k|^2 = 1."""
    return 10.0 ** (-float(snr_db) / 10.0)


def make_pilots(K, rng):
    """Pilot QPSK, bien do^2 lay tu PILOT_POWERS."""
    p = np.sqrt(rng.choice(PILOT_POWERS, size=K))
    phase = np.exp(1j * (np.pi / 4 + np.pi / 2 * rng.integers(0, 4, size=K)))
    return p * phase


def ls_mse_theory(sigma2, x_p):
    """MSE LS ly thuyet cua mot vector pilot: sigma2 * mean(1/|x|^2)."""
    return sigma2 * float(np.mean(1.0 / np.abs(np.asarray(x_p)) ** 2))


def mrt_gain_loss_db(H, H_hat):
    """10 log10(|<H,Hhat>|^2 / (||H||^2 ||Hhat||^2)) <= 0; bang 0 khi Hhat ∝ H."""
    H = np.asarray(H, dtype=complex)
    Hh = np.asarray(H_hat, dtype=complex)
    num = np.abs(np.vdot(H, Hh)) ** 2
    den = np.sum(np.abs(H) ** 2) * np.sum(np.abs(Hh) ** 2)
    return 10.0 * np.log10(num / den)


def run_sweep(snr_db_list, K=64, L=8, decay=2.0, trials=400, seed=1):
    """Quet SNR pilot; moi dong: MSE LS (Monte Carlo), MSE LS ly thuyet, MSE MMSE, suy giam do loi (dB, trung binh)."""
    rng = np.random.default_rng(seed)
    R = est.freq_covariance(K, L, decay)
    rows = []
    for snr_db in snr_db_list:
        s2 = sigma2_from_snr_db(snr_db)
        mse_ls = mse_mm = th_ls = loss_ls = loss_mm = 0.0
        for _ in range(trials):
            H = est.draw_channel(K, L, decay, rng)
            x_p = make_pilots(K, rng)
            y_p = est.observe_pilot(H, x_p, s2, rng)
            h_ls = est.ls_estimate(y_p, x_p)
            h_mm = est.mmse_estimate(y_p, x_p, R, s2)
            mse_ls += np.mean(np.abs(h_ls - H) ** 2)
            mse_mm += np.mean(np.abs(h_mm - H) ** 2)
            th_ls += ls_mse_theory(s2, x_p)
            loss_ls += mrt_gain_loss_db(H, h_ls)
            loss_mm += mrt_gain_loss_db(H, h_mm)
        rows.append({
            "snr_db": float(snr_db),
            "mse_ls": mse_ls / trials,
            "mse_ls_theory": th_ls / trials,
            "mse_mmse": mse_mm / trials,
            "loss_ls_db": loss_ls / trials,
            "loss_mmse_db": loss_mm / trials,
        })
    return rows
