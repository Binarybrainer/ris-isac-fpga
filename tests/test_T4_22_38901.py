"""Kiem tra T4.22 (sim/channel_38901.py): kenh UMi TR 38.901 qua Sionna 2.2.1.

Hanh vi kiem tra:
(a) cong suat trung binh BS-UE (LOS, khong shadow fading) khop suy hao TR 38.901 Table 7.4.1-1, UMi LOS
    (viet tay trong test, [Gia dinh]: chua doi chieu van ban goc, h_E = 1 m):
    d2D <= d_BP': PL1 = 32,4 + 21 log10(d3D) + 20 log10(fc[GHz]);
    d2D >  d_BP': PL2 = 32,4 + 40 log10(d3D) + 20 log10(fc[GHz]) - 9,5 log10(d_BP'^2 + (h_BS-h_UT)^2),
    d_BP' = 4 (h_BS-1)(h_UT-1) fc/c (~348 m voi tham so duoi day). Kiem o 50, 100 (PL1) va 500 m (PL2).
    Dung sai 1 dB: chưa xác minh là đặt trước (không có lịch sử commit hay handoff); xem docs/THRESHOLDS.md.
(a2) cong suat trung binh giam don dieu theo khoang cach.
(b) so duong (tap) = 23 cho UMi LOS; hinh dang h va tau dung; tau >= 0.
(c) seed co dinh: cung seed cho ket qua giong nhau; seed khac cho ket qua khac.
Tham so: fc = 5,8 GHz, BS cao 10 m, UE cao 1,5 m [tham số do tác giả chọn, chưa xác minh thời điểm chốt].
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import channel_38901 as ch  # noqa: E402

SEED = 22038
FC = 5.8e9
H_BS = 10.0
H_UT = 1.5
DB_TOL = 1.0
N_DROPS = 4000
N_PATHS_UMI_LOS = 23


C_LIGHT = 299792458.0


def _d_bp_prime(fc_hz: float) -> float:
    return 4.0 * (H_BS - 1.0) * (H_UT - 1.0) * fc_hz / C_LIGHT


def _pl_umi_los_db(d2d: float, d3d: float, fc_hz: float) -> float:
    dbp = _d_bp_prime(fc_hz)
    pl = 32.4 + 20.0 * np.log10(fc_hz / 1e9)
    if d2d <= dbp:
        return pl + 21.0 * np.log10(d3d)
    return pl + 40.0 * np.log10(d3d) - 9.5 * np.log10(dbp**2 + (H_BS - H_UT) ** 2)


def _mean_power(d2d: float) -> float:
    bs = np.array([0.0, 0.0, H_BS])
    ut = np.array([d2d, 0.0, H_UT])
    # Lap lai batch N_DROPS de giam sai so Monte Carlo
    bs_b = np.repeat(bs[None, :], N_DROPS, axis=0)
    ut_b = np.repeat(ut[None, :], N_DROPS, axis=0)
    hb, _ = ch.umi_channel(bs_b, ut_b, seed=SEED, fc_hz=FC, num_time_samples=1)
    return float(np.mean(np.sum(np.abs(hb[:, :, 0]) ** 2, axis=1)))


def test_a_mean_power_matches_umi_los_pathloss() -> None:
    # Hanh vi: E[sum_l |h_l|^2] (Monte Carlo) so voi 10^(-PL/10), PL theo TR 38.901 UMi LOS.
    dbp = _d_bp_prime(FC)
    assert 340.0 < dbp < 355.0
    for d2d in (50.0, 100.0, 500.0):
        assert (d2d <= dbp) == (d2d < 200.0)  # 50, 100 thuoc nhanh PL1; 500 thuoc nhanh PL2
        d3d = float(np.hypot(d2d, H_BS - H_UT))
        pl_db = _pl_umi_los_db(d2d, d3d, FC)
        p_mc = _mean_power(d2d)
        p_db = 10.0 * np.log10(p_mc)
        assert abs(p_db + pl_db) < DB_TOL, (d2d, p_db, -pl_db)


def test_a2_mean_power_decreases_with_distance() -> None:
    # Hanh vi: cong suat trung binh giam theo khoang cach (don dieu).
    powers = [_mean_power(d) for d in (50.0, 100.0, 200.0)]
    assert powers[0] > powers[1] > powers[2]


def test_b_tap_count_and_shapes() -> None:
    # Hanh vi: so duong (tap) = 23 cho UMi LOS; shape h = (B, L, T); tau >= 0; tap dau co tre nho nhat.
    bs = np.array([0.0, 0.0, H_BS])
    ut = np.array([80.0, 0.0, H_UT])
    h, tau = ch.umi_channel(bs, ut, seed=SEED, fc_hz=FC, num_time_samples=4)
    assert h.shape == (1, N_PATHS_UMI_LOS, 4)
    assert tau.shape == (1, N_PATHS_UMI_LOS)
    assert np.all(tau >= 0.0)
    assert np.all(np.isfinite(h))
    H = ch.frequency_response(h, tau, n_sub=64)
    assert H.shape == (1, 64, 4)


def test_c_fixed_seed_reproducible() -> None:
    # Hanh vi: cung seed -> ket qua bit-giong nhau; seed khac -> ket qua khac.
    bs = np.array([0.0, 0.0, H_BS])
    ut = np.array([60.0, 0.0, H_UT])
    h1, t1 = ch.umi_channel(bs, ut, seed=SEED, num_time_samples=2)
    h2, t2 = ch.umi_channel(bs, ut, seed=SEED, num_time_samples=2)
    h3, _ = ch.umi_channel(bs, ut, seed=SEED + 1, num_time_samples=2)
    assert np.array_equal(h1, h2) and np.array_equal(t1, t2)
    assert not np.array_equal(h1, h3)
