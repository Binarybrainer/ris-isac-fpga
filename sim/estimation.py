"""Uoc luong kenh LS/MMSE tu pilot, uoc luong range-Doppler bang FFT (T4.5).

Quy uoc:
  - Pilot block: ky hieu pilot x_p[k], |x_p| = 1; y_p = x_p * H + n, n ~ CN(0, sigma2).
  - LS: H_ls = y_p / x_p; nhieu tren H_ls co phuong sai sigma2 / |x_k|^2.
  - MMSE voi prior bac hai da biet (oracle PDP): H_mmse = R (R + D)^{-1} H_ls,
    D = diag(sigma2 / |x_k|^2), R = E[H H^H] = F diag(p) F^H, F[k,l] = exp(-j2pi kl/K),
    p_l = cong suat tap l, PDP mu hinh hoa p_l ~ exp(-l/decay) (chuan hoa tong = 1).
  - Kenh tao bang taps h_l ~ CN(0, p_l), H = FFT(h, K) (zero-padding): E|H_k|^2 = sum p_l = 1.
  - Range/Doppler: lay RD tu radar.range_doppler_map, dinh = bin |RD| lon nhat,
    tinh chinh parabol (tuy chon) de co uoc luong duoi bin.
  - MUSIC: BO QUA trong T4.5 (ban A chi can FFT; ghi nhan de xem xet o buoc sau).
"""
import numpy as np

import radar as rd


def pdp(L, decay):
    """PDP mu hinh hoa exp(-l/decay), chuan hoa tong = 1."""
    p = np.exp(-np.arange(L) / decay)
    return p / p.sum()


def draw_channel(K, L, decay, rng):
    """Kenh tan so H[K] tu L tap CN(0, p_l)."""
    p = pdp(L, decay)
    taps = (rng.standard_normal(L) + 1j * rng.standard_normal(L)) * np.sqrt(p / 2.0)
    return np.fft.fft(taps, K)


def freq_covariance(K, L, decay):
    """R = E[H H^H] theo PDP mu hinh hoa, kich thuoc [K, K]."""
    p = pdp(L, decay)
    F = np.exp(-2j * np.pi * np.outer(np.arange(K), np.arange(L)) / K)
    return (F * p) @ F.conj().T


def observe_pilot(H, x_p, sigma2, rng):
    """y_p = x_p * H + n, n ~ CN(0, sigma2)."""
    K = H.size
    n = rng.standard_normal(K) + 1j * rng.standard_normal(K)
    return np.asarray(x_p) * H + np.sqrt(sigma2 / 2.0) * n


def ls_estimate(y_p, x_p):
    """Uoc luong LS theo tung subcarrier."""
    return np.asarray(y_p, dtype=complex) / np.asarray(x_p, dtype=complex)


def mmse_estimate(y_p, x_p, R, sigma2):
    """Uoc luong MMSE tien nghiem: R (R + D)^{-1} H_ls."""
    x_p = np.asarray(x_p, dtype=complex)
    H_ls = ls_estimate(y_p, x_p)
    D = np.diag(sigma2 / np.abs(x_p) ** 2)
    return R @ np.linalg.solve(R + D, H_ls)


def _parab_offset(left, center, right):
    den = left - 2.0 * center + right
    if den == 0:
        return 0.0
    return 0.5 * (left - right) / den


def estimate_range_doppler(Y, X, refine=True):
    """Uoc luong (n_d_hat, n_tau_hat) bin thap phan tu dinh |RD|; tra ve trong [0,M) x [0,K)."""
    RD = np.abs(rd.range_doppler_map(Y, X))
    M, K = RD.shape
    d, n = np.unravel_index(np.argmax(RD), RD.shape)
    d_hat, n_hat = float(d), float(n)
    if refine:
        d_hat += _parab_offset(RD[(d - 1) % M, n], RD[d, n], RD[(d + 1) % M, n])
        n_hat += _parab_offset(RD[d, (n - 1) % K], RD[d, n], RD[d, (n + 1) % K])
    return d_hat % M, n_hat % K


def estimate_angle_fft(y_snap, grid=None, refine=True):
    """Ước lượng sinθ bằng FFT theo phần tử anten ULA nửa bước sóng.

    Mô hình: y[n] = exp(j·π·n·sinθ)·s + nhiễu, n = 0..N-1, |s| = 1 (không đơn vị).
    Trả về sinθ_hat ∈ [-1, 1); bin k trên lưới G tương ứng sinθ = 2k/G.
    Lưới mặc định G = 64·N; đỉnh FFT lấy bin nguyên rồi nội suy parabol (refine=True) trên công suất.
    """
    y = np.asarray(y_snap, dtype=complex)
    N = y.size
    G = 64 * N if grid is None else int(grid)
    P = np.abs(np.fft.fft(y, G)) ** 2
    k = int(np.argmax(P))
    kf = float(k)
    if refine:
        kf += _parab_offset(P[(k - 1) % G], P[k], P[(k + 1) % G])
    if kf >= G / 2:
        kf -= G
    return 2.0 * kf / G



def estimate_range_doppler_zp(Y, X, pad=8, refine=True):
    """Uoc luong (n_d_hat, n_tau_hat) tren luoi min 1/pad bin (T4.10); mac dinh cu khong doi.

    - Range: tinh truc tiep profile tre tren luoi min t = 0..K*pad-1 (/pad bin):
      rho(t) = (1/K) sum_k H_hat[k] exp(+j2pi k t/(K pad)); day la noi suy Dirichlet
      chinh xac cho mo hinh tre phan so (dem 0 FFT khong dung vi bien tan so bi gian doan).
    - Doppler: FFT theo m voi M*pad diem (dem 0 cuoi chuoi thoi gian = noi suy DTFT).
    - Dinh lay tren luoi min; tinh chinh parabol tren luoi min.
    Tra ve trong [0,M) x [0,K), don vi bin goc.
    """
    Y = np.asarray(Y, dtype=complex)
    X = np.asarray(X, dtype=complex)
    if Y.shape != X.shape:
        raise ValueError("Y va X phai cung kich thuoc")
    if not np.allclose(np.abs(X), 1.0):
        raise ValueError("can |X| = 1 de chia")
    M, K = Y.shape
    pad = int(pad)
    Kp, Mp = K * pad, M * pad
    H_hat = Y / X
    E = np.exp(2j * np.pi * np.outer(np.arange(K), np.arange(Kp)) / Kp)
    prof = (H_hat @ E) / K
    RD = np.abs(np.fft.fft(prof, n=Mp, axis=0))
    d, n = np.unravel_index(np.argmax(RD), RD.shape)
    d_hat, n_hat = float(d), float(n)
    if refine:
        d_hat += _parab_offset(RD[(d - 1) % Mp, n], RD[d, n], RD[(d + 1) % Mp, n])
        n_hat += _parab_offset(RD[d, (n - 1) % Kp], RD[d, n], RD[d, (n + 1) % Kp])
    return (d_hat / pad) % M, (n_hat / pad) % K
