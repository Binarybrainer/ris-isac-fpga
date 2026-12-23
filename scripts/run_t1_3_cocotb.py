#!/usr/bin/env python3
"""Chạy cocotb test_cmul_T1_3 với Icarus Verilog 12.0 (D3, T1.3).

Ghi JUnit: reports/junit_t1_3.xml
Trả mã khác 0 nếu test fail hoặc không có testcase.
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from cocotb_tools.runner import get_runner

ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "reports" / "sim_build_t1_3"
RESULTS_XML = ROOT / "reports" / "junit_t1_3.xml"
SEED = 20261224


def _check_results(xml_path: Path) -> int:
    root = ET.parse(xml_path).getroot()
    suites = list(root.iter("testsuite"))
    testcases = list(root.iter("testcase"))
    failures = sum(1 for tc in testcases if tc.find("failure") is not None or tc.find("error") is not None)
    skipped = sum(1 for tc in testcases if tc.find("skipped") is not None)
    print(
        f"cocotb summary: tests={len(testcases)} failures={failures} "
        f"skipped={skipped} suites={len(suites)}"
    )
    return 0 if testcases and failures == 0 and skipped == 0 else 1


def main() -> int:
    RESULTS_XML.parent.mkdir(parents=True, exist_ok=True)
    runner = get_runner("icarus")
    runner.build(
        sources=[ROOT / "rtl" / "cmul_smoke.v"],
        hdl_toplevel="cmul_smoke",
        build_dir=BUILD_DIR,
        always=True,
        timescale=("1ns", "1ps"),
    )
    result_path = runner.test(
        hdl_toplevel="cmul_smoke",
        test_module="cocotb_t1_3_cmul",
        test_dir=ROOT / "tb",
        testcase="test_cmul_T1_3",
        seed=SEED,
        build_dir=BUILD_DIR,
        results_xml=str(RESULTS_XML),
    )
    print(f"cocotb results: {result_path}")
    return _check_results(Path(result_path))


if __name__ == "__main__":
    sys.exit(main())
