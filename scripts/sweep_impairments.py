"""Quét mức sai lệch RIS (T4.20): sai lệch pha σ, độ sâu biên độ d, và lệch δ hai trạng thái.

Chạy: ./.venv/bin/python scripts/sweep_impairments.py
- Seed cố định, N = 16 cell, M = 20000 lần Monte Carlo mỗi điểm (phần pha và biên độ).
- Công suất căn pha: |E[S]|²/|S0|² so với lý thuyết exp(−σ²).
- Biên độ: E[Σa/N] và E[(Σa/N)²] so với (1 − d/2) và (1 − d/2)² + d²/(12N).
- Hai trạng thái: δ ∈ DELTAS_DEG, M_DELTA = 200000 bit ngẫu nhiên (seed cố định),
  đo |E[v·x]| với x là mã ±1 lý tưởng, so với two_state_gain(δ) = |cos(δ/2)|.
- Ngưỡng 2% là ngưỡng đặt trước do PM chốt; không chọn theo số đo.
- In bảng ra stdout, không ghi file.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import impairments as imp  # noqa: E402
import ris  # noqa: E402

SEED = 20260
N = 16
M = 20000
TOL = 0.02
SIGMAS_DEG = (5.0, 10.0, 20.0)
DEPTHS = (0.2, 0.5, 1.0)
DELTAS_DEG = (0.0, 10.0, 20.0)
M_DELTA = 200000


def phase_rows() -> list[tuple]:
    rng = np.random.default_rng(SEED)
    rows = []
    for sdeg in SIGMAS_DEG:
        sigma = math.radians(sdeg)
        g = rng.standard_normal(N) + 1j * rng.standard_normal(N)
        h = rng.standard_normal(N) + 1j * rng.standard_normal(N)
        phi = np.exp(-1j * np.angle(g * h))
        S0 = ris.apply_ris(phi, g, h)
        c = g * h * phi
        eps = rng.normal(0.0, sigma, size=(M, N))
        S = (c * np.exp(1j * eps)).sum(axis=1)
        measured = abs(S.mean()) ** 2 / abs(S0) ** 2
        theory = math.exp(-sigma**2)
        rows.append((sdeg, theory, measured, abs(measured - theory) / theory))
    return rows


def amplitude_rows() -> list[tuple]:
    rng = np.random.default_rng(SEED + 1)
    rows = []
    for d in DEPTHS:
        a = 1.0 - d * rng.uniform(0.0, 1.0, size=(M, N))
        gain = a.mean(axis=1)
        th_mean = 1.0 - d / 2.0
        th_pow = th_mean**2 + d**2 / (12.0 * N)
        me_mean = gain.mean()
        me_pow = np.mean(gain**2)
        rows.append((d, th_mean, me_mean, abs(me_mean - th_mean) / th_mean,
                     th_pow, me_pow, abs(me_pow - th_pow) / th_pow))
    return rows


def delta_rows() -> list[tuple]:
    # M_DELTA bit ngẫu nhiên, chia thành K = M_DELTA/N lần thử, mỗi lần N cell (N = 16).
    rng = np.random.default_rng(SEED + 2)
    K = M_DELTA // N
    theta = rng.uniform(-10.0, 10.0, size=(K, N))
    ideal = ris.quantized_unit_phasors(theta, 1).real  # mã ±1 lý tưởng, shape (K, N)
    rows = []
    for ddeg in DELTAS_DEG:
        delta = math.radians(ddeg)
        acc = 0.0 + 0.0j
        for k in range(K):
            v = imp.impaired_reflection(theta[k], 1, delta=delta, rng=rng)
            acc += np.sum(v * ideal[k])
        measured = abs(acc) / (K * N)
        theory = imp.two_state_gain(delta)
        rows.append((ddeg, theory, measured, abs(measured - theory) / theory))
    return rows


def main() -> None:
    print(f"seed={SEED} N={N} M={M} ngưỡng={TOL*100:.0f}% (PM đặt trước)")
    print("\nSai lệch pha (công suất căn pha)")
    print(f"{'σ(deg)':>7} {'lý thuyết exp(-σ²)':>19} {'đo':>10} {'sai số tương đối':>17} {'đạt':>5}")
    for sdeg, th, me, err in phase_rows():
        print(f"{sdeg:7.1f} {th:19.6f} {me:10.6f} {err:17.4%} {'OK' if err <= TOL else 'FAIL':>5}")
    print("\nBiên độ không đều (độ lợi trung bình và công suất)")
    print(f"{'d':>5} {'LT E[g]':>9} {'đo E[g]':>9} {'err E[g]':>9} "
          f"{'LT E[g²]':>10} {'đo E[g²]':>10} {'err E[g²]':>10} {'đạt':>5}")
    for d, tm, mm, em, tp, mp, ep in amplitude_rows():
        ok = em <= TOL and ep <= TOL
        print(f"{d:5.2f} {tm:9.6f} {mm:9.6f} {em:9.4%} "
              f"{tp:10.6f} {mp:10.6f} {ep:10.4%} {'OK' if ok else 'FAIL':>5}")
    print(f"\nHai trạng thái, δ lệch khỏi π (M={M_DELTA}; độ lợi |E[v·x]| so với |cos(δ/2)|)")
    print(f"{'δ(deg)':>7} {'lý thuyết |cos(δ/2)|':>21} {'đo':>10} {'sai số tương đối':>17} {'đạt':>5}")
    for ddeg, th, me, err in delta_rows():
        print(f"{ddeg:7.1f} {th:21.6f} {me:10.6f} {err:17.4%} {'OK' if err <= TOL else 'FAIL':>5}")


if __name__ == "__main__":
    main()
