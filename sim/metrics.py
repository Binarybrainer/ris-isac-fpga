"""Các metric đánh giá cho mô phỏng RIS-assisted OFDM-ISAC (T4.6).

Đơn vị từng metric:
- ber(): tỉ lệ bit sai, không thứ nguyên (0..1).
- evm_percent(): EVM RMS, đơn vị %, chuẩn hóa theo công suất tham chiếu.
- rate(): tốc độ bit trung bình trên subcarrier, bit/s/Hz (γ tuyến tính, không phải dB).
- rmse(): đơn vị của đại lượng đầu vào (ví dụ m cho range, s cho trễ).
- pd_gaussian(): xác suất phát hiện P_d, không thứ nguyên (0..1).
  Mô hình đơn giản: phát hiện một mẫu với ngưỡng Gauss, KHÔNG phải CA-CFAR.
- crb_delay(): CRB của ước lượng trễ, đơn vị s² (β² [Hz²], γ_tot không thứ nguyên).

Không import từ module khác trong sim/.
"""

from __future__ import annotations

import math

import numpy as np


def ber(bits_hat, bits) -> float:
    """Tỉ lệ bit sai (không thứ nguyên)."""
    b_hat = np.asarray(bits_hat)
    b = np.asarray(bits)
    if b_hat.shape != b.shape:
        raise ValueError("bits_hat và bits phải cùng kích thước")
    if b.size == 0:
        raise ValueError("mảng bit rỗng")
    return float(np.mean(b_hat != b))


def evm_percent(s_hat, s_ref) -> float:
    """EVM RMS theo %: 100 * sqrt(Σ|ŝ-s|² / Σ|s|²)."""
    s_h = np.asarray(s_hat, dtype=complex)
    s_r = np.asarray(s_ref, dtype=complex)
    if s_h.shape != s_r.shape:
        raise ValueError("s_hat và s_ref phải cùng kích thước")
    p_ref = np.sum(np.abs(s_r) ** 2)
    if p_ref <= 0:
        raise ValueError("công suất tham chiếu bằng 0")
    return float(100.0 * math.sqrt(np.sum(np.abs(s_h - s_r) ** 2) / p_ref))


def rate(gamma) -> float:
    """Tốc độ (1/K) Σ log2(1+γ_k), bit/s/Hz; γ là SNR tuyến tính."""
    g = np.asarray(gamma, dtype=float)
    if np.any(g < 0):
        raise ValueError("γ phải không âm (tuyến tính)")
    return float(np.mean(np.log2(1.0 + g)))


def rmse(est, true) -> float:
    """Căn bậc hai sai số bình phương trung bình, đơn vị của đầu vào."""
    e = np.asarray(est, dtype=float)
    t = np.asarray(true, dtype=float)
    if e.shape != t.shape:
        raise ValueError("est và true phải cùng kích thước")
    return float(np.sqrt(np.mean((e - t) ** 2)))


def Q(x: float) -> float:
    """Hàm Q Gauss: Q(x) = erfc(x/√2)/2."""
    return 0.5 * math.erfc(float(x) / math.sqrt(2.0))


def Q_inv(p: float, lo: float = -40.0, hi: float = 40.0, tol: float = 1e-13) -> float:
    """Nghịch đảo Q bằng bisection (Q giảm đơn điệu), p trong (0, 1)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p phải nằm trong (0, 1)")
    a, b = lo, hi
    for _ in range(300):
        m = 0.5 * (a + b)
        if Q(m) > p:
            a = m
        else:
            b = m
        if b - a < tol:
            break
    return 0.5 * (a + b)


def pd_gaussian(snr_lin, pfa):
    """P_d = Q(Q⁻¹(P_fa) − sqrt(SNR)), SNR tuyến tính, mô hình một mẫu Gauss.

    Nhận số vô hướng hoặc mảng SNR. Với SNR=0 thì P_d = P_fa.
    """
    if not 0.0 < pfa < 1.0:
        raise ValueError("pfa phải nằm trong (0, 1)")
    thr = Q_inv(pfa)
    snr = np.asarray(snr_lin, dtype=float)
    if np.any(snr < 0):
        raise ValueError("SNR tuyến tính phải không âm")
    out = np.vectorize(lambda s: Q(thr - math.sqrt(s)))(snr)
    return float(out) if out.ndim == 0 else out


def crb_delay(gamma_tot, beta2) -> float:
    """CRB_τ = 1 / (8π² β² γ_tot), đơn vị s² (β² [Hz²], γ_tot không thứ nguyên).

    Nguồn: Liu et al. (2022), JSAC, DOI 10.1109/jsac.2022.3156632, Eq. (23), tr. 14–15
    (đối chiếu dạng 1/(8π² B_rms² γ) từ bản PDF P19; β² ứng với B_rms²).
    """
    if gamma_tot <= 0 or beta2 <= 0:
        raise ValueError("γ_tot và β² phải dương")
    return float(1.0 / (8.0 * math.pi ** 2 * beta2 * gamma_tot))
