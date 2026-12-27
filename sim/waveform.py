"""Dieu che va giai dieu che OFDM cho chuoi ISAC (T4.1).

Quy uoc don vi va kich thuoc mang:
  - bits: mang 1 chieu gia tri 0/1, do dai = so_ky_hieu * log2(order).
  - X[M, K]: mien tan so, M ky hieu OFDM, K subcarrier. Ky hieu QAM co cong suat
    trung binh 1 (khong thu nguyen).
  - x[M, K + CP]: mien thoi gian, moi hang la mot ky hieu OFDM co tien to CP.
    Dung chuan unitary (norm="ortho"): cong suat trung binh cua x bang cong suat
    trung binh cua X (Parseval).
  - K mac dinh K_DEFAULT = 1024; cp_len = K/4 (quy uoc: CP_DEFAULT = K_DEFAULT // 4 = 256).
    CP la cp_len mau cuoi cua ky hieu huu ich, duoc chep len dau.

QAM Gray: moi truc (I, Q) dung ma Gray PAM. QPSK (order 4) chuan hoa 1/sqrt(2),
16-QAM (order 16) chuan hoa 1/sqrt(10), de E|s|^2 = 1.
Giai dieu che: quyet dinh cung theo khoang cach Euclid nho nhat toi diem chom.
"""
import numpy as np

K_DEFAULT = 1024
CP_DEFAULT = K_DEFAULT // 4

# Ma Gray moi truc: gia tri bit (MSB truoc) -> muc bien do.
_LEVELS_1BIT = np.array([-1.0, 1.0])            # 0 -> -1, 1 -> +1
_LEVELS_2BIT = np.array([-3.0, -1.0, 3.0, 1.0])  # 00->-3, 01->-1, 10->+3, 11->+1


def _constellation(order):
    """Tra cuu diem chom: C[label], label la so nguyen co k bit (MSB truoc)."""
    if order == 4:
        levels, norm = _LEVELS_1BIT, np.sqrt(2.0)
    elif order == 16:
        levels, norm = _LEVELS_2BIT, np.sqrt(10.0)
    else:
        raise ValueError("order chi ho tro 4 hoac 16")
    k = int(np.log2(order))
    kax = k // 2
    labels = np.arange(order)
    i_val = labels >> kax
    q_val = labels & ((1 << kax) - 1)
    return (levels[i_val] + 1j * levels[q_val]) / norm


def qam_map(bits, order):
    """Anh xa bit (0/1, 1 chieu) sang ky hieu QAM Gray. Tra ve mang 1 chieu do dai n_bits/k."""
    bits = np.asarray(bits).astype(int).ravel()
    if np.any((bits != 0) & (bits != 1)):
        raise ValueError("bits chi nhan gia tri 0 hoac 1")
    k = int(np.log2(order))
    if bits.size % k:
        raise ValueError("so bit khong chia het cho log2(order)")
    weights = 2 ** np.arange(k - 1, -1, -1)
    labels = bits.reshape(-1, k) @ weights
    return _constellation(order)[labels]


def qam_demap(symbols, order):
    """Quyet dinh cung: tra ve bit (1 chieu, 0/1) cho moi ky hieu, theo diem chom gan nhat."""
    s = np.asarray(symbols).ravel()
    k = int(np.log2(order))
    C = _constellation(order)
    idx = np.argmin(np.abs(s[:, None] - C[None, :]), axis=1)
    bits = (idx[:, None] >> np.arange(k - 1, -1, -1)) & 1
    return bits.ravel()


def ofdm_mod(X, cp_len=CP_DEFAULT):
    """X[M, K] (tan so) -> x[M, K + cp_len] (thoi gian, co CP)."""
    X = np.asarray(X, dtype=complex)
    if X.ndim != 2:
        raise ValueError("X phai co dang [M, K]")
    M, K = X.shape
    if not 0 <= cp_len <= K:
        raise ValueError("cp_len phai nam trong [0, K]")
    xt = np.fft.ifft(X, axis=1, norm="ortho")
    cp = xt[:, K - cp_len:]
    return np.concatenate([cp, xt], axis=1)


def ofdm_demod(x, cp_len=CP_DEFAULT):
    """x[M, K + cp_len] (thoi gian, co CP) -> X[M, K] (tan so): bo CP roi FFT."""
    x = np.asarray(x, dtype=complex)
    if x.ndim != 2:
        raise ValueError("x phai co dang [M, K + cp_len]")
    if x.shape[1] - cp_len <= 0:
        raise ValueError("cp_len qua lon so voi do dai ky hieu")
    return np.fft.fft(x[:, cp_len:], axis=1, norm="ortho")
