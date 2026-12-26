"""Sinh golden vectors cho chuoi isac_ris_top (T5.7). Seed co dinh (T1.5).

Ghi cac file hex vao tb/vectors/ (chay tu thu muc goc repo):
  tx_re.hex, tx_im.hex (2 ky tu hex, int8), ris_code.hex (1 ky tu, 2-bit),
  corr_exp.hex (4 ky tu, int16 bu 2).
"""
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "fixedpoint"))
import isac_ris_fx as fx  # noqa: E402

SEED = 1
N_RANDOM = 2000


def build_inputs():
    rng = np.random.default_rng(SEED)
    # ca bien truoc: gia tri cuc tri cua int8, moi pha
    edge = []
    for re_v in (-128, -1, 0, 1, 127):
        for im_v in (-128, 0, 127):
            for code in range(4):
                edge.append((re_v, im_v, code))
    rand = [(int(rng.integers(-128, 128)), int(rng.integers(-128, 128)), int(rng.integers(0, 4)))
            for _ in range(N_RANDOM)]
    allv = edge + rand
    tx_re = np.array([v[0] for v in allv])
    tx_im = np.array([v[1] for v in allv])
    codes = np.array([v[2] for v in allv])
    return tx_re, tx_im, codes


def main():
    tx_re, tx_im, codes = build_inputs()
    corr = fx.chain(tx_re, tx_im, codes)
    out = os.path.join(ROOT, "tb", "vectors")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "tx_re.hex"), "w") as f:
        f.writelines(f"{int(v) & 0xFF:02x}\n" for v in tx_re)
    with open(os.path.join(out, "tx_im.hex"), "w") as f:
        f.writelines(f"{int(v) & 0xFF:02x}\n" for v in tx_im)
    with open(os.path.join(out, "ris_code.hex"), "w") as f:
        f.writelines(f"{int(v):x}\n" for v in codes)
    with open(os.path.join(out, "corr_exp.hex"), "w") as f:
        f.writelines(f"{int(v) & 0xFFFF:04x}\n" for v in corr)
    print(f"vectors: {len(corr)} cycles; corr min={corr.min()} max={corr.max()}")


if __name__ == "__main__":
    main()
