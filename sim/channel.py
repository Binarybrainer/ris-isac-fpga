"""Mô hình kênh OFDM-ISAC với RIS (T4.2).

Chỉ dùng numpy và math; KHÔNG import module khác trong sim/ (để chạy song song).

Đơn vị: khoảng cách m, góc rad (az, el), bước sóng m, công suất tuyến tính (không dB).
Biên độ kênh là căn bậc hai của độ lợi công suất (không thứ nguyên): |h_n|^2 là độ lợi công suất.
Kích thước: h ∈ C^N, g ∈ C^N, a ∈ C^N, với N = nx·nz (số phần tử UPA).

Quy ước hình học (toàn cục): trục x hướng đông, y hướng bắc, z lên.
- Vị trí p = (x, y, z) [m].
- Phương vị az: góc từ trục x về trục y, rad, thuộc (-π, π].
- Độ cao el: góc từ mặt x-y lên trục z, rad, thuộc [-π/2, π/2].
- Vector đơn vị hướng: u = (cos el·cos az, cos el·sin az, sin el).

Quy ước UPA: mặt mảng là mặt y-z, pháp tuyến hướng +x (boresight tại az = 0, el = 0).
Phần tử (ix, iz) đặt tại p = (0, ix·dx, iz·dz) [m] so với gốc mảng.
Chỉ số vector: n = iz·nx + ix, với ix ∈ [0, nx), iz ∈ [0, nz).
Vector lái: a_n = exp(+j·k·p_n·u), k = 2π/λ. Tại boresight a = 1 (mọi phần tử bằng 1).

Giả định: RIS có pháp tuyến hướng +x (đông). Nếu RIS đặt theo hướng khác, phải xoay tọa độ trước khi gọi.
Pha truyền sóng chung exp(-j·k·d) bị bỏ qua trong cascade_los vì không đổi khi chọn pha RIS.
"""

from __future__ import annotations

import math

import numpy as np


def rayleigh(n: int, rng: np.random.Generator) -> np.ndarray:
    """Vector kênh Rayleigh h ∈ C^n, thành phần CN(0, 1), E|h_k|^2 = 1."""
    re = rng.standard_normal(n)
    im = rng.standard_normal(n)
    return (re + 1j * im) / math.sqrt(2.0)


def _unit_power_los(h_los: np.ndarray, n: int) -> np.ndarray:
    """Chuẩn hóa vector LoS để công suất trung bình theo phần tử bằng 1."""
    los = np.asarray(h_los, dtype=complex)
    if los.shape != (n,):
        raise ValueError(f"h_los phải có shape ({n},), nhận {los.shape}")
    p = float(np.mean(np.abs(los) ** 2))
    if p <= 0.0:
        raise ValueError("h_los không được bằng 0")
    return los / math.sqrt(p)


