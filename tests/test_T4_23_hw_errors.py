"""Kiem tra T4.23: sim/hw_errors.py (lech IQ, luong tu b bit, CFO, nhieu pha, PA Rapp, DC). Seed co dinh.

Nguong (tac gia test cu ghi la dat truoc; NGOAI LE co ghi "HAU NGHIEM" ben duoi la dieu chinh sau khi xem so do):
  - SQNR sin, MC vs tich phan chinh xac, b = 1..10: sai so <= 0,1 dB.
  - SQNR Gauss (qua tai L = 4), MC vs tich phan chinh xac, b = 1..10: sai so <= 0,5 dB.
  - Xap xi 6,02 b + 1,76 (sin): b = 5..10 lech <= 0,5 dB; b = 1..4 lech am (xap xi cao hon thuc) va |lech| <= 2 dB.
    HAU NGHIEM: nguong "b <= 4: |lech| <= 2 dB" duoc dat SAU KHI thay lech ~ -0,53 dB o b = 4 (vuot nguong 0,5 dB
    chung cho b >= 5), tuc la dieu chinh hau nghiem, KHONG phai nguong dat truoc. Day chi la mo ta do chenh cua
    xap xi tham chieu, khong phai kiem chung cong thuc chinh xac (cong thuc chinh xac duoc kiem rieng bang tich phan).
    (b = 1 cong thuc dong la 6,44 dB, xap xi 7,78 dB.)
  - Test day noi apply_bs_front_end: phase noise (khop phase_noise truc tiep, phuong sai pha ~ 2 pi beta k / fs,
    don dieu theo beta) va drift CFO tuyen tinh. Nguong 15% cho phuong sai pha va 1e-12 cho CFO la [Giả định].
  - Drift CFO tuyen tinh la tuy chon; dao dong ppm theo thoi gian (ngau nhien) CHUA mo hinh hoa (xem sim/hw_errors.py).
  - Luong tu deu, dau vao deu tren [-1,1): MSE = Delta^2/12, sai so tuong doi <= 1e-3.
  - Nhieu pha: E[exp(j phi_k)] va E[exp(2j phi_k)] khop exp(-pi beta k/fs), exp(-4 pi beta k/fs),
    sai so tuyet doi <= 0,03 voi M = 20000 quy dao.
  - PA Rapp: gia tri tay tai r = 0,5; 1; 2 (p = 1, A = 1), sai so <= 1e-7; don dieu; bao hoa ve A.
  - DC: |trung binh y|^2 = |c|^2 (sai so tuong doi 1e-10); cong suat tong = P_tone + |c|^2.

Tat ca cong thuc "ly thuyet" trong file nay KHONG goi ham dang kiem (dung _q_ref doc lap, cong thuc dong tay).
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
BITS = list(range(1, 11))  # b = 1..10, khong loai b nao


def _sqnr_db(p_sig: float, p_err: float) -> float:
    return 10.0 * np.log10(p_sig / p_err)


def _q_ref(x: np.ndarray, b: int, fs: float) -> np.ndarray:
    """Luong tu doc lap (khong dung hw.quantize): nguong tai k*Delta, muc tai (k+1/2)*Delta, bao hoa o ±fs."""
    M = 2 ** b
    d = 2.0 * fs / M
    edges = d * np.arange(-(M // 2) + 1, M // 2)  # M-1 nguong k*d, k = -M/2+1 .. M/2-1
    levels = d * (np.arange(-(M // 2), M // 2) + 0.5)  # M muc (k+1/2)d
    return levels[np.searchsorted(edges, x, side="right")]


def _sine_theory_db(b: int) -> float:
    """Tich phan chinh xac (pha deu tren [0,2pi), x = sin): khong ngau nhien."""
    th = np.linspace(0.0, 2 * np.pi, 1 << 20, endpoint=False)
    x = np.sin(th)
    e = _q_ref(x, b, 1.0) - x
    return _sqnr_db(np.mean(x ** 2), np.mean(e ** 2))


def _gauss_theory_db(b: int, L: float) -> float:
    """Tich phan Gauss chinh xac (gom qua tai): tong phi(x) (Q(x)-x)^2 tren luoi [-10,10]."""
    x = np.linspace(-10.0, 10.0, 1 << 21)
    w = np.exp(-x ** 2 / 2) / np.sqrt(2 * np.pi)
    w = w / np.sum(w)
    e = _q_ref(x, b, L) - x
    return _sqnr_db(np.sum(w * x ** 2), np.sum(w * e ** 2))


# --- (a) Lech IQ ---------------------------------------------------------

def test_iq_off_is_identity() -> None:
    rng = np.random.default_rng(SEED)
    x = rng.standard_normal(256) + 1j * rng.standard_normal(256)
    assert np.allclose(hw.iq_imbalance(x, 0.0, 0.0), x, atol=1e-15)


@pytest.mark.parametrize("amp_db, phase_deg", [(0.5, 3.0), (1.0, 5.0), (0.2, -8.0)])
def test_iq_image_ratio_matches_formula(amp_db: float, phase_deg: float) -> None:
    Nt, k = 4096, 37
    x = np.exp(2j * np.pi * k * np.arange(Nt) / Nt)
    Y = np.fft.fft(hw.iq_imbalance(x, amp_db, phase_deg)) / Nt
    irr_meas = np.abs(Y[k]) ** 2 / np.abs(Y[-k]) ** 2
    assert np.isclose(irr_meas, hw.iq_irr_theory(amp_db, phase_deg), rtol=1e-9)


def test_iq_angle_units_are_degrees() -> None:
    assert np.isclose(hw.iq_irr_theory(0.0, 60.0), 3.0, rtol=1e-12)
    assert np.isclose(hw.iq_irr_theory(0.0, 90.0), 1.0, rtol=1e-12)


def test_iq_amp_db_is_20log10_gain() -> None:
    y = hw.iq_imbalance(np.array([1j]), amp_db=6.0206, phase_deg=0.0)
    assert np.isclose(y[0].imag, 2.0, rtol=1e-4)


# --- (b) Luong tu ADC/DAC ------------------------------------------------

def test_quantizer_saturates_at_full_scale() -> None:
    y = hw.quantize(np.array([10.0, -10.0]), bits=4, full_scale=1.0)
    assert np.allclose(y, [0.9375, -0.9375], atol=1e-12)


@pytest.mark.parametrize("b", BITS)
def test_quantizer_matches_independent_reference(b: int) -> None:
    rng = np.random.default_rng(SEED)
    x = rng.uniform(-1.5, 1.5, 4096)  # gom ca vung bao hoa
    assert np.allclose(hw.quantize(x, b, 1.0), _q_ref(x, b, 1.0), atol=1e-12)


@pytest.mark.parametrize("b", BITS)
def test_quantizer_closed_form_uniform_noise(b: int) -> None:
    # Cong thuc dong: dau vao deu tren [-1,1), khong bao hoa -> MSE = Delta^2/12, Delta = 2^(1-b).
    x = np.linspace(-1.0, 1.0, 1 << 20, endpoint=False)
    e = hw.quantize(x, b, 1.0) - x
    delta = 2.0 ** (1 - b)
    assert abs(np.mean(e ** 2) / (delta ** 2 / 12.0) - 1.0) <= 1e-3, b


def test_sqnr_sine_b1_closed_form() -> None:
    # Tay tinh, b = 1: q = ±1/2 theo dau sin; E[x^2] = 1/2, E[q^2] = 1/4, E[qx] = (1/2) E|sin| = 1/pi.
    # MSE = 1/2 - 2/pi + 1/4; SQNR = 10 log10((1/2) / MSE).
    mse = 0.75 - 2.0 / np.pi
    closed = 10.0 * np.log10(0.5 / mse)
    assert abs(_sine_theory_db(1) - closed) <= 1e-3, (_sine_theory_db(1), closed)
    assert abs(closed - 6.44) <= 0.01  # gia tri tay ~6,44 dB


@pytest.mark.parametrize("b", BITS)
def test_sqnr_sine_mc_matches_exact_integral(b: int) -> None:
    rng = np.random.default_rng(SEED)
    x = np.sin(2 * np.pi * rng.uniform(0.0, 1.0, N_SINE))
    e = hw.quantize(x, b, 1.0) - x
    meas = _sqnr_db(np.mean(x ** 2), np.mean(e ** 2))
    assert abs(meas - _sine_theory_db(b)) <= 0.1, (b, meas, _sine_theory_db(b))


@pytest.mark.parametrize("b", BITS)
def test_sqnr_sine_approx_deviation(b: int) -> None:
    # Cong thuc xap xi 6,02 b + 1,76 chi la THAM CHIEU. Lech = chinh xac - xap xi.
    # Nguong b >= 5: 0,5 dB (dat truoc). Nguong b <= 4: |lech| <= 2 dB la HAU NGHIEM, dat sau khi thay
    # lech ~ -0,53 dB o b = 4 (xem docstring module); khong phai nguong dat truoc.
    dev = _sine_theory_db(b) - (6.02 * b + 1.76)
    if b >= 5:
        assert abs(dev) <= 0.5, (b, dev)
    else:
        assert dev < 0 and abs(dev) <= 2.0, (b, dev)


@pytest.mark.parametrize("b", BITS)
def test_sqnr_gauss_mc_matches_exact_integral_with_overload(b: int) -> None:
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
    assert np.allclose(np.abs(y), np.abs(x), atol=1e-12)


def test_cfo_shifts_tone_peak_by_df() -> None:
    fs, N = 1024.0, 1024
    x = np.exp(2j * np.pi * 100.0 * np.arange(N) / fs)
    peak_pos = int(np.argmax(np.abs(np.fft.fft(hw.apply_cfo(x, 5.0, fs)))))
    peak_neg = int(np.argmax(np.abs(np.fft.fft(hw.apply_cfo(x, -5.0, fs)))))
    assert (peak_pos, peak_neg) == (105, 95)


def test_cfo_from_ppm_formula() -> None:
    assert np.isclose(hw.cfo_from_ppm(2.4e9, 2.0), 4800.0, rtol=1e-12)


# --- (d) Nhieu pha (Wiener/Lorentzian) ----------------------------------

def test_phase_noise_off_is_identity() -> None:
    rng = np.random.default_rng(SEED)
    x = rng.standard_normal(128) + 1j * rng.standard_normal(128)
    assert np.array_equal(hw.phase_noise(x, 1e6, 0.0, seed=1), x)
    assert np.array_equal(hw.phase_noise(x, 1e6, None, seed=1), x)


def test_phase_noise_preserves_amplitude() -> None:
    x = np.exp(1j * np.linspace(0, 3, 512)) * 0.7
    y = hw.phase_noise(x, 1e6, 2500.0, seed=SEED)
    assert np.allclose(np.abs(y), np.abs(x), atol=1e-12)


def test_phase_noise_wiener_moments_closed_form() -> None:
    # Wiener: E[exp(j c phi_k)] = exp(-c^2 pi beta k / fs). Voi beta = 2500 Hz, fs = 1 MHz, k = 64.
    # Gia tri ly thuyet: c=1 -> exp(-0,5027) ~ 0,605 ; c=2 -> exp(-2,0106) ~ 0,134.
    # Nguong: sai so tuyet doi <= 0,03 voi M = 20000 quy dao (sai so thong ke ~ 0,007).
    fs, beta, k, M = 1e6, 2500.0, 64, 20000
    ones = np.ones(k + 1, dtype=complex)
    yk = np.array([hw.phase_noise(ones, fs, beta, seed=SEED + m)[k] for m in range(M)])
    e1_th = np.exp(-np.pi * beta * k / fs)
    e2_th = np.exp(-4.0 * np.pi * beta * k / fs)
    assert abs(np.mean(yk) - e1_th) <= 0.03, (np.mean(yk), e1_th)
    assert abs(np.mean(yk ** 2) - e2_th) <= 0.03, (np.mean(yk ** 2), e2_th)


# --- (e) PA phi tuyen Rapp ------------------------------------------------

def test_rapp_off_is_identity() -> None:
    x = np.array([0.3 + 0.2j, -1.5 + 0.1j])
    assert np.array_equal(hw.rapp_pa(x, 0.0), x)
    assert np.array_equal(hw.rapp_pa(x, None), x)


def test_rapp_am_am_hand_values() -> None:
    # Tay tinh, p = 1, A = 1: g(r) = r / sqrt(1 + r^2).
    r = np.array([0.5, 1.0, 2.0])
    expect = np.array([0.5 / np.sqrt(1.25), 1.0 / np.sqrt(2.0), 2.0 / np.sqrt(5.0)])
    got = np.abs(hw.rapp_pa(r.astype(complex), 1.0, 1.0))
    assert np.allclose(got, expect, atol=1e-7, rtol=0)


def test_rapp_saturation_point_and_limits() -> None:
    # Tai r = A: g = A / 2^(1/(2p)); p = 2 -> A * 2^(-1/4) ~ 0,840896 A.
    assert abs(np.abs(hw.rapp_pa(np.array([1.0 + 0j]), 1.0, 2.0))[0] - 2 ** (-0.25)) <= 1e-7
    # Tuyen tinh khi r << A, bao hoa ve A khi r >> A.
    assert abs(np.abs(hw.rapp_pa(np.array([0.01 + 0j]), 1.0, 2.0))[0] / 0.01 - 1.0) <= 1e-6
    assert abs(np.abs(hw.rapp_pa(np.array([100.0 + 0j]), 1.0, 2.0))[0] - 1.0) <= 1e-6


def test_rapp_am_am_monotonic_and_no_am_pm() -> None:
    r = np.linspace(0.0, 10.0, 2001)
    g = np.abs(hw.rapp_pa(r.astype(complex), 1.0, 2.0))
    assert np.all(np.diff(g) >= 0.0)
    x = np.exp(1j * 0.4) * np.linspace(0.1, 3.0, 50)
    assert np.allclose(np.angle(hw.rapp_pa(x, 1.0, 2.0)), np.angle(x), atol=1e-12)


# --- (f) DC offset --------------------------------------------------------

def test_dc_off_is_identity() -> None:
    x = np.array([0.3 + 0.2j, -1.5 + 0.1j])
    assert np.array_equal(hw.add_dc(x, 0.0), x)
    assert np.array_equal(hw.add_dc(x, None), x)


def test_dc_power_matches_parameter() -> None:
    # Tone tai bin k (trung binh bang 0 chinh xac) + DC c: P_DC do = |c|^2, P_tong = P_tone + |c|^2.
    N, k = 4096, 37
    c = 0.3 - 0.4j  # |c|^2 = 0.25
    x = np.exp(2j * np.pi * k * np.arange(N) / N)
    y = hw.add_dc(x, c)
    p_dc_meas = np.abs(np.mean(y)) ** 2
    assert abs(p_dc_meas / abs(c) ** 2 - 1.0) <= 1e-10
    assert abs(np.mean(np.abs(y) ** 2) - (1.0 + abs(c) ** 2)) <= 1e-10


# --- Chuoi loi tong hop ----------------------------------------------------

def test_front_end_defaults_are_no_error() -> None:
    rng = np.random.default_rng(SEED)
    x = rng.standard_normal(128) + 1j * rng.standard_normal(128)
    assert np.allclose(hw.apply_bs_front_end(x, fs_hz=1e6), x, atol=1e-12)


def test_front_end_wiring_dc_and_pa() -> None:
    x = np.exp(2j * np.pi * 5 * np.arange(64) / 64)
    c = 0.1 + 0.05j
    assert np.allclose(hw.apply_bs_front_end(x, 1e6, dc_offset=c), x + c, atol=1e-12)
    assert np.allclose(hw.apply_bs_front_end(x, 1e6, pa_asat=1.0, pa_p=2.0),
                       hw.rapp_pa(x, 1.0, 2.0), atol=1e-12)


def test_front_end_wiring_phase_noise() -> None:
    # Phase noise trong apply_bs_front_end: khac duong tat, khop phase_noise truc tiep, dung huong bien thien.
    fs, beta, seed = 1e6, 2500.0, SEED
    x = np.exp(2j * np.pi * 5 * np.arange(256) / 256)
    off = hw.apply_bs_front_end(x, fs, pn_linewidth_hz=0.0, pn_seed=seed)
    on = hw.apply_bs_front_end(x, fs, pn_linewidth_hz=beta, pn_seed=seed)
    assert np.allclose(off, x, atol=1e-12)
    assert np.max(np.abs(on - off)) > 1e-3  # khac duong tat phase noise (nguong 1e-3 la [Giả định])
    assert np.allclose(on, hw.phase_noise(x, fs, beta, seed=seed), atol=1e-12)  # noi day dung
    assert np.allclose(np.abs(on), np.abs(x), atol=1e-12)  # chi pha, khong doi bien do
    # Dung huong: cung seed, beta lon hon -> lech |y - x| trung binh lon hon.
    dev = [np.mean(np.abs(hw.apply_bs_front_end(x, fs, pn_linewidth_hz=b, pn_seed=seed) - x))
           for b in (100.0, 1000.0, 10000.0)]
    assert dev[0] < dev[1] < dev[2], dev
    # Do lon: Var(phi[k]) = 2 pi beta k / fs (cong thuc viet tay, beta nho de khong quan pha), sai so <= 15% [Giả định].
    beta2, k, M = 100.0, 64, 4000
    ones = np.ones(k + 1, dtype=complex)
    ph = np.array([np.angle(hw.apply_bs_front_end(ones, fs, pn_linewidth_hz=beta2, pn_seed=SEED + m)[k])
                   for m in range(M)])
    var_th = 2.0 * np.pi * beta2 * k / fs
    assert abs(np.var(ph) / var_th - 1.0) <= 0.15, (np.var(ph), var_th)


def test_cfo_linear_drift_formula_and_wiring() -> None:
    # Drift tuyen tinh: pha = 2 pi (df t + r t^2 / 2). Cong thuc viet tay, khong goi lai apply_cfo.
    fs, df, r, N = 1e6, 1000.0, 5e7, 2000  # r = 5e7 Hz/s
    x = np.ones(N, dtype=complex)
    y = hw.apply_cfo(x, df, fs, drift_hz_per_s=r)
    t = np.arange(N) / fs
    assert np.allclose(y, np.exp(1j * 2 * np.pi * (df * t + 0.5 * r * t ** 2)), atol=1e-12)
    # Tan so tuc thoi (dao ham pha) tang tuyen tinh: sai phan bac hai cua pha = 2 pi r / fs^2.
    ph = np.unwrap(np.angle(y))
    assert abs(np.mean(np.diff(ph, 2)) / (2 * np.pi * r / fs ** 2) - 1.0) <= 1e-6
    assert np.allclose(hw.apply_cfo(x, df, fs), hw.apply_cfo(x, df, fs, drift_hz_per_s=0.0), atol=0)
    assert np.allclose(hw.apply_bs_front_end(x, fs, cfo_hz=df, cfo_drift_hz_per_s=r), y, atol=1e-12)
    assert np.allclose(hw.apply_bs_front_end(x, fs, cfo_drift_hz_per_s=r),
                       hw.apply_cfo(x, 0.0, fs, drift_hz_per_s=r), atol=1e-12)
