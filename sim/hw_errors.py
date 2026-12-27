"""Mo hinh loi phan cung BS/SDR (T4.23). Moi loi bat/tat bang tham so (0 hoac None = khong loi).

Quy uoc:
  - Tin hieu phuc x = I + jQ, bien do tuong doi (khong thu nguyen); fs, df tinh bang Hz.
  - Lech IQ: lech bien do eps tinh bang dB, lech pha phi tinh bang do. Nhanh Q bi nhan g = 10^(eps/20)
    va tron pha phi: y_I = I, y_Q = g (Q cos(phi) - I sin(phi)). Dang phuc: y = mu x + nu x*,
    |mu|^2 = (1 + 2 g cos phi + g^2)/4, |nu|^2 = (1 - 2 g cos phi + g^2)/4.
    Ti so anh (IRR, tuyen tinh) = |mu|^2/|nu|^2 = (1 + 2g cos phi + g^2)/(1 - 2g cos phi + g^2).
  - Luong tu ADC/DAC b bit, mid-rise dong deu, toan thang ±fs, bao hoa khi |x| > fs (bao hoa theo tung I, Q):
    Delta = 2 fs / 2^b, tai tao (k + 1/2) Delta, k in [-2^(b-1), 2^(b-1) - 1].
    Nhieu luong tu Delta^2/12 khi khong bao hoa. SQNR ly thuyet (cong thuc luong tu deu):
      - sin day thang (A = fs): 10 log10(1.5 * 4^b) = 6.02 b + 1.76 dB.
      - Gauss sigma = 1 voi nguong X_m = L * sigma (bo qua qua tai): 10 log10(3 * 4^b / L^2) = 6.02 b + 4.77 - 20 log10 L dB.
        Voi Gauss, cong thuc 6.02 b + 1.76 KHONG dung (lech ~ -7 dB khi L = 4).
  - CFO: y[n] = x[n] exp(j 2 pi df n / fs). Lech ppm: df = fc * ppm * 1e-6 (Hz).
  - Thu tu chuoi thu: CFO -> lech IQ -> luong tu ADC.

Gia tri phan cung mau [Giả định] (chua doi chieu datasheet, chua chon thiet bi that):
  lech IQ ~0,5 dB / ~3 deg; ADC 12 bit; CFO vai ppm o tan so mang. Khong dung lam mac dinh trong module.
"""
import numpy as np


def iq_imbalance(x, amp_db=0.0, phase_deg=0.0):
    """Ap dung lech IQ (bien do dB, pha do) len tin hieu phuc x."""
    x = np.asarray(x, dtype=complex)
    g = 10.0 ** (float(amp_db) / 20.0)
    phi = np.deg2rad(float(phase_deg))
    I = x.real
    Q = x.imag
    return I + 1j * g * (Q * np.cos(phi) - I * np.sin(phi))


def iq_irr_theory(amp_db, phase_deg):
    """Ti so anh tuyen tinh theo cong thuc (xem docstring)."""
    g = 10.0 ** (float(amp_db) / 20.0)
    c = np.cos(np.deg2rad(float(phase_deg)))
    return (1.0 + 2.0 * g * c + g * g) / (1.0 - 2.0 * g * c + g * g)


def quantize(x, bits, full_scale=1.0):
    """Luong tu dong deu mid-rise b bit, bao hoa tai ±full_scale; bits None = khong luong tu."""
    x = np.asarray(x)
    if bits is None:
        return x.copy()
    if np.iscomplexobj(x):
        return quantize(x.real, bits, full_scale) + 1j * quantize(x.imag, bits, full_scale)
    b = int(bits)
    step = 2.0 * float(full_scale) / (2 ** b)
    lo, hi = -(2 ** (b - 1)), 2 ** (b - 1) - 1
    k = np.clip(np.floor(x / step), lo, hi)
    return (k + 0.5) * step


def sqnr_theory_db(bits, signal="sine", loading=4.0):
    """SQNR ly thuyet cua luong tu deu (xem docstring). signal: 'sine' hoac 'gauss'."""
    if signal == "sine":
        return 10.0 * np.log10(1.5 * 4.0 ** bits)
    if signal == "gauss":
        return 10.0 * np.log10(3.0 * 4.0 ** bits / float(loading) ** 2)
    raise ValueError("signal phai la 'sine' hoac 'gauss'")


def apply_cfo(x, df_hz, fs_hz):
    """Xoay pha do lech tan so song mang: y[n] = x[n] exp(j 2 pi df n / fs)."""
    x = np.asarray(x, dtype=complex)
    t = np.arange(x.size) / float(fs_hz)
    return x * np.exp(1j * 2.0 * np.pi * float(df_hz) * t)


def cfo_from_ppm(fc_hz, ppm):
    """Lech tan so (Hz) do sai so dao dong ppm tai tan so mang fc_hz."""
    return float(fc_hz) * float(ppm) * 1e-6


def apply_bs_front_end(x, fs_hz, cfo_hz=0.0, iq_amp_db=0.0, iq_phase_deg=0.0,
                       adc_bits=None, full_scale=1.0):
    """Chuoi loi: CFO -> lech IQ -> luong tu ADC. Mac dinh (0, 0, 0, None) la khong loi."""
    y = apply_cfo(x, cfo_hz, fs_hz) if cfo_hz else np.asarray(x, dtype=complex)
    y = iq_imbalance(y, iq_amp_db, iq_phase_deg)
    return quantize(y, adc_bits, full_scale)
