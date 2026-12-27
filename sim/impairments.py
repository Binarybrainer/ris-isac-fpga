"""Sai lệch RIS không lý tưởng (T4.20) và coupling, phụ thuộc góc tới (T4.21).

Quy ước đơn vị (toàn bộ mô-đun):
- Pha lệnh theta: radian; sai lệch pha ε_n: radian.
- Sai lệch pha: ε_n ~ N(0, σ²), độc lập giữa các cell. [Giả định mô hình]
- Biên độ a_n không đơn vị: a_n = 1 − d·U_n, U_n ~ Uniform[0,1) độc lập, d = depth ∈ [0, 1].
  Nên a_n ∈ (1 − d, 1], E[a_n] = 1 − d/2, Var[a_n] = d²/12. [Giả định mô hình]
- Coupling: ma trận thực N×N, C = I + ρ·(S + Sᵀ), S là ma trận dịch một vị trí.
  GIẢ ĐỊNH: chỉ coupling giữa hai phần tử kế cận theo chỉ số 1 chiều; |ρ| < 0.5 để C xác định dương.
  Không dùng dữ liệu openEMS trong mô-đun này.
- Phụ thuộc góc tới: g(θ) = max(cos θ, 0)^q, θ ∈ [0, π/2] radian đo từ pháp tuyến,
  q ≥ 0 là tham số đặt trước. Cùng một hệ số cho mọi cell. [Giả định mô hình]

Thứ tự ghép trong impaired_reflection: lượng tử b-bit (dùng lại sim/ris.py)
→ biên độ → sai lệch pha → coupling → góc tới.

Mô-đun này import sim/ris.py (cùng thư mục); không sao chép logic lượng tử.
"""

from __future__ import annotations

import math

import numpy as np

import ris


def _check_nonneg(name: str, v) -> float:
    v = float(v)
    if not np.isfinite(v) or v < 0.0:
        raise ValueError(f"{name} phải hữu hạn và ≥ 0, nhận {v!r}")
    return v


def _check_size(n) -> int:
    if isinstance(n, bool) or int(n) != n or int(n) < 1:
        raise ValueError(f"số cell n phải là số nguyên ≥ 1, nhận {n!r}")
    return int(n)


def phase_errors(n, sigma, rng: np.random.Generator) -> np.ndarray:
    """Sai lệch pha ε_n ~ N(0, σ²), đơn vị radian, shape (n,)."""
    n = _check_size(n)
    sigma = _check_nonneg("sigma", sigma)
    return rng.normal(0.0, sigma, size=n)


def amplitude_errors(n, depth, rng: np.random.Generator) -> np.ndarray:
    """Biên độ mỗi cell a_n = 1 − depth·U_n, U_n ~ Uniform[0,1); shape (n,)."""
    n = _check_size(n)
    depth = float(depth)
    if not (0.0 <= depth <= 1.0):
        raise ValueError(f"depth phải nằm trong [0, 1], nhận {depth}")
    return 1.0 - depth * rng.uniform(0.0, 1.0, size=n)


def coupling_matrix(n, rho) -> np.ndarray:
    """Ma trận coupling thực N×N: đường chéo 1, phần tử kế cận ρ, còn lại 0.

    GIẢ ĐỊNH đơn giản (không từ openEMS): chỉ láng giềng trái/phải trong mảng 1 chiều.
    """
    n = _check_size(n)
    rho = float(rho)
    if not np.isfinite(rho) or abs(rho) >= 0.5:
        raise ValueError(f"|rho| phải < 0.5 để C xác định dương, nhận {rho}")
    C = np.eye(n)
    if n > 1:
        idx = np.arange(n - 1)
        C[idx, idx + 1] = rho
        C[idx + 1, idx] = rho
    return C


def angle_amplitude(theta, q) -> np.ndarray:
    """Biên độ phản xạ theo góc tới: max(cos θ, 0)^q, θ ∈ [0, π/2] radian.

    q = 0 nghĩa là không phụ thuộc góc. q là tham số đặt trước, không lấy từ đo.
    """
    q = _check_nonneg("q", q)
    theta = np.asarray(theta, dtype=float)
    if np.any(theta < 0.0) or np.any(theta > math.pi / 2 + 1e-12):
        raise ValueError("góc tới θ phải nằm trong [0, π/2] radian")
    return np.maximum(np.cos(theta), 0.0) ** q


def impaired_reflection(
    theta_cmd,
    b,
    sigma=0.0,
    depth=0.0,
    rho=0.0,
    q=0.0,
    theta_inc=0.0,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Vector phản xạ hiệu dụng N-cell (phức, shape (N,)) gồm toàn bộ sai lệch.

    theta_cmd: pha lệnh lý tưởng (radian), mảng 1 chiều.
    b: số bit lượng tử (sim/ris.py). sigma: độ lệch chuẩn pha (rad).
    depth: độ không đều biên độ. rho: coupling kế cận. q, theta_inc: phụ thuộc góc.
    rng: bộ sinh số ngẫu nhiên; nếu None dùng seed cố định 0.
    Với sigma = depth = rho = q = 0 kết quả đúng bằng ris.quantized_unit_phasors.
    """
    theta_cmd = np.asarray(theta_cmd, dtype=float)
    if theta_cmd.ndim != 1:
        raise ValueError("theta_cmd phải là mảng một chiều")
    if rng is None:
        rng = np.random.default_rng(0)
    n = theta_cmd.size
    u = ris.quantized_unit_phasors(theta_cmd, b)
    a = amplitude_errors(n, depth, rng)
    eps = phase_errors(n, sigma, rng)
    v = a * u * np.exp(1j * eps)
    v = coupling_matrix(n, rho) @ v
    return v * angle_amplitude(theta_inc, q)


# --- T4.20 (phần 2): mô hình hai trạng thái không lệch đúng 180° ---------------
#
# Bit 0 → phản xạ 1; bit 1 → phản xạ exp(j(π + δ)), δ = lệch pha tham số (rad).
# Lý tưởng (δ = 0) là nhị phân ±1 (bit 1 ↔ −1).
# GIẢ ĐỊNH: lệch δ chỉ nằm ở trạng thái bit 1; trạng thái bit 0 giữ pha 0 làm tham chiếu.
# Thành phần hữu ích trên mã ±1 lý tưởng: E[v·x] = (1 − s₁)/2 = (1 + e^{jδ})/2,
# biên độ hiệu dụng |1 + e^{jδ}|/2 = |cos(δ/2)|, công suất giảm cos²(δ/2) = (1 + cos δ)/2.

def two_state_reflection(bits, delta) -> np.ndarray:
    """Phản xạ hai trạng thái: bit 0 → 1, bit 1 → exp(j(π + δ)). Shape giữ nguyên như bits."""
    bits = np.asarray(bits)
    if not np.all((bits == 0) | (bits == 1)):
        raise ValueError("bits phải chỉ gồm 0 hoặc 1")
    delta = float(delta)
    if not np.isfinite(delta):
        raise ValueError(f"delta phải hữu hạn, nhận {delta!r}")
    s1 = np.exp(1j * (math.pi + delta))
    return np.where(bits == 1, s1, 1.0 + 0.0j)


def two_state_gain(delta) -> float:
    """Biên độ hiệu dụng trên thành phần ±1 lý tưởng: |1 + e^{jδ}|/2 = |cos(δ/2)|."""
    delta = float(delta)
    if not np.isfinite(delta):
        raise ValueError(f"delta phải hữu hạn, nhận {delta!r}")
    return float(abs(1.0 + np.exp(1j * delta)) / 2.0)
