"""Kiem tra T4.10: RMSE uoc luong tre (range) so voi CRB tre theo SNR.

Mo hinh: M=32 ky hieu, K=256 subcarrier, Δf = 1 (don vi chuan hoa), mot muc tieu tre 37,4 bin,
Doppler 5,3 bin (cung cau hinh T4.5). Echo tu sim/radar.simulate_echo, uoc luong tu
sim/estimation.estimate_range_doppler_zp (luoi min pad=8 + noi suy parabol).

CRB (sim/metrics.crb_delay, Liu et al. 2022 Eq. 23): CRB_tau = 1/(8 pi^2 beta^2 gamma_tot).
  - gamma_tot = M*K*10^(SNR/10): SNR tren moi mau (|a|=1, sigma2 = 10^(-SNR/10)), tong tren M*K mau.
  - beta^2 = phuong sai tap trung cua tan so subcarrier = (K^2-1)/12 * Δf^2  [GIA DINH: bien do
    phuc chua biet, nen dung phuong sai tap trung; neu coi bien do biet thi dung trung binh binh phuong].
  - Doi don vi: CRB va RMSE tre tinh bang giay: tau = n_tau/(K*Δf).

LUU Y TRUNG THUC ve thu tu thoi gian: bo uoc luong BAN DAU (estimate_range_doppler, luoi nguyen + parabol)
da bi doi sang estimate_range_doppler_zp SAU KHI thay thien lech (bias) cua no o SNR cao. Do do cac
nguong duoi day KHONG phai "dat truoc hoan toan": bo uoc luong da duoc chinh theo ket qua do. Chi
phan luoi SNR / so lan lap / seed la co dinh truoc khi do.
  - SNR luoi: -5, 0, 5, 10, 15, 20 dB; 200 lan lap moi SNR; seed make_rng("T4.10/snr<SNR>").
  - Kiem 1: RMSE >= 0,5*sqrt(CRB) [Gia dinh: he so 0,5 khong co nguon; la chan duoi de bat loi mo hinh
    vi uoc luong co thien lech nen khong bi chan cung boi CRB; duoi 0,5 lan la bat thuong].
  - Kiem 2: RMSE giam khi SNR tang: RMSE[i+1] <= 1,1*RMSE[i] [Gia dinh: 10 % la dem cho sai so Monte Carlo
    ~5 % voi 200 lan lap, khong co nguon], va RMSE o SNR cao nhat < RMSE o SNR thap nhat.
  - Kiem 3 (PLAN T4.10 "RMSE cham gan CRB o SNR cao"): voi SNR >= 15 dB, RMSE <= 2*sqrt(CRB). He so 2 lay
    tu tieu chi H8 trong PLAN ("RMSE <= 2*sqrt(CRB)"), ma chinh PLAN danh dau [Gia dinh]. Gia tri do duoc
    luc viet: ty so RMSE/sqrt(CRB) = 0,96-1,09 tren toan luoi SNR (chay `python tests/test_T4_10_rmse_crb.py`).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import estimation as est  # noqa: E402
import metrics as mt  # noqa: E402
import radar as rd  # noqa: E402
import repro  # noqa: E402

M, K = 32, 256
DELTA_F = 1.0
TAU_TRUE, DOP_TRUE = 37.4, 5.3  # bin thap phan
SNR_GRID_DB = (-5.0, 0.0, 5.0, 10.0, 15.0, 20.0)
N_TRIALS = 200
CRB_FLOOR = 0.5
MONO_SLACK = 1.1
NEAR_CRB_FACTOR = 2.0  # [Gia dinh] theo H8 trong PLAN
HIGH_SNR_DB = 15.0


def _wrap(err: float, period: float) -> float:
    return (err + period / 2.0) % period - period / 2.0


def _beta2() -> float:
    f = np.arange(K) * DELTA_F
    return float(np.var(f))  # phuong sai tap trung, Hz^2


def measure(snr_db: float) -> dict[str, float]:
    """RMSE tre (s) va CRB tre (s) o mot muc SNR, N_TRIALS lan lap, seed co dinh."""
    rng = repro.make_rng(f"T4.10/snr{snr_db:g}")
    errs = np.empty(N_TRIALS)
    for t in range(N_TRIALS):
        X = np.asarray(
            (rng.integers(0, 2, (M, K)) * 2 - 1 + 1j * (rng.integers(0, 2, (M, K)) * 2 - 1)) / math.sqrt(2.0)
        )
        Y = rd.simulate_echo(X, [(1.0, TAU_TRUE, DOP_TRUE)], snr_db=snr_db, rng=rng)
        _, n_hat = est.estimate_range_doppler_zp(Y, X)
        errs[t] = _wrap(n_hat - TAU_TRUE, K)
    rmse_s = float(np.sqrt(np.mean(errs ** 2))) / (K * DELTA_F)
    gamma_tot = M * K * 10.0 ** (snr_db / 10.0)
    crb_s = math.sqrt(mt.crb_delay(gamma_tot, _beta2()))
    return {"rmse_s": rmse_s, "crb_s": crb_s, "ratio": rmse_s / crb_s}


RESULTS = {snr: measure(snr) for snr in SNR_GRID_DB}


def test_rmse_not_far_below_crb() -> None:
    for snr, r in RESULTS.items():
        assert r["rmse_s"] >= CRB_FLOOR * r["crb_s"], (
            f"SNR {snr} dB: RMSE {r['rmse_s']:.3e} s < {CRB_FLOOR}·sqrt(CRB) {r['crb_s']:.3e} s; "
            "bat thuong: kiem tra gia dinh beta^2/gamma_tot hoac loi mo phong"
        )


def test_rmse_decreases_with_snr() -> None:
    rmse = [RESULTS[s]["rmse_s"] for s in SNR_GRID_DB]
    for a, b in zip(rmse, rmse[1:]):
        assert b <= MONO_SLACK * a, f"RMSE tang bat thuong: {a:.3e} -> {b:.3e}"
    assert rmse[-1] < rmse[0]


def test_rmse_near_crb_at_high_snr() -> None:
    high = [s for s in SNR_GRID_DB if s >= HIGH_SNR_DB]
    assert high
    for snr in high:
        r = RESULTS[snr]
        assert r["rmse_s"] <= NEAR_CRB_FACTOR * r["crb_s"], (
            f"SNR {snr} dB: RMSE/sqrt(CRB) = {r['ratio']:.3g} > {NEAR_CRB_FACTOR}"
        )


if __name__ == "__main__":  # bao cao so do, khong dung cho assert
    for s in SNR_GRID_DB:
        r = RESULTS[s]
        print(f"{s:6.1f} dB  RMSE={r['rmse_s']:.4e} s  sqrtCRB={r['crb_s']:.4e} s  ratio={r['ratio']:.3g}")
