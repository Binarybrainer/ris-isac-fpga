"""Kiem tra T4.25: sim/pilot_error.py (sai so uoc luong kenh tu pilot co nhieu). Seed co dinh.

Ghi chu:
  - MSE LS ly thuyet: cong thuc VIET TAY trong test (khong goi pilot_error.ls_mse_theory hay mse_ls_theory cua run_sweep):
    pilot |x|^2 deu tren {0,5; 1; 2} -> E[1/|x|^2] = (2 + 1 + 0,5)/3 = 7/6, MSE = sigma2 * 7/6. Monte Carlo do tu
    sinh pilot/nhieu/LS rieng cua test; sai so tuong doi <= 5% la [Giả định] (sai so thong ke ~ 1%).
  - MMSE dung prior PDP oracle (biet truoc), nen chi la can tren hieu suat thuc te.
  - Nguong suy giam do loi (-3 dB o SNR -5 dB, -0,1 dB o 30 dB) la [Giả định]: KHONG co nguon ben ngoai va khong co
    bang chung la dat truoc khi xem so do; chi la nguong long, an toan so voi so do thuc (-7,2 dB va -0,006 dB, seed 1,
    400 trial). Xap xi tay L ~ 1/(1 + MSE_LS) cho -6,7 dB o -5 dB (do duoc -7,2 dB: xap xi duoc tinh gan dung, khong dung
    lam nguong).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import pilot_error as pe  # noqa: E402

SEED = 1
TRIALS = 400
SNR_TEST = [-5.0, 0.0, 10.0, 20.0]


def _sweep():
    return {r["snr_db"]: r for r in pe.run_sweep(SNR_TEST + [30.0], trials=TRIALS, seed=SEED)}


def test_ls_mse_matches_formula_monte_carlo() -> None:
    # Cong thuc doc lap viet tay: MSE_LS = sigma2 * E[1/|x|^2] = sigma2 * 7/6 (|x|^2 deu tren {0,5; 1; 2}).
    # Sinh pilot, nhieu va LS (h = y/x) ngay trong test; khong dung mse_ls_theory cua run_sweep. Nguong 5% [Giả định].
    rng = np.random.default_rng(SEED)
    K, T = 64, 400
    for snr in SNR_TEST:
        s2 = 10.0 ** (-snr / 10.0)
        p = np.sqrt(rng.choice([0.5, 1.0, 2.0], size=(T, K)))
        x = p * np.exp(1j * rng.uniform(0.0, 2 * np.pi, size=(T, K)))
        H = (rng.standard_normal((T, K)) + 1j * rng.standard_normal((T, K))) / np.sqrt(2.0)
        n = np.sqrt(s2 / 2.0) * (rng.standard_normal((T, K)) + 1j * rng.standard_normal((T, K)))
        h_ls = (x * H + n) / x
        mse = np.mean(np.abs(h_ls - H) ** 2)
        theory = s2 * 7.0 / 6.0
        assert abs(mse - theory) / theory <= 0.05, (snr, mse, theory)


def test_mmse_not_worse_than_ls_low_snr() -> None:
    # Cung seed, cung pilot va nhieu cho ca LS va MMSE: MMSE khong lon hon LS o SNR thap.
    rows = _sweep()
    for snr in (-5.0, 0.0):
        assert rows[snr]["mse_mmse"] <= rows[snr]["mse_ls"], snr


def test_ls_mse_grows_as_pilot_snr_drops() -> None:
    rows = _sweep()
    mse = [rows[s]["mse_ls"] for s in sorted(SNR_TEST)]  # tang SNR -> MSE giam
    assert all(a > b for a, b in zip(mse, mse[1:]))


def test_gain_loss_small_at_high_snr_large_at_low_snr() -> None:
    # Nguong [Giả định] (khong nguon, khong ro dat truoc hay sau): 30 dB -> suy giam > -0,1 dB; -5 dB -> LS < -3 dB.
    # Xap xi tay 1/(1 + MSE_LS) cho ~ -6,7 dB o -5 dB; do thuc (seed 1) -7,2 dB.
    rows = _sweep()
    assert rows[30.0]["loss_ls_db"] > -0.1
    assert rows[-5.0]["loss_ls_db"] < -3.0


def test_gain_loss_monotone_and_mmse_better_than_ls() -> None:
    rows = _sweep()
    losses = [rows[s]["loss_ls_db"] for s in sorted(SNR_TEST)]  # tang SNR -> suy giam nho hon
    assert all(a <= b for a, b in zip(losses, losses[1:]))
    for snr in (-5.0, 0.0, 10.0):
        assert rows[snr]["loss_mmse_db"] >= rows[snr]["loss_ls_db"], snr


def test_mrt_gain_loss_metric_behavior() -> None:
    # Hanh vi cua dinh nghia: bang 0 khi uoc luong ∝ kenh (ke ca doi dau); luon <= 0.
    rng = np.random.default_rng(SEED)
    H = rng.standard_normal(16) + 1j * rng.standard_normal(16)
    assert np.isclose(pe.mrt_gain_loss_db(H, H), 0.0, atol=1e-12)
    assert np.isclose(pe.mrt_gain_loss_db(H, -2.5 * H), 0.0, atol=1e-12)
    Hn = H + 0.3 * (rng.standard_normal(16) + 1j * rng.standard_normal(16))
    assert pe.mrt_gain_loss_db(H, Hn) <= 0.0
