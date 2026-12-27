"""Baseline T4.12 (pha ngẫu nhiên) và T4.13 (căn pha lý tưởng rồi lượng tử b-bit).

Quy ước đơn vị (đồng bộ sim/ris.py):
- g, h, phi không đơn vị; phi là hệ số phản xạ phức của từng cell.
- Công suất cascade P = |g^T diag(phi) h|² (tuyến tính, không dB).
- Pha: radian.

Mô-đun chỉ đọc sim/ris.py. Không seed toàn cục: mọi ngẫu nhiên đi qua
numpy Generator truyền vào.
"""

from __future__ import annotations

import numpy as np

import ris


def random_phases(n: int, rng: np.random.Generator) -> np.ndarray:
    """Hệ số phức exp(jθ), θ đều trên [0, 2π), |·| = 1."""
    if int(n) != n or n < 1:
        raise ValueError(f"n phải là số nguyên ≥ 1, nhận {n!r}")
    return np.exp(1j * rng.uniform(0.0, 2.0 * np.pi, int(n)))


def cascade_power(phi, g, h) -> float:
    """Công suất cascade |apply_ris(phi, g, h)|²."""
    return abs(ris.apply_ris(phi, g, h)) ** 2


def random_phase_power(g, h, trials: int, rng: np.random.Generator) -> tuple[float, float]:
    """(trung bình, sai số chuẩn) công suất cascade với pha ngẫu nhiên.

    Mỗi lần thử rút pha mới; kênh g, h giữ cố định.
    """
    if int(trials) != trials or trials < 2:
        raise ValueError(f"trials phải là số nguyên ≥ 2, nhận {trials!r}")
    n = len(g)
    p = np.empty(int(trials))
    for i in range(int(trials)):
        p[i] = cascade_power(random_phases(n, rng), g, h)
    return float(p.mean()), float(p.std(ddof=1) / np.sqrt(trials))


def expected_random_power(g, h) -> float:
    """Kỳ vọng theo pha ngẫu nhiên độc lập: Σ|g_n|²|h_n|².

    Số hạng chéo có kỳ vọng 0 vì pha độc lập đều; đây là công thức lý thuyết.
    """
    return float(np.sum(np.abs(np.asarray(g)) ** 2 * np.abs(np.asarray(h)) ** 2))


def aligned_phases(g, h) -> np.ndarray:
    """Căn pha lý tưởng φ_n = exp(−j·arg(g_n h_n)): mọi số hạng cùng pha dương.

    Khi đó cascade = Σ|g_n h_n|; với |g_n| = |h_n| = 1 công suất bằng N².
    """
    prod = np.asarray(g) * np.asarray(h)
    return np.exp(-1j * np.angle(prod))


def aligned_quantized_phases(g, h, b) -> np.ndarray:
    """Căn pha lý tưởng rồi lượng tử b-bit (qua ris.quantized_unit_phasors)."""
    return ris.quantized_unit_phasors(aligned_phases(g, h), b)
