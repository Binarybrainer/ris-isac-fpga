"""Kiểm tra T4.21: coupling kế cận và phụ thuộc góc tới (sim/impairments.py).

Coupling là GIẢ ĐỊNH đơn giản (chỉ láng giềng kế cận trong mảng 1 chiều).
Thứ tự "coupling sau biên độ và pha" nằm ở cuối sim/impairments.py::impaired_reflection
(comment "THỨ TỰ"); được kiểm trực tiếp ở test_T4_21_coupling_applied_after_amplitude_and_phase.
Tham số ρ = 0.2 và q = 2 là THAM SỐ ĐẶT TRƯỚC, không chọn theo số đo.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import impairments as imp  # noqa: E402
import ris  # noqa: E402

DEG = math.pi / 180.0


def test_T4_21_coupling_zero_gives_identity() -> None:
    C = imp.coupling_matrix(8, 0.0)
    assert np.array_equal(C, np.eye(8))
    rng = np.random.default_rng(11)
    v = rng.standard_normal(8) + 1j * rng.standard_normal(8)
    assert np.array_equal(C @ v, v)


def test_T4_21_coupling_rho_zero_leaves_output_unchanged() -> None:
    # So sánh với đường đi thủ công (không coupling) dùng cùng chuỗi số ngẫu nhiên.
    n, b, sigma, depth, q, th = 12, 2, 8 * DEG, 0.3, 1.5, 25 * DEG
    theta = np.linspace(0.0, 2 * math.pi, n, endpoint=False)
    rng1 = np.random.default_rng(2026)
    got = imp.impaired_reflection(theta, b, sigma, depth, rho=0.0, q=q, theta_inc=th, rng=rng1)
    rng2 = np.random.default_rng(2026)
    a = imp.amplitude_errors(n, depth, rng2)
    eps = imp.phase_errors(n, sigma, rng2)
    manual = a * ris.quantized_unit_phasors(theta, b) * np.exp(1j * eps)
    manual = manual * imp.angle_amplitude(th, q)
    assert np.allclose(got, manual, rtol=0, atol=1e-15)


def test_T4_21_coupling_matrix_structure() -> None:
    n, rho = 6, 0.2
    C = imp.coupling_matrix(n, rho)
    assert np.allclose(C, C.T)
    assert np.allclose(np.diag(C), 1.0)
    for i in range(n):
        for j in range(n):
            if abs(i - j) == 1:
                assert C[i, j] == pytest.approx(rho)
            elif i != j:
                assert C[i, j] == 0.0


def test_T4_21_coupling_effect_on_uniform_input() -> None:
    # Công thức (kiểm hành vi C·1): phần tử trong là 1 + 2ρ, hai đầu là 1 + ρ.
    n, rho = 6, 0.2
    out = imp.coupling_matrix(n, rho) @ np.ones(n)
    assert out[0] == pytest.approx(1 + rho)
    assert out[-1] == pytest.approx(1 + rho)
    assert np.allclose(out[1:-1], 1 + 2 * rho)


def test_T4_21_angle_amplitude_monotone_decreasing() -> None:
    theta = np.linspace(0.0, math.pi / 2 - 1e-6, 2001)
    g = imp.angle_amplitude(theta, 2.0)
    assert np.all(np.diff(g) < 0.0)
    assert g.min() >= 0.0 and g.max() <= 1.0 + 1e-12
    assert g[0] == pytest.approx(1.0)


def test_T4_21_angle_amplitude_formula_point() -> None:
    # Công thức: cos²(60°) = 0.25 với q = 2 (kiểm một điểm).
    assert imp.angle_amplitude(60 * DEG, 2.0) == pytest.approx(0.25)


def test_T4_21_q_zero_means_no_angle_dependence() -> None:
    theta = np.linspace(0.0, math.pi / 2, 50)
    assert np.allclose(imp.angle_amplitude(theta, 0.0), 1.0)


def test_T4_21_impaired_angle_dependence_monotone() -> None:
    n = 16
    theta_cmd = np.zeros(n)
    mags = []
    for th in np.linspace(0.0, 80 * DEG, 33):
        v = imp.impaired_reflection(theta_cmd, 1, q=2.0, theta_inc=th)
        mags.append(np.abs(v[0]))
    mags = np.array(mags)
    assert np.all(np.diff(mags) < 0.0)


def test_T4_21_invalid_angle_raises() -> None:
    with pytest.raises(ValueError):
        imp.angle_amplitude(100 * DEG, 1.0)


def test_T4_21_coupling_applied_after_amplitude_and_phase() -> None:
    # Thứ tự: v = C (a u e^{jε}) (coupling sau biên độ và pha), KHÁC a e^{jε} (C u) (coupling trước).
    n, b, sigma, depth, rho = 10, 2, 10 * DEG, 0.5, 0.2
    theta = np.linspace(0.0, 2 * math.pi, n, endpoint=False) + 0.3
    got = imp.impaired_reflection(theta, b, sigma, depth, rho=rho, rng=np.random.default_rng(7))
    rng = np.random.default_rng(7)  # cùng luồng: biên độ rồi pha
    a = 1.0 - depth * rng.uniform(0.0, 1.0, size=n)
    eps = rng.normal(0.0, sigma, size=n)
    u = ris.quantized_unit_phasors(theta, b)
    C = np.eye(n)
    for i in range(n - 1):  # C viết tay
        C[i, i + 1] = rho
        C[i + 1, i] = rho
    after = C @ (a * u * np.exp(1j * eps))
    before = a * np.exp(1j * eps) * (C @ u)
    assert np.allclose(got, after, rtol=0.0, atol=1e-12)
    # Hai thứ tự phải khác nhau đủ rõ để test phân biệt được (1e-3 là [Giả định]).
    assert np.max(np.abs(after - before)) > 1e-3
    assert not np.allclose(got, before, rtol=0.0, atol=1e-3)
