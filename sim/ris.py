"""Mô hình RIS (T4.3): pha lý tưởng, pha lượng tử hóa b bit, biên độ phụ thuộc pha.

Quy ước đơn vị và kích thước (toàn bộ mô-đun):
- phi ∈ C^N: hệ số phản xạ mỗi cell RIS, không đơn vị (|phi_n| = 1 với cell lý tưởng).
- h_t ∈ C^N: kênh Tx→RIS theo từng cell, không đơn vị (biên độ tuyến tính).
- g ∈ C^N: kênh RIS→Rx theo từng cell, không đơn vị (biên độ tuyến tính).
- Pha theta: radian. Số bit b: số nguyên ≥ 1, có 2^b mức pha đều trên [0, 2π).

Mô-đun này không import từ các module khác trong sim/.
"""

from __future__ import annotations

import numpy as np


def apply_ris(phi, g, h) -> complex:
    """Kênh cascade vô hướng g^T diag(phi) h = sum_n g[n]·phi[n]·h[n].

    Raise ValueError nếu ba vector không cùng kích thước một chiều.
    """
    phi = np.asarray(phi)
    g = np.asarray(g)
    h = np.asarray(h)
    if phi.ndim != 1 or g.ndim != 1 or h.ndim != 1:
        raise ValueError("phi, g, h phải là vector một chiều")
    if not (phi.shape == g.shape == h.shape):
        raise ValueError(
            f"kích thước lệch: phi {phi.shape}, g {g.shape}, h {h.shape}"
        )
    return complex(np.sum(g * phi * h))


def _check_bits(b) -> int:
    if isinstance(b, bool) or int(b) != b or int(b) < 1:
        raise ValueError(f"số bit b phải là số nguyên ≥ 1, nhận {b!r}")
    return int(b)


def quantize_phase(theta, b):
    """Lượng tử pha về mức gần nhất trong {2π·l/2^b, l = 0..2^b−1}.

    Đầu vào: góc (radian), vô hướng hoặc mảng. Đầu ra: góc trong [0, 2π).
    Sai số pha tối đa (theo vòng tròn) là π/2^b.
    """
    b = _check_bits(b)
    levels = 2 ** b
    step = 2.0 * np.pi / levels
    theta = np.mod(np.asarray(theta, dtype=float), 2.0 * np.pi)
    idx = np.mod(np.round(theta / step), levels).astype(int)
    return idx * step


def quantized_unit_phasors(phi_ideal, b):
    """exp(j·pha lượng tử) cho mỗi cell; |·| = 1.

    phi_ideal: pha thực (radian), hoặc mảng phức (khi đó lấy np.angle).
    """
    x = np.asarray(phi_ideal)
    theta = np.angle(x) if np.iscomplexobj(x) else x.astype(float)
    return np.exp(1j * quantize_phase(theta, b))


def amplitude_phase_response(theta, a_min, phase_dep=0.0):
    """Biên độ phụ thuộc pha: a(θ) = a_min + (1 − a_min)·(1 + cos(θ − θ0))/2.

    phase_dep là θ0 (radian), độ lệch pha của đỉnh biên độ.
    LƯU Ý: đây là mô hình GIẢ ĐỊNH, không dựa trên dữ liệu đo. Với mọi θ,
    a(θ) nằm trong [a_min, 1]; a = 1 tại θ = θ0 và a = a_min tại θ = θ0 + π.
    """
    a_min = float(a_min)
    if not (0.0 <= a_min <= 1.0):
        raise ValueError(f"a_min phải nằm trong [0, 1], nhận {a_min}")
    theta = np.asarray(theta, dtype=float)
    return a_min + (1.0 - a_min) * (1.0 + np.cos(theta - float(phase_dep))) / 2.0
