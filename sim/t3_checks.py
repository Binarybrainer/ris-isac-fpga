"""Số tham chiếu của mô hình T3 (paper/model/system_model.md). Không ngẫu nhiên: kết quả tất định.

Đơn vị: tần số Hz, thời gian s, khoảng cách m, vận tốc m/s, góc rad.
Chạy: python sim/t3_checks.py
"""

from __future__ import annotations

import cmath
import math

C = 299_792_458.0
FC = 5.8e9
LAM = C / FC
DF = 30e3          # khoảng cách subcarrier [Hz]
K = 1024           # số subcarrier
B = K * DF         # băng thông [Hz]
NU = 0.25          # tỉ lệ CP
TS = (1 + NU) / DF # thời gian ký hiệu OFDM kèm CP [s]
M = 128            # số ký hiệu OFDM trong khung
NX = 8             # RIS 8x8
D = NX * LAM / 2   # khẩu độ RIS [m]


def sinc2_loss_db(b: int) -> float:
    """Mất mát pha lượng tử b bit so với pha liên tục, dB."""
    x = math.pi / 2**b
    return 10 * math.log10((math.sin(x) / x) ** 2)


def range_resolution() -> float:
    return C / (2 * B)


def velocity_resolution() -> float:
    return LAM / (2 * M * TS)


def r_max() -> float:
    return C / (2 * DF)


def v_max() -> float:
    return LAM / (4 * TS)


def near_field_boundary() -> float:
    return 2 * D * D / LAM


def log10_configs(n: int, b: int) -> float:
    """log10 số cấu hình pha rời rạc (2^b)^n."""
    return n * b * math.log10(2)


def ambiguity_delay(tau: float) -> float:
    """|χ(τ, 0)| chuẩn hóa cho chuỗi K subcarrier, không phụ thuộc Doppler."""
    s = sum(cmath.exp(-2j * math.pi * k * DF * tau) for k in range(K))
    return abs(s) / K


if __name__ == "__main__":
    print(f"B = {B/1e6:.2f} MHz, lambda = {LAM*100:.2f} cm, Ts = {TS*1e6:.3f} us")
    for b in range(1, 5):
        print(f"sinc2 loss b={b}: {sinc2_loss_db(b):.3f} dB")
    print(f"range res = {range_resolution():.3f} m")
    print(f"velocity res = {velocity_resolution():.3f} m/s")
    print(f"R_max = {r_max():.1f} m, v_max = {v_max():.1f} m/s")
    print(f"near-field boundary 2D^2/lambda = {near_field_boundary():.3f} m")
    print(f"log10 configs N=64 b=1: {log10_configs(64,1):.2f}")
    print(f"|chi(0)| = {ambiguity_delay(0):.3f}; |chi(1/B)| = {ambiguity_delay(1/B):.2e}")