def rician_components(
    n: int, kappa: float, rng: np.random.Generator, h_los: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Trả về (los, nlos) của kênh Rician.

    los  = sqrt(κ/(κ+1)) · h̄_los, với h̄_los chuẩn hóa công suất trung bình 1.
    nlos = sqrt(1/(κ+1)) · w, w ~ CN(0, I_n).
    Công suất trung bình: E|los|^2 = κ/(κ+1), E|nlos|^2 = 1/(κ+1); tỉ lệ LoS/NLoS = κ (κ không thứ nguyên).
    """
    if kappa < 0.0:
        raise ValueError("κ phải không âm")
    los = _unit_power_los(h_los, n)
    w = rayleigh(n, rng)
    return math.sqrt(kappa / (kappa + 1.0)) * los, math.sqrt(1.0 / (kappa + 1.0)) * w


def rician(
    n: int, kappa: float, rng: np.random.Generator, h_los: np.ndarray
) -> np.ndarray:
    """Vector kênh Rician h = los + nlos, E|h_k|^2 = 1 khi |h̄_los| chuẩn hóa như trên."""
    los, nlos = rician_components(n, kappa, rng, h_los)
    return los + nlos


def los_geometry(p_tx: np.ndarray, p_rx: np.ndarray) -> tuple[float, float, float]:
    """Khoảng cách Euclid (m), phương vị az (rad) và độ cao el (rad) từ p_tx tới p_rx.

    Quy ước: x đông, y bắc, z lên; az = atan2(Δy, Δx) ∈ (-π, π]; el = asin(Δz/d) ∈ [-π/2, π/2].
    """
    diff = np.asarray(p_rx, dtype=float) - np.asarray(p_tx, dtype=float)
    d = float(np.linalg.norm(diff))
    if d == 0.0:
        raise ValueError("p_tx trùng p_rx: không xác định hướng")
    az = math.atan2(float(diff[1]), float(diff[0]))
    el = math.asin(float(diff[2]) / d)
    return d, az, el


def path_loss(d: float, d0: float, n_exp: float) -> float:
    """Suy hao công suất tuyến tính (d0/d)^n_exp; d, d0 [m], n_exp không thứ nguyên.

    Không kẹp giá trị: người gọi phải đảm bảo d ≥ d0 nếu cần suy hao ≤ 1.
    """
    if d <= 0.0 or d0 <= 0.0:
        raise ValueError("d và d0 phải dương")
    return (d0 / d) ** n_exp


def upa_steering(
    nx: int,
    nz: int,
    wavelength: float,
    az: float,
    el: float,
    dx: float | None = None,
    dz: float | None = None,
) -> np.ndarray:
    """Vector lái UPA a ∈ C^(nx·nz), |a_n| = 1, chỉ số n = iz·nx + ix.

    dx (khoảng cách theo trục y), dz (theo trục z) mặc định λ/2 [m]. az, el [rad]: hướng theo quy ước module.
    """
    if nx < 1 or nz < 1:
        raise ValueError("nx, nz phải ≥ 1")
    if wavelength <= 0.0:
        raise ValueError("wavelength phải dương")
    dx = wavelength / 2.0 if dx is None else dx
    dz = wavelength / 2.0 if dz is None else dz
    k = 2.0 * math.pi / wavelength
    uy = math.cos(el) * math.sin(az)
    uz = math.sin(el)
    y_pos = dx * np.arange(nx)
    z_pos = dz * np.arange(nz)
    phase = k * (z_pos[:, None] * uz + y_pos[None, :] * uy)  # shape (nz, nx)
    return np.exp(1j * phase).reshape(-1)


def cascade_los(
    nx: int,
    nz: int,
    p_tx: np.ndarray,
    p_ris: np.ndarray,
    p_rx: np.ndarray,
    wavelength: float,
    *,
    d0: float,
    n_exp: float,
) -> np.ndarray:
    """Vector hiệu dụng LoS Tx→RIS→Rx: v = h_t ⊙ g ∈ C^(nx·nz), đơn vị: biên độ không thứ nguyên.

    h_t = sqrt(PL(d_1)) · a(hướng RIS→Tx), g = sqrt(PL(d_2)) · a(hướng RIS→Rx), PL(d) = path_loss(d, d0, n_exp).
    Không gồm pha RIS; khi có pha θ thì hiệu dụng là h_t ⊙ diag(θ) ⊙ g.
    """
    d1, az1, el1 = los_geometry(p_ris, p_tx)
    d2, az2, el2 = los_geometry(p_ris, p_rx)
    h_t = math.sqrt(path_loss(d1, d0, n_exp)) * upa_steering(nx, nz, wavelength, az1, el1)
    g = math.sqrt(path_loss(d2, d0, n_exp)) * upa_steering(nx, nz, wavelength, az2, el2)
    return h_t * g


def multipath_taps(pdp, rng):
    """Tap đa đường h_l ~ CN(0, p_l); pdp = [p_l] không âm, tổng = 1 (không thứ nguyên)."""
    p = np.asarray(pdp, dtype=float)
    if np.any(p < 0) or not np.isclose(p.sum(), 1.0):
        raise ValueError("pdp phải không âm và có tổng 1")
    z = rng.standard_normal(p.size) + 1j * rng.standard_normal(p.size)
    return z * np.sqrt(p / 2.0)


def multipath_frequency(taps, K):
    """Đáp ứng tần số H[k] = FFT(h, K) (zero-padding); E|H_k|² = Σ p_l."""
    return np.fft.fft(np.asarray(taps, dtype=complex), K)
