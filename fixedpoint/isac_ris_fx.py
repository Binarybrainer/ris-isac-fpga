"""Mo hinh fixed-point bit-exact cho chuoi rtl/isac_ris_top (T5.3, T5.7).

Mo hinh tinh gia tri ly thuyet cua chuoi khi cmul tuc thoi (khong co thanh ghi).
RTL co cmul pipeline 3 tang: tren chuoi, dau ra o chu ky i tuong ung exp[i-3]
(tb/tb_chain_golden.v dung DLAT=3). Cac cong thuc dung nhu sau:
  - ris_phase: tra bang 2-bit
  - cmul: nhan phuc, dau ra 17-bit (bo qua tre pipeline)
  - delay_line: DEPTH thanh ghi, doc phan tu cuoi
  - isac_corr: cua so L thanh ghi, tong co dau, dau ra 16-bit (boc modulo 2^16)
"""
import numpy as np

DEPTH = 3
L = 4
CODE = 0b1011          # bit (L-1-k) chon dau nhanh k: 1 -> +, 0 -> -
W_REFL = 17
W_OUT = 16
PH = {0: (1, 0), 1: (0, 1), 2: (-1, 0), 3: (0, -1)}


def wrap(v, bits):
    """Boc so nguyen co dau ve dai [-2^(bits-1), 2^(bits-1)-1] (nhu gan Verilog)."""
    m = 1 << bits
    v &= m - 1
    return v - m if v >= (1 << (bits - 1)) else v


def cmul(ar, ai, br, bi):
    return wrap(ar * br - ai * bi, W_REFL), wrap(ar * bi + ai * br, W_REFL)


def corr(win):
    acc = 0
    for k in range(L):
        s = 1 if (CODE >> (L - 1 - k)) & 1 else -1
        acc += s * win[k]
    return wrap(acc, W_OUT)


def chain(tx_re, tx_im, codes):
    """Chay chuoi tren day dau vao, tra ve corr_out sau moi canh."""
    dl = [(0, 0)] * DEPTH
    win = [0] * L
    out = np.zeros(len(codes), dtype=np.int64)
    for i in range(len(codes)):
        echo_pre = dl[DEPTH - 1][0]
        pr, pi = PH[int(codes[i])]
        refl = cmul(int(tx_re[i]), int(tx_im[i]), pr, pi)
        dl = [refl] + dl[:-1]
        win = [echo_pre] + win[:-1]
        out[i] = corr(win)
    return out
