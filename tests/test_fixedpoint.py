"""Pytest cho mo hinh fixed-point va chuoi isac_ris_top (G1, T4.7, T5.7, T7.2)."""
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "fixedpoint"))
import isac_ris_fx as fx  # noqa: E402


def test_wrap_boundaries():
    assert fx.wrap(32767, 16) == 32767
    assert fx.wrap(32768, 16) == -32768
    assert fx.wrap(-32769, 16) == 32767
    assert fx.wrap(65536, 16) == 0


def test_cmul_exact_vs_complex():
    rng = np.random.default_rng(0)
    for _ in range(2000):
        a = complex(int(rng.integers(-128, 128)), int(rng.integers(-128, 128)))
        b = complex(int(rng.integers(-128, 128)), int(rng.integers(-128, 128)))
        pr, pi = fx.cmul(int(a.real), int(a.imag), int(b.real), int(b.imag))
        assert (pr, pi) == (int((a * b).real), int((a * b).imag))


def test_corr_matches_signed_sum():
    rng = np.random.default_rng(1)
    for _ in range(500):
        win = [int(v) for v in rng.integers(-128, 128, size=fx.L)]
        expect = sum((1 if (fx.CODE >> (fx.L - 1 - k)) & 1 else -1) * win[k] for k in range(fx.L))
        assert fx.corr(win) == expect


def test_bit_width_headroom():
    """T5.4/T5.5: tx 8-bit va pha don vi cho |thanh phan refl| <= 128 va |corr| <= 4*128.
    Dai nay nam gon trong 9-bit va 11-bit co dau; RTL hien dung 17 va 16 bit (du)."""
    tx = np.arange(-128, 128)
    worst = 0
    for code in range(4):
        pr, pi = fx.PH[code]
        for a in tx:
            for b in tx:
                r, im = fx.cmul(int(a), int(b), pr, pi)
                worst = max(worst, abs(r), abs(im))
    assert worst <= 128
    assert fx.L * 128 <= 2 ** 10 - 1


def test_chain_matches_golden_file():
    vec = os.path.join(ROOT, "tb", "vectors")
    if not os.path.exists(os.path.join(vec, "corr_exp.hex")):
        pytest.skip("chay tests/gen_vectors.py truoc")
    tx_re = np.array([int(x, 16) for x in open(os.path.join(vec, "tx_re.hex")).read().split()], dtype=np.int64)
    tx_im = np.array([int(x, 16) for x in open(os.path.join(vec, "tx_im.hex")).read().split()], dtype=np.int64)
    tx_re = np.where(tx_re > 127, tx_re - 256, tx_re)
    tx_im = np.where(tx_im > 127, tx_im - 256, tx_im)
    codes = np.array([int(x, 16) for x in open(os.path.join(vec, "ris_code.hex")).read().split()])
    exp = np.array([int(x, 16) for x in open(os.path.join(vec, "corr_exp.hex")).read().split()], dtype=np.int64)
    exp = np.where(exp > 32767, exp - 65536, exp)
    got = fx.chain(tx_re, tx_im, codes)
    assert np.array_equal(got, exp)


@pytest.mark.skipif(shutil.which("iverilog") is None or shutil.which("vvp") is None,
                    reason="can iverilog va vvp")
def test_rtl_chain_bit_exact(tmp_path):
    srcs = ["rtl/cmul.v", "rtl/ris_phase.v", "rtl/delay_line.v", "rtl/isac_corr.v",
            "rtl/isac_ris_top.v", "tb/tb_chain_golden.v"]
    exe = str(tmp_path / "sim_chain")
    subprocess.run(["iverilog", "-g2012", "-o", exe] + srcs, cwd=ROOT, check=True)
    out = subprocess.run(["vvp", "-n", exe], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    assert "TB_RESULT: PASS cycles=2060 mismatches=0" in out
