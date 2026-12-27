"""Mo phong echo radar OFDM, ban do range-Doppler va CA-CFAR 2D (T4.4).

Quy uoc don vi va kich thuoc:
  - X[M, K]: ky hieu truyen da biet, M ky hieu OFDM, K subcarrier. Bat buoc |X| = 1 (QPSK).
  - Muc tieu i: (a_i, n_tau_i, n_d_i). a_i phuc, bien do echo (tham chieu |a| = 1).
    n_tau_i: tre vong tinh theo bin range, don vi 1/(K*delta_f).
    n_d_i:   Doppler tinh theo bin, don vi 1/(M*T_s). Chi so am duoc quy ve [0, M).
  - Echo trong mien tan so (CP du dai, tre < cp_len nen khong ISI):
        Y[m,k] = X[m,k] * H[m,k] + N[m,k]
        H[m,k] = sum_i a_i * exp(-j 2pi k n_tau_i / K) * exp(+j 2pi m n_d_i / M)
    N ~ CN(0, sigma2), sigma2 = 10^(-snr_db/10) (SNR tham chieu cho |a| = 1).
  - Uoc luong kenh radar: H_hat = Y / X. IFFT theo k cho range; FFT theo m cho Doppler.
    Ban do RD[d, n]: hang = bin Doppler, cot = bin range; dinh tai (n_d, n_tau) co bien do M*|a|.
  - Quan he vat ly (tre vong hai chieu):
        tau = n_tau / (K*delta_f),  R = c*tau/2
        f_D = n_d / (M*T_s),        v = lambda*f_D/2,  lambda = c/f_c
"""
import math

import numpy as np

C_LIGHT = 299_792_458.0


def simulate_echo(X, targets, snr_db=None, rng=None):
    """Sinh ma tran echo Y[M, K] tu ky hieu X[M, K] va danh sach muc tieu (a, n_tau, n_d)."""
    X = np.asarray(X, dtype=complex)
    if X.ndim != 2:
        raise ValueError("X phai co dang [M, K]")
    if not np.allclose(np.abs(X), 1.0):
        raise ValueError("radar T4.4 yeu cau |X| = 1 (QPSK)")
    M, K = X.shape
    m = np.arange(M)[:, None]
    k = np.arange(K)[None, :]
    H = np.zeros((M, K), dtype=complex)
    for a, n_tau, n_d in targets:
        H += a * np.exp(-2j * np.pi * k * n_tau / K) * np.exp(2j * np.pi * m * n_d / M)
    Y = X * H
    if snr_db is not None:
        if rng is None:
            rng = np.random.default_rng(0)
        sigma2 = 10.0 ** (-snr_db / 10.0)
        noise = rng.standard_normal((M, K)) + 1j * rng.standard_normal((M, K))
        Y = Y + math.sqrt(sigma2 / 2.0) * noise
    return Y


def range_doppler_map(Y, X):
    """Ban do RD phuc: H_hat = Y/X, IFFT theo k (range), FFT theo m (Doppler). Shape [M, K]."""
    Y = np.asarray(Y, dtype=complex)
    X = np.asarray(X, dtype=complex)
    if Y.shape != X.shape:
        raise ValueError("Y va X phai cung kich thuoc")
    if not np.allclose(np.abs(X), 1.0):
        raise ValueError("can |X| = 1 de chia")
    H_hat = Y / X
    return np.fft.fft(np.fft.ifft(H_hat, axis=1), axis=0)


def _box_sum(P, hr, hc):
    """Tong cua so [-hr..hr] x [-hc..hc] quanh moi o, bao cyclic (RD la luoi tuan hoan)."""
    out = np.zeros_like(P)
    for i in range(-hr, hr + 1):
        for j in range(-hc, hc + 1):
            out += np.roll(P, (i, j), axis=(0, 1))
    return out


def ca_cfar_alpha(n_train, pfa):
    """He so nguong CA-CFAR voi nhieu luat binh phuong (exponential):
    Pfa = (1 + alpha/N)^(-N)  =>  alpha = N * (Pfa^(-1/N) - 1)."""
    return n_train * (pfa ** (-1.0 / n_train) - 1.0)


def ca_cfar_2d(P, pfa, guard=(1, 1), train=(4, 4)):
    """CA-CFAR 2D tren cong suat P. guard/train: ban rong nua (hang, cot) cua vung bao ve va vung huan luyen.
    Tra ve (mask, nguong). Mask = P > nguong VA la cuc dai cuc bo 3x3 (chong cum)."""
    P = np.asarray(P, dtype=float)
    gr, gc = guard
    tr, tc = train
    if tr <= gr or tc <= gc:
        raise ValueError("vung huan luyen phai lon hon vung bao ve")
    n_train = (2 * tr + 1) * (2 * tc + 1) - (2 * gr + 1) * (2 * gc + 1)
    noise_sum = _box_sum(P, tr, tc) - _box_sum(P, gr, gc)
    thr = ca_cfar_alpha(n_train, pfa) * noise_sum / n_train
    local_max = np.ones(P.shape, dtype=bool)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if i == 0 and j == 0:
                continue
            local_max &= P >= np.roll(P, (i, j), axis=(0, 1))
    return (P > thr) & local_max, thr


def detections(mask):
    """Danh sach (chi so Doppler, chi so range) cua cac o duoc phat hien."""
    return [tuple(int(v) for v in idx) for idx in np.argwhere(mask)]


def bins_to_physical(n_tau, n_d, K, M, delta_f, T_s, f_c):
    """Doi bin -> (khoang cach R [m], van toc v [m/s]) theo cong thuc trong docstring."""
    tau = n_tau / (K * delta_f)
    R = C_LIGHT * tau / 2.0
    f_D = n_d / (M * T_s)
    v = (C_LIGHT / f_c) * f_D / 2.0
    return R, v


def physical_to_bins(R, v, delta_f, T_s, f_c, K, M):
    """Doi (R [m], v [m/s]) -> (n_tau, n_d) bin thap phan; nghich dao cua bins_to_physical."""
    n_tau = 2.0 * R * K * delta_f / C_LIGHT
    n_d = 2.0 * v * f_c * M * T_s / C_LIGHT
    return n_tau, n_d


def simulate_echo_physical(X, targets, delta_f, T_s, f_c, snr_db=None, rng=None):
    """Echo tu muc tieu vat ly targets = [(rcs_amp, R_m, v_mps), ...]; rcs_amp la bien do phan xa, khong thu nguyen.

    Chuyen sang bin bang physical_to_bins roi goi simulate_echo (cung mo hinh tre/Doppler).
    """
    X = np.asarray(X, dtype=complex)
    if X.ndim != 2:
        raise ValueError("X phai co dang [M, K]")
    M, K = X.shape
    bins = []
    for a, R, v in targets:
        n_tau, n_d = physical_to_bins(R, v, delta_f, T_s, f_c, K, M)
        bins.append((a, n_tau, n_d))
    return simulate_echo(X, bins, snr_db=snr_db, rng=rng)
