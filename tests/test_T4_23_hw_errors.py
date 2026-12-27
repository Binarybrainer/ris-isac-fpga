"""Kiem tra T4.23: sim/hw_errors.py (lech IQ, luong tu b bit, CFO). Seed co dinh.

Ghi chu SQNR (quan trong):
  - 6,02 b + 1,76 dB la cong thuc cho sin day thang (pha ngau nhien). Day la xap xi;
    gia tri chinh xac cua luong tu deu duoc tinh bang tich phan tren phan phoi arcsine
    (test_sqnr_sine_*). Lech xap xi ~ -0,5 dB o b = 4, giam ve ~ -0,1 dB o b = 10.
  - Voi Gauss, 6,02 b + 1,76 KHONG dung. Cong thuc hat nhan 6,02 b + 4,77 - 20 log10 L bo qua qua tai;
    test dung tich phan Gauss chinh xac (gom qua tai, nguong L = 4 dat truoc).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

import hw_errors as hw  # noqa: E402

SEED = 2026
N_SINE = 1 << 18
N_GAUSS = 1 << 22  # nhieu mau hon: qua tai ~6e-5 nen can nhieu mau de uoc luong on dinh
L_GAUSS = 4.0  # nguong bao hoa X_m = L sigma, dat truoc


def _sqnr_db(p_sig: float, p_err: float) -> float:
    return 10.0 * np.log10(p_sig / p_err)


def _sine_theory_db(b: int) -> float:
    """Tich phan (luong tu deu, pha ngau nhien): theta deu tren [0,2pi), x = sin(theta). Dinh luong, khong ngau nhien."""
    th = np.linspace(0.0, 2 * np.pi, 1 << 20, endpoint=False)
    x = np.sin(th)
    e = hw.quantize(x, b, 1.0) - x
    return _sqnr_db(np.mean(x ** 2), np.mean(e ** 2))


def _gauss_theory_db(b: int, L: float) -> float:
    """Tich phan Gauss chinh xac (gom qua tai): sum phi(x) (Q(x)-x)^2 dx tren luoi min/max +-10."""
    x = np.linspace(-10.0, 10.0, 1 << 21)
    w = np.exp(-x ** 2 / 2) / np.sqrt(2 * np.pi)
    w = w / np.sum(w)  # chuan hoa de tong trong so = 1
    e = hw.quantize(x, b, L) - x
    return _sqnr_db(np.sum(w * x ** 2), np.sum(w * e ** 2))


# --- (a) Lech IQ ---------------------------------------------------------

def test_iq_off_is_identity() -> None:
    rng = np.random.default_rng(SEED)
    x = rng.standard_normal(256) + 1j * rng.standard_normal(256)
    assert np.allclose(hw.iq_imbalance(x, 0.0, 0.0), x, atol=1e-15)


@pytest.mark.parametrize("amp_db, phase_deg", [(0.5, 3.0), (1.0, 5.0), (0.2, -8.0)])
def test_iq_image_ratio_matches_formula(amp_db: float, phase_deg: float) -> None:
    # Tone tai bin nguyen k (khong leakage): ti so cong suat tai +k / -k = |mu|^2/|nu|^2 = IRR.
    Nt, k = 4096, 37
    x = np.exp(2j * np.pi * k * np.arange(Nt) / Nt)
    Y = np.fft.fft(hw.iq_imbalance(x, amp_db, phase_deg)) / Nt
    irr_meas = np.abs(Y[k]) ** 2 / np.abs(Y[-k]) ** 2
    assert np.isclose(irr_meas, hw.iq_irr_theory(amp_db, phase_deg), rtol=1e-9)


def test_iq_angle_units_are_degrees() -> None:
    # Don vi do: cos(60 do) = 0,5 -> IRR(0 dB, 60 do) = (1+1+1)/(1-1+1) = 3. Neu nham radian, ket qua khac.
    assert np.isclose(hw.iq_irr_theory(0.0, 60.0), 3.0, rtol=1e-12)
    assert np.isclose(hw.iq_irr_theory(0.0, 90.0), 1.0, rtol=1e-12)


def test_iq_amp_db_is_20log10_gain() -> None:
    # 20 log10(2) = 6,0206 dB -> nhanh Q nhan dung 2 (phi = 0).
    y = hw.iq_imbalance(np.array([1j]), amp_db=6.0206, phase_deg=0.0)
    assert np.isclose(y[0].imag, 2.0, rtol=1e-4)


# --- (b) Luong tu ADC/DAC ------------------------------------------------

def test_quantizer_saturates_at_full_scale() -> None:
    y = hw.quantize(np.array([10.0, -10.0]), bits=4, full_scale=1.0)
    # mid-rise, b=4: buoc 0,125; muc cao nhat (7+1/2)*0,125 = 0,9375; thap nhat -0,9375
    assert np.allclose(y, [0.9375, -0.9375], atol=1e-12)


@pytest.mark.parametrize("b", [4, 5, 6, 7, 8, 9, 10])
def test_sqnr_sine_matches_exact_uniform_quantizer_theory(b: int) -> None:
    # Do Monte Carlo (pha ngau nhien, seed co dinh) khop tich phan chinh xac trong 0,1 dB.
    rng = np.random.default_rng(SEED)
    x = np.sin(2 * np.pi * rng.uniform(0.0, 1.0, N_SINE))
    e = hw.quantize(x, b, 1.0) - x
    meas = _sqnr_db(np.mean(x ** 2), np.mean(e ** 2))
    assert abs(meas - _sine_theory_db(b)) <= 0.1, (b, meas, _sine_theory_db(b))


@pytest.mark.parametrize("b", [5, 6, 7, 8, 9, 10])
def test_sqnr_sine_approx_6p02b_plus_1p76(b: int) -> None:
    # Cong thuc xap xi 6,02 b + 1,76 dB trong +-0,5 dB (dung cho b >= 5; b = 4 lech ~ -0,5 dB, xem ghi chu).
    assert abs(_sine_theory_db(b) - (6.02 * b + 1.76)) <= 0.5, b


@pytest.mark.parametrize("b", [4, 5, 6, 7, 8, 9, 10])
def test_sqnr_gauss_matches_exact_theory_with_overload(b: int) -> None:
    rng = np.random.default_rng(SEED)
    x = rng.standard_normal(N_GAUSS)
    e = hw.quantize(x, b, L_GAUSS) - x
    meas = _sqnr_db(np.mean(x ** 2), np.mean(e ** 2))
    assert abs(meas - _gauss_theory_db(b, L_GAUSS)) <= 0.5, (b, meas)


def test_quantize_off_is_identity() -> None:
    x = np.array([0.123 + 0.4j, -0.7 + 0.2j])
    assert np.array_equal(hw.quantize(x, None), x)


# --- (c) CFO -------------------------------------------------------------

def test_cfo_rotation_matches_formula() -> None:
    fs, df = 1e6, 1234.5
    rng = np.random.default_rng(SEED)
    x = rng.standard_normal(500) + 1j * rng.standard_normal(500) + 0.1
    y = hw.apply_cfo(x, df, fs)
    t = np.arange(x.size) / fs
    assert np.allclose(y / x, np.exp(1j * 2 * np.pi * df * t), atol=1e-10)
    assert np.allclose(np.abs(y), np.abs(x), atol=1e-12)  # CFO chi xoay pha


def test_cfo_shifts_tone_peak_by_df() -> None:
    # Tone 100 Hz, fs = 1024 Hz, N = 1024 (phan giai 1 Hz). CFO +5 Hz -> dinh tai bin 105; -5 -> 95.
    fs, N = 1024.0, 1024
    x = np.exp(2j * np.pi * 100.0 * np.arange(N) / fs)
    peak_pos = int(np.argmax(np.abs(np.fft.fft(hw.apply_cfo(x, 5.0, fs)))))
    peak_neg = int(np.argmax(np.abs(np.fft.fft(hw.apply_cfo(x, -5.0, fs)))))
    assert (peak_pos, peak_neg) == (105, 95)


def test_cfo_from_ppm_formula() -> None:
    # [Kiem cong thuc] df = fc * ppm * 1e-6 (Hz); khong phai do dac.
    assert np.isclose(hw.cfo_from_ppm(2.4e9, 2.0), 4800.0, rtol=1e-12)


# --- Chuoi loi tong hop ----------------------------------------------------

def test_front_end_defaults_are_no_error() -> None:
    rng = np.random.default_rng(SEED)
    x = rng.standard_normal(128) + 1j * rng.standard_normal(128)
    assert np.allclose(hw.apply_bs_front_end(x, fs_hz=1e6), x, atol=1e-12)
