"""cocotb test for rtl/cmul.v (T6.4): bit-exact against a Python complex product.

Run: python tests/cocotb/test_cmul.py   (needs cocotb 2.x and iverilog)
Output of cmul is checked DLAT=3 edges after each input sample is applied.
"""
import random
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

ROOT = Path(__file__).resolve().parents[2]
DLAT = 3


def ref(ar, ai, br, bi):
    return (ar * br - ai * bi, ar * bi + ai * br)


@cocotb.test()
async def cmul_matches_python(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    dut.rst.value = 1
    dut.a_re.value = dut.a_im.value = dut.b_re.value = dut.b_im.value = 0
    for _ in range(2):
        await RisingEdge(dut.clk)
    dut.rst.value = 0

    edges = [-128, -1, 0, 1, 127]
    vecs = [(a, b, c, d) for a in edges for b in edges for c in edges for d in edges]
    rnd = random.Random(1)
    vecs += [tuple(rnd.randint(-128, 127) for _ in range(4)) for _ in range(2000)]
    exp = [ref(*v) for v in vecs]

    for i in range(len(vecs) + DLAT):
        if i < len(vecs):
            ar, ai, br, bi = vecs[i]
        else:
            ar = ai = br = bi = 0
        dut.a_re.value, dut.a_im.value = ar, ai
        dut.b_re.value, dut.b_im.value = br, bi
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
        if i >= DLAT:
            j = i - DLAT
            got = (dut.p_re.value.to_signed(), dut.p_im.value.to_signed())
            assert got == exp[j], f"idx={j} in={vecs[j]} got={got} exp={exp[j]}"
    dut._log.info(f"PASS: {len(vecs)} vectors bit-exact")


def run():
    from cocotb_tools.runner import get_runner

    runner = get_runner("icarus")
    build = ROOT / "build" / "cocotb_cmul"
    runner.build(
        sources=[ROOT / "rtl" / "cmul.v"],
        hdl_toplevel="cmul",
        build_dir=build,
        always=True,
        timescale=("1ns", "1ps"),
    )
    runner.test(
        hdl_toplevel="cmul",
        test_module="test_cmul",
        build_dir=build,
        test_dir=Path(__file__).parent,
    )


if __name__ == "__main__":
    run()
