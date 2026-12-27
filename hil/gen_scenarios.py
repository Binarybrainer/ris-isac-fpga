"""Sinh 1000 kịch bản đầu vào cho kiểm tra RTL-vs-mô hình (T7.3).

Mỗi kịch bản i gồm: khung OFDM M ký hiệu × K subcarrier (QPSK hoặc 16-QAM, theo
sim/waveform.py); kênh RIS cascade Rician + đa đường (sim/channel.py); pha RIS b-bit
(sim/ris.py); nhiễu theo SNR ngẫu nhiên. Dữ liệu được lượng tử hóa thành số nguyên có
dấu W_IN bit, F_IN bit phần thập phân (Q(W_IN-F_IN).F_IN), làm tròn kiểu
floor(x*2^F + 0.5) và bão hòa (saturate).

Mọi tham số ghi [Giả định] cho đến khi T5.5 chốt độ rộng bit; chưa đối chiếu được với RTL.
Seed: kịch bản i dùng np.random.SeedSequence([SEED, i]) nên tái lập độc lập thứ tự.
Chạy: ~/ris-isac-fpga/.venv/bin/python hil/gen_scenarios.py
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim.channel import (  # noqa: E402
    los_geometry,
    multipath_taps,
    path_loss,
    rician,
    upa_steering,
)
from sim.ris import apply_ris, quantized_unit_phasors  # noqa: E402
from sim.waveform import CP_DEFAULT, K_DEFAULT, ofdm_demod, ofdm_mod, qam_map  # noqa: E402

PARAMS = {
    "seed": 20261227,               # [Giả định]
    "n_scenarios": 1000,            # PLAN T7.3
    "M": 4,                         # [Giả định] số ký hiệu OFDM mỗi kịch bản
    "K": K_DEFAULT,                 # sim/waveform.py
    "cp_len": CP_DEFAULT,           # sim/waveform.py
    "orders": [4, 16],              # QPSK, 16-QAM (chọn ngẫu nhiên theo kịch bản)
    "b_ris": 2,                     # [Giả định] bit pha RIS
    "nx": 4,                        # [Giả định] UPA 4x4 = 16 cell
    "nz": 4,
    "wavelength": 0.1,              # [m] [Giả định]
    "p_tx": [10.0, -20.0, 2.0],     # [m] [Giả định]
    "p_ris": [0.0, 0.0, 2.0],       # [m] [Giả định]
    "p_rx": [15.0, 30.0, 1.0],      # [m] [Giả định]
    "d0": 1.0,                      # [m] [Giả định]
    "n_exp": 2.2,                   # [Giả định] số mũ suy hao
    "kappa_db": 10.0,               # [Giả định] Rician K = 10 dB cho hai chặng
    "pdp": [0.6, 0.25, 0.1, 0.05],  # [Giả định] công suất đa đường, tổng 1
    "snr_db_range": [5.0, 25.0],    # [Giả định] SNR thu, phân bố đều
    "w_in": 16,                     # [Giả định] độ rộng bit đầu vào, chờ T5.5
    "f_in": 13,                     # [Giả định] bit phần thập phân, chờ T5.5
    "agc_target_peak": 0.5,         # [Giả định] đỉnh |Re|,|Im| của Y sau AGC
}

FIELDS = ("Y_q", "X_ref_q", "order", "phase_idx", "snr_db", "agc", "n_sat", "scenario_id")


def _quantize(v, w, f):
    lo = -(2 ** (w - 1))
    hi = 2 ** (w - 1) - 1
    q = np.floor(np.asarray(v, dtype=float) * (2.0 ** f) + 0.5)
    n_sat = int(np.count_nonzero((q < lo) | (q > hi)))
    dtype = np.int16 if w <= 16 else np.int32
    return np.clip(q, lo, hi).astype(dtype), n_sat


def _quantize_complex(z, w, f):
    z = np.asarray(z)
    re, s1 = _quantize(z.real, w, f)
    im, s2 = _quantize(z.imag, w, f)
    return np.stack([re, im], axis=-1), s1 + s2


def _one_scenario(i, P, geo):
    rng = np.random.default_rng(np.random.SeedSequence([P["seed"], i]))
    M, K, cp = P["M"], P["K"], P["cp_len"]
    nx, nz = P["nx"], P["nz"]
    N = nx * nz
    wl = P["wavelength"]
    kappa = 10.0 ** (P["kappa_db"] / 10.0)

    order = int(P["orders"][int(rng.integers(len(P["orders"])))])
    k = int(np.log2(order))
    bits = rng.integers(0, 2, M * K * k)
    X = qam_map(bits, order).reshape(M, K)

    levels = 2 ** P["b_ris"]
    step = 2.0 * np.pi / levels
    theta = rng.uniform(0.0, 2.0 * np.pi, N)
    phase_idx = np.mod(np.round(np.mod(theta, 2.0 * np.pi) / step), levels).astype(np.int64)
    phi = quantized_unit_phasors(theta, P["b_ris"])

    d1, az1, el1 = los_geometry(geo["p_ris"], geo["p_tx"])
    d2, az2, el2 = los_geometry(geo["p_ris"], geo["p_rx"])
    los_t = upa_steering(nx, nz, wl, az1, el1)
    los_g = upa_steering(nx, nz, wl, az2, el2)
    h_t = math.sqrt(path_loss(d1, P["d0"], P["n_exp"])) * rician(N, kappa, rng, los_t)
    g = math.sqrt(path_loss(d2, P["d0"], P["n_exp"])) * rician(N, kappa, rng, los_g)
    beta = apply_ris(phi, g, h_t)
    h_time = beta * multipath_taps(P["pdp"], rng)

    x = ofdm_mod(X, cp)
    y = np.stack([np.convolve(x[m], h_time)[: K + cp] for m in range(M)])
    p_sig = float(np.mean(np.abs(y) ** 2))
    snr_db = float(rng.uniform(*P["snr_db_range"]))
    sigma2 = p_sig * 10.0 ** (-snr_db / 10.0)
    noise = (rng.standard_normal(y.shape) + 1j * rng.standard_normal(y.shape)) * math.sqrt(sigma2 / 2.0)
    Y = ofdm_demod(y + noise, cp)

    peak = max(float(np.max(np.abs(Y.real))), float(np.max(np.abs(Y.imag))), 1e-30)
    agc = P["agc_target_peak"] / peak
    Yq, s_y = _quantize_complex(Y * agc, P["w_in"], P["f_in"])
    Xq, s_x = _quantize_complex(X, P["w_in"], P["f_in"])
    return Yq, Xq, order, phase_idx, snr_db, agc, s_y + s_x


def generate(n=None, params=None):
    """Trả về dict mảng cho n kịch bản (mặc định PARAMS['n_scenarios'])."""
    P = dict(PARAMS)
    if params is not None:
        P.update(params)
    n = P["n_scenarios"] if n is None else int(n)
    geo = {"p_tx": np.array(P["p_tx"], float), "p_ris": np.array(P["p_ris"], float),
           "p_rx": np.array(P["p_rx"], float)}
    dtype = np.int16 if P["w_in"] <= 16 else np.int32
    N = P["nx"] * P["nz"]
    ds = {
        "Y_q": np.zeros((n, P["M"], P["K"], 2), dtype),
        "X_ref_q": np.zeros((n, P["M"], P["K"], 2), dtype),
        "order": np.zeros(n, np.int16),
        "phase_idx": np.zeros((n, N), np.int8),
        "snr_db": np.zeros(n, np.float64),
        "agc": np.zeros(n, np.float64),
        "n_sat": np.zeros(n, np.int64),
        "scenario_id": np.arange(n, dtype=np.int32),
    }
    for i in range(n):
        Yq, Xq, order, pidx, snr, agc, nsat = _one_scenario(i, P, geo)
        ds["Y_q"][i] = Yq
        ds["X_ref_q"][i] = Xq
        ds["order"][i] = order
        ds["phase_idx"][i] = pidx
        ds["snr_db"][i] = snr
        ds["agc"][i] = agc
        ds["n_sat"][i] = nsat
    return ds


def dataset_sha256(ds):
    h = hashlib.sha256()
    for key in FIELDS:
        arr = np.ascontiguousarray(ds[key])
        h.update(key.encode())
        h.update(str(arr.dtype).encode())
        h.update(str(arr.shape).encode())
        h.update(arr.tobytes())
    return h.hexdigest()


def _git_state():
    """Trả về (git_head, dirty). dirty=True nếu repo còn thay đổi chưa commit (không che)."""
    try:
        head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, timeout=10, check=True).stdout.strip()
        st = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"],
                            capture_output=True, text=True, timeout=30, check=True).stdout
        return head, bool(st.strip())
    except Exception:
        return "unknown", None


def build_meta(P, ds):
    head, dirty = _git_state()
    n = int(len(ds["scenario_id"]))
    return {
        "seed": P["seed"],
        "n_scenarios": n,
        "scenario_rng": "np.random.default_rng(np.random.SeedSequence([seed, scenario_id]))",
        "params": {k: v for k, v in P.items()},
        "format": {
            "w_in": P["w_in"], "f_in": P["f_in"], "signed": True,
            "quantize": "floor(x*2^f_in + 0.5), saturate to [-2^(w-1), 2^(w-1)-1]",
            "layout_Y_q": "[scenario, M, K, 2] (I, Q), Y scaled by agc (per scenario)",
            "layout_X_ref_q": "[scenario, M, K, 2] (I, Q), transmitted symbols, unit power",
        },
        "fields": list(FIELDS),
        "status": "[Giả định] chờ T5.5 chốt độ rộng bit; chưa so sánh với RTL",
        "dataset_sha256": dataset_sha256(ds),
        "dataset_sha256_scope": ("hash nội dung các trường (tên, dtype, shape, bytes theo thứ tự FIELDS), "
                                 "KHÔNG phải hash file .npz"),
        "git_head": head,
        "dirty": dirty,  # True: repo còn thay đổi chưa commit lúc sinh; None: không xác định
    }


def main():
    P = dict(PARAMS)
    ds = generate(P["n_scenarios"], P)
    meta = build_meta(P, ds)
    out_dir = ROOT / "hil" / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    npz = out_dir / f"scenarios_seed{P['seed']}_n{P['n_scenarios']}.npz"
    np.savez(npz, **ds, meta_json=np.array(json.dumps(meta, ensure_ascii=False)))
    (out_dir / "manifest.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {npz} dataset_sha256={meta['dataset_sha256']} git_head={meta['git_head']} dirty={meta['dirty']} n={meta['n_scenarios']}")


if __name__ == "__main__":
    main()
