"""Kênh radar đơn giản cho ISAC (T4.22): đa đường PDP mũ, clutter, kênh radar tổng hợp theo bin.

KHÔNG PHẢI mô hình 3GPP TR 38.901 (tài liệu chưa kiểm trong repo, không có truy cập mạng).
Đây là mô hình đơn giản tự định nghĩa:
- Suy hao đường dẫn: (d0/d)^n, công suất tuyến tính.
- Đa đường: PDP mũ p_l ∝ exp(-l/τ_s), chuẩn hóa tổng bằng 1; tap 0 là Rician với hệ số K κ,
  các tap l ≥ 1 là Rayleigh. Pha LoS của tap 0 cố định theo tham số.
- Clutter: N_c phản xạ tại chỉ số range ngẫu nhiên, tổng công suất σ_c², pha Rayleigh CN,
  Doppler chuẩn hóa f (chu kỳ trên ký hiệu) cộng jitter Gauss tùy chọn; mặc định Doppler = 0.
Mọi tham số (κ, τ_s, N_c, σ_c², f) là [Giả định].

Đơn vị: công suất tuyến tính (không dB); biên độ không thứ nguyên, độ lợi công suất = |h|²;
chỉ số range là bin nguyên (không đơn vị); Doppler chuẩn hóa không thứ nguyên, cycles/symbol.
Ma trận kênh radar h ∈ C^{M×K}: hàng = ký hiệu chậm m, cột = range bin r.
Chỉ dùng numpy và math; không import module khác trong sim/.
"""

from __future__ import annotations

import math

import numpy as np


def exp_pdp(n_taps: int, tau_step: float) -> np.ndarray:
    """PDP mũ p_l = exp(-l/τ_s) / Σ exp(-l'/τ_s), l = 0..L-1; tổng bằng 1 (không thứ nguyên).

    tau_step: hằng số trễ theo đơn vị tap (không thứ nguyên, > 0).
    """
    if n_taps < 1:
        raise ValueError("n_taps phải ≥ 1")
    if tau_step <= 0.0:
        raise ValueError("tau_step phải dương")
    lags = np.arange(n_taps, dtype=float)
    p = np.exp(-lags / tau_step)
    return p / p.sum()


def path_loss(d: float, d0: float, n_exp: float) -> float:
    """Suy hao công suất tuyến tính (d0/d)^n_exp [giả định]; d, d0 [m], n_exp không thứ nguyên."""
    if d <= 0.0 or d0 <= 0.0:
        raise ValueError("d và d0 phải dương")
    return (d0 / d) ** n_exp


def multipath_taps(
    pdp, kappa: float, rng: np.random.Generator, n_trials: int = 1, los_phase: float = 0.0
) -> np.ndarray:
    """Tap đa đường h ∈ C^{n_trials×L}: h_l = sqrt(p_l)·(μ_l + s_l·w_l), w_l ~ CN(0,1).

    Tap 0: μ_0 = sqrt(κ/(κ+1))·e^{jφ}, s_0 = 1/sqrt(κ+1)  (Rician, K = κ) [giả định].
    Tap l ≥ 1: μ_l = 0, s_l = 1 (Rayleigh) [giả định].
    Công suất kỳ vọng: E|h_l|² = p_l với mọi l.
    """
    p = np.asarray(pdp, dtype=float)
    if p.ndim != 1 or p.size < 1 or np.any(p < 0.0) or not np.isclose(p.sum(), 1.0):
        raise ValueError("pdp phải là vector 1D không âm, tổng 1")
    if kappa < 0.0:
        raise ValueError("κ phải không âm")
    if n_trials < 1:
        raise ValueError("n_trials phải ≥ 1")
    n_taps = p.size
    w = (
        rng.standard_normal((n_trials, n_taps)) + 1j * rng.standard_normal((n_trials, n_taps))
    ) / math.sqrt(2.0)
    scale = np.ones(n_taps)
    scale[0] = 1.0 / math.sqrt(kappa + 1.0)
    mean = np.zeros(n_taps, dtype=complex)
    mean[0] = math.sqrt(kappa / (kappa + 1.0)) * complex(math.cos(los_phase), math.sin(los_phase))
    return np.sqrt(p)[None, :] * (mean[None, :] + scale[None, :] * w)


def clutter_slowtime(
    n_c: int,
    sigma2_c: float,
    n_range: int,
    n_sym: int,
    rng: np.random.Generator,
    doppler: float = 0.0,
    doppler_jitter: float = 0.0,
) -> np.ndarray:
    """Clutter h_c ∈ C^{n_sym×n_range} từ N_c phản xạ tại range bin ngẫu nhiên [giả định].

    Hệ số phức a_i ~ CN(0, σ_c²/N_c), tổng Σ_i E|a_i|² = σ_c² (công suất tổng, không thứ nguyên).
    Phản xạ i có Doppler f_i = doppler + doppler_jitter·N(0,1) (cycles/symbol); pha exp(j2π f_i m).
    Với doppler = 0 và jitter = 0, clutter là hằng số theo m (tĩnh).
    """
    if n_c < 1 or n_range < 1 or n_sym < 1:
        raise ValueError("n_c, n_range, n_sym phải ≥ 1")
    if sigma2_c < 0.0:
        raise ValueError("sigma2_c phải không âm")
    bins = rng.integers(0, n_range, size=n_c)
    gains = (
        rng.standard_normal(n_c) + 1j * rng.standard_normal(n_c)
    ) * math.sqrt(sigma2_c / (2.0 * n_c))
    freqs = doppler + doppler_jitter * rng.standard_normal(n_c)
    m = np.arange(n_sym, dtype=float)
    phase = np.exp(1j * 2.0 * np.pi * np.outer(m, freqs))  # (n_sym, n_c)
    contrib = phase * gains[None, :]
    h = np.zeros((n_sym, n_range), dtype=complex)
    for i in range(n_c):
        h[:, bins[i]] += contrib[:, i]
    return h


def radar_channel(
    h_clutter: np.ndarray,
    target_amp: complex,
    target_bin: int,
    target_doppler: float = 0.0,
    taps=None,
) -> np.ndarray:
    """Kênh radar tổng hợp h = h_mục_tiêu + h_clutter, shape (M, K) [đơn vị: biên độ không thứ nguyên].

    Mục tiêu: tại range bin target_bin, biên độ target_amp, Doppler target_doppler (cycles/symbol).
    taps (tùy chọn): đa đường tĩnh của mục tiêu, cộng tại target_bin + l (cắt ở biên K), không Doppler.
    """
    h = np.array(h_clutter, dtype=complex, copy=True)
    if h.ndim != 2:
        raise ValueError("h_clutter phải có shape (M, K)")
    n_sym, n_range = h.shape
    if not 0 <= target_bin < n_range:
        raise ValueError("target_bin ngoài [0, K)")
    m = np.arange(n_sym, dtype=float)
    h[:, target_bin] += complex(target_amp) * np.exp(1j * 2.0 * np.pi * target_doppler * m)
    if taps is not None:
        t = np.asarray(taps, dtype=complex).reshape(-1)
        for l, tap in enumerate(t):
            r = target_bin + l
            if r >= n_range:
                break
            h[:, r] += complex(target_amp) * tap
    return h
