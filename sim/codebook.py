"""Baseline T4.14: codebook DFT cho RIS và quét chùm (beam sweeping).

Quy ước đơn vị (đồng bộ sim/ris.py và sim/baselines.py):
- phi, g, h không đơn vị; phi là hệ số phản xạ phức, |phi_n| = 1.
- Công suất cascade P = |g^T diag(phi) h|² (tuyến tính, không dB); pha radian.

Codebook DFT với hệ số oversampling os (nguyên ≥ 1):
- N = nx·nz phần tử, chỉ số n = iz·nx + ix.
- M = (os·nx)·(os·nz) cấu hình, chỉ số m = q·(os·nx) + p.
- Cấu hình (p, q): phi_n = exp(j·2π·(ix·p/(os·nx) + iz·q/(os·nz))).
- Codebook lượng tử: pha DFT đi qua ris.quantize_phase (b bit).

Mô-đun chỉ đọc sim/ris.py và sim/baselines.py. Không seed toàn cục.
"""

from __future__ import annotations

import math

import numpy as np

import baselines
import ris


def _check_pos_int(name: str, v) -> int:
    if isinstance(v, bool) or int(v) != v or int(v) < 1:
        raise ValueError(f"{name} phải là số nguyên ≥ 1, nhận {v!r}")
    return int(v)


def dft_codebook_angles(nx: int, nz: int, os: int = 1) -> np.ndarray:
    """Pha lý tưởng (radian, trong [0, 2π)) của codebook DFT, shape (M, N)."""
    nx = _check_pos_int("nx", nx)
    nz = _check_pos_int("nz", nz)
    os = _check_pos_int("os", os)
    lx = os * nx
    lz = os * nz
    ix = np.arange(nx)
    iz = np.arange(nz)
    p = np.arange(lx)
    q = np.arange(lz)
    # shape (lz, lx, nz, nx): trục 0 = q, trục 1 = p, trục 2 = iz, trục 3 = ix
    ph = 2.0 * np.pi * (
        (p[None, :, None, None] * ix[None, None, None, :]) / lx
        + (q[:, None, None, None] * iz[None, None, :, None]) / lz
    )
    return np.mod(ph.reshape(lz * lx, nz * nx), 2.0 * np.pi)


def dft_codebook(nx: int, nz: int, os: int = 1, b: int | None = None) -> np.ndarray:
    """Codebook DFT phức, shape (M, N), |·| = 1.

    b = None: pha lý tưởng (không lượng tử). b nguyên ≥ 1: lượng tử b-bit qua ris.quantize_phase.
    """
    theta = dft_codebook_angles(nx, nz, os)
    if b is None:
        return np.exp(1j * theta)
    return ris.quantized_unit_phasors(theta, b)


def sweep(codebook, g, h) -> tuple[int, float]:
    """Quét toàn bộ codebook: trả (chỉ số m tối ưu, công suất cascade tối đa).

    Công suất của cấu hình m: |Σ_n phi_m,n · g_n · h_n|² (tương đương ris.apply_ris).
    """
    cb = np.asarray(codebook)
    if cb.ndim != 2:
        raise ValueError("codebook phải là ma trận (M, N)")
    gh = np.asarray(g) * np.asarray(h)
    if gh.shape != (cb.shape[1],):
        raise ValueError(f"g, h phải có shape ({cb.shape[1]},), nhận {gh.shape}")
    power = np.abs(cb @ gh) ** 2
    m = int(np.argmax(power))
    return m, float(power[m])


def sweep_loss_db(codebook, g, h) -> float:
    """Mất mát (dB, ≤ 0) của codebook tốt nhất so với căn pha lý tưởng liên tục.

    10·log10( P_codebook_max / P_aligned ), P_aligned = baselines.cascade_power(aligned_phases).
    """
    _, p_best = sweep(codebook, g, h)
    p_ideal = baselines.cascade_power(baselines.aligned_phases(g, h), g, h)
    if p_best <= 0.0 or p_ideal <= 0.0:
        raise ValueError("công suất phải dương")
    return 10.0 * math.log10(p_best / p_ideal)


def grid_loss_bound_db(os: int) -> float:
    """Giới hạn lý thuyết (dB) của mất mát lưới DFT với oversampling os, nửa bước lưới.

    Lưới DFT oversample os: lệch lớn nhất nửa bước tạo pha lệch tổng π/(2·os) qua mỗi chiều,
    nên hệ số mảng tương đối là sin(x)/x với x = π/(2·os) (cùng dạng sinc² như lượng tử b-bit
    trong sim/t3_checks.py, thay 2^b bằng os). UPA hai chiều: nhân hai chiều, đơn vị dB cộng.
    """
    os = _check_pos_int("os", os)
    x = math.pi / (2.0 * os)
    return 2.0 * 10.0 * math.log10((math.sin(x) / x) ** 2)
