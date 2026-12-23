"""Cocotb toolchain smoke test T1.3: test_cmul với dữ liệu giả.

Chạy qua: .venv/bin/python scripts/run_t1_3_cocotb.py
"""

from __future__ import annotations

import random

import cocotb
from cocotb.triggers import Timer

IN_BITS = 8
OUT_BITS = 18


def _set_signed(handle, value: int, bits: int) -> None:
    handle.value = value & ((1 << bits) - 1)


def _get_signed(handle, bits: int) -> int:
    raw = int(handle.value)
    if raw & (1 << (bits - 1)):
        raw -= 1 << bits
    return raw


@cocotb.test()
async def test_cmul_T1_3(dut) -> None:
    """Dữ liệu giả cố định + ngẫu nhiên có seed, so với Python int."""
    vectors = [
        (0, 0, 0, 0),
        (1, 2, 3, 4),
        (-5, 6, 7, -8),
        (127, 0, 0, 127),
        (-128, -128, -128, -128),
        (-128, 127, 127, -128),
        (12, -34, -56, 78),
    ]
    rng = random.Random(20261224)
    vectors += [
        tuple(rng.randint(-128, 127) for _ in range(4)) for _ in range(25)
    ]

    for ar, ai, br, bi in vectors:
        _set_signed(dut.a_re, ar, IN_BITS)
        _set_signed(dut.a_im, ai, IN_BITS)
        _set_signed(dut.b_re, br, IN_BITS)
        _set_signed(dut.b_im, bi, IN_BITS)
        await Timer(1, unit="ns")

        got_re = _get_signed(dut.out_re, OUT_BITS)
        got_im = _get_signed(dut.out_im, OUT_BITS)
        exp_re = ar * br - ai * bi
        exp_im = ar * bi + ai * br
        assert got_re == exp_re, f"re mismatch for {(ar, ai, br, bi)}: {got_re} != {exp_re}"
        assert got_im == exp_im, f"im mismatch for {(ar, ai, br, bi)}: {got_im} != {exp_im}"

    dut._log.info("test_cmul_T1_3: %d vectors PASS", len(vectors))
