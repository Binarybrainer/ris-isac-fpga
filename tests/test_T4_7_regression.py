"""Kiem tra T4.7: hoi quy seed co dinh cho chuoi mo phong sim/ (waveform, channel, ris, metrics).

Loai kiem tra:
  - test_golden_*: LOAI HOI QUY (regression). Gia tri golden nam o tests/golden/T4_7_golden.json,
    do scripts/gen_golden_T4_7.py sinh tu chinh run_chain() voi seed co dinh, roi khoa lai. Chung KHONG kiem tra tinh dung cua cong thuc;
    chung chi phat hien thay doi vo y trong ma khi sua code. Doi gia tri phai la quyet dinh co chu y.
  - test_behaviour_*: kiem tra hanh vi that (khong so voi chinh no): khoi phuc OFDM, BER = 0 khi
    khong nhieu, sai so luong tu hoa pha <= pi/2^b.

Tai lap: MASTER_SEED tu sim/repro.py; moi buoc dung nhan rieng qua repro.make_rng.
Cau hinh: QPSK, M=8 ky hieu, K=64 subcarrier, CP=16, kenh 8 tap PDP exp(-l/2), RIS N=16 pha b=2 bit,
SNR 10 dB (nhieu CN(0, sigma2) voi sigma2 = 10^(-SNR/10), Es = 1).
Tai sinh golden: ./.venv/bin/python scripts/gen_golden_T4_7.py
Dung sai golden: 1e-12 tuyet doi (so thuc, cung may va cung phien ban numpy).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import channel as ch  # noqa: E402
import estimation as est  # noqa: E402
import metrics as mt  # noqa: E402
import repro  # noqa: E402
import ris  # noqa: E402
import waveform as wf  # noqa: E402

M, K, CP = 8, 64, 16
ORDER = 4
L_TAPS, DECAY = 8, 2.0
N_RIS, B_BITS = 16, 2
SNR_DB = 10.0
TOL = 1e-12

# Golden luu o file tham chieu (PLAN T4.7), do scripts/gen_golden_T4_7.py sinh tu run_chain().
GOLDEN_PATH = ROOT / "tests" / "golden" / "T4_7_golden.json"


def load_golden() -> dict[str, float]:
    return json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))["values"]


def run_chain(snr_db: float | None = SNR_DB, seed: int = repro.MASTER_SEED) -> dict[str, float]:
    """Chay chuoi mo phong; snr_db=None thi khong them nhieu."""
    rng_bits = repro.make_rng("T4.7/bits", seed)
    bits = rng_bits.integers(0, 2, M * K * 2)
    X = wf.qam_map(bits, ORDER).reshape(M, K)

    p = np.exp(-np.arange(L_TAPS) / DECAY)
    p = p / p.sum()
    taps = ch.multipath_taps(p, repro.make_rng("T4.7/channel", seed))
    H = ch.multipath_frequency(taps, K)

    theta = repro.make_rng("T4.7/ris_phase", seed).uniform(0.0, 2.0 * np.pi, N_RIS)
    rng_ris = repro.make_rng("T4.7/ris_chan", seed)
    h_ris = ch.rayleigh(N_RIS, rng_ris)
    g_ris = ch.rayleigh(N_RIS, rng_ris)
    phi_q = ris.quantized_unit_phasors(theta, B_BITS)
    c_ideal = ris.apply_ris(np.exp(1j * theta), g_ris, h_ris)
    c_quant = ris.apply_ris(phi_q, g_ris, h_ris)

    # Kenh nhieu tan so: Y = X H + n (cung mo hinh theo subcarrier nhu T4.4/T4.5).
    if snr_db is None:
        Y = X * H
        sigma2 = 0.0
    else:
        sigma2 = 10.0 ** (-snr_db / 10.0)
        rng_n = repro.make_rng("T4.7/noise", seed)
        n = (rng_n.standard_normal((M, K)) + 1j * rng_n.standard_normal((M, K))) * math.sqrt(sigma2 / 2.0)
        Y = X * H + n

    X_hat = Y / H  # can bang gia dinh biet kenh (genie) cho phan du lieu
    bits_hat = wf.qam_demap(X_hat.ravel(), ORDER)

    # Uoc luong kenh LS tu pilot hang dau tien (|x_p| = 1 khi QPSK chuan hoa).
    rng_p = repro.make_rng("T4.7/pilot", seed)
    if sigma2 == 0.0:
        y_p = est.observe_pilot(H, X[0], 0.0, rng_p)
    else:
        y_p = est.observe_pilot(H, X[0], sigma2, rng_p)
    H_ls = est.ls_estimate(y_p, X[0])

    gamma = np.abs(H) ** 2 / (sigma2 if sigma2 > 0 else 1e-300)
    return {
        "ber": mt.ber(bits_hat, bits),
        "evm_pct": mt.evm_percent(X_hat, X),
        "rate_bps_hz": mt.rate(gamma),
        "rmse_ls_mag": mt.rmse(np.abs(H_ls), np.abs(H)),
        "ris_ratio": abs(c_quant) / abs(c_ideal),
    }


def test_golden_values_match_reference() -> None:
    golden = load_golden()
    assert golden, "golden rong: chay scripts/gen_golden_T4_7.py"
    got = run_chain()
    assert set(got) == set(golden)
    for key, ref in golden.items():
        assert abs(got[key] - ref) <= TOL, f"{key}: {got[key]!r} khac golden {ref!r}"


def test_behaviour_ofdm_roundtrip_exact() -> None:
    X = wf.qam_map(repro.make_rng("T4.7/rt", repro.MASTER_SEED).integers(0, 2, 2 * M * K), ORDER).reshape(M, K)
    back = wf.ofdm_demod(wf.ofdm_mod(X, cp_len=CP), cp_len=CP)
    assert np.max(np.abs(back - X)) < 1e-12


def test_behaviour_noiseless_chain_has_zero_ber() -> None:
    res = run_chain(snr_db=None)
    assert res["ber"] == 0.0
    assert res["evm_pct"] < 1e-9


def test_behaviour_ris_quantization_error_bounded() -> None:
    theta = repro.make_rng("T4.7/q_check", repro.MASTER_SEED).uniform(0.0, 2.0 * np.pi, 1000)
    phi_q = np.angle(ris.quantized_unit_phasors(theta, B_BITS))
    diff = np.angle(np.exp(1j * (phi_q - theta)))
    assert np.max(np.abs(diff)) <= np.pi / 2 ** B_BITS + 1e-12
