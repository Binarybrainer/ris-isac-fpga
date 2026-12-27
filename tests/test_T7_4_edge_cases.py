"""Kiem tra T7.4: hil/edge_cases.py (ca bien bao hoa, tran, 0, mat khung, cap nhat RIS).

Chi kiem tra du lieu ca bien; khong goi RTL. Tham so [Giả định] den khi T5.5 va T6.13 chot.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hil import edge_cases as ec  # noqa: E402

CASES = ec.build_cases()
BY_TYPE = {t: [c for c in CASES if c["type"] == t] for t in ec.TYPES}
REQUIRED = ("id", "type", "name", "description", "input", "params", "expected")


def test_ids_unique_and_fields_present():
    ids = [c["id"] for c in CASES]
    assert len(ids) == len(set(ids)), "id trung lap"
    for c in CASES:
        for key in REQUIRED:
            assert key in c, f"{c.get('id')} thieu truong {key}"
            assert c[key] not in (None, "", {}), f"{c['id']} truong {key} rong"
        assert c["type"] in ec.TYPES


def test_every_type_has_cases():
    for t in ec.TYPES:
        assert BY_TYPE[t], f"thieu ca loai {t}"


def test_saturation_cases_touch_boundary_by_value():
    sat = BY_TYPE["bao_hoa"]
    assert len(sat) >= 3
    for c in sat:
        vals = np.array(c["input"]["samples_iq"], dtype=int).ravel()
        touches = bool(np.any((vals == ec.QMAX) | (vals == ec.QMIN)))
        assert touches == c["params"]["touches_boundary"], c["id"]
        assert np.all((vals >= ec.QMIN) & (vals <= ec.QMAX)), c["id"]
    boundary = [c for c in sat if c["params"]["touches_boundary"]]
    assert len(boundary) >= 3
    assert any(c["id"] == "SAT-01" for c in boundary)
    assert any(c["id"] == "SAT-02" for c in boundary)


def test_overflow_cases_exceed_output_range():
    ovf = BY_TYPE["tran"]
    assert len(ovf) >= 3
    for c in ovf:
        p = c["params"]
        if "exact_value" in p:
            assert ec.out_of_range(p["exact_value"], p["out_bits"]), c["id"]
        else:
            assert ec.out_of_range(p["exact_re"], p["out_bits"]) or ec.out_of_range(
                p["exact_im"], p["out_bits"]), c["id"]


def test_zero_cases_are_all_zero():
    zc = {c["id"]: c for c in BY_TYPE["zero"]}
    frame = zc["ZER-01"]
    samples = ec.materialize_zero(frame)
    assert samples.size == ec.FRAME_SAMPLES
    assert np.all(samples == 0)
    taps = np.array(zc["ZER-02"]["input"]["channel_taps"])
    assert np.all(taps == 0)
    assert zc["ZER-03"]["params"]["pilot_zero"] is True


def test_frame_loss_has_fewer_symbols_than_standard():
    loss = BY_TYPE["mat_khung"]
    assert len(loss) >= 3
    for c in loss:
        p = c["params"]
        assert p["n_symbols_std"] == ec.N_SYM_STD
        assert p["n_symbols_present"] < p["n_symbols_std"], c["id"]
        assert c["input"]["n_symbols_present"] == p["n_symbols_present"], c["id"]


def test_cp_cut_cases_keep_fewer_samples_than_standard():
    for c in BY_TYPE["cp_cat"]:
        assert c["params"]["cp_kept"] < c["params"]["cp_len"], c["id"]


def test_ris_update_positions_within_symbol():
    for c in BY_TYPE["cap_nhat_ris"]:
        t = c["params"]["t_update_sample"]
        assert 0 <= t < ec.SYM_LEN, c["id"]


def test_all_cases_flag_assumed_parameters():
    for c in CASES:
        assert c.get("assumed") is True, c["id"]
        assert c["assumed_params"], c["id"]


def test_ris03_is_last_sample_of_symbol():
    c = {c["id"]: c for c in CASES}["RIS-03"]
    assert c["params"]["t_update_sample"] == ec.SYM_LEN - 1


def test_overflow_reference_values_handwritten():
    # Giá trị viết tay với IQ_BITS=16, ACC_BITS=32, CORR_WINDOW=8 (không lấy từ module)
    assert (ec.IQ_BITS, ec.ACC_BITS, ec.CORR_WINDOW) == (16, 32, 8)
    ovf = {c["id"]: c for c in BY_TYPE["tran"]}
    assert ovf["OVF-01"]["params"]["exact_value"] == 65534
    assert ovf["OVF-02"]["params"]["exact_value"] == 1073741824
    assert ovf["OVF-03"]["params"]["exact_value"] == 8589410312
    assert ovf["OVF-04"]["params"]["exact_im"] == 2147352578
    assert ovf["OVF-04"]["params"]["exact_re"] == 0
    # ngưỡng tay: 16 bit có dấu [-32768, 32767]; 32 bit [-2147483648, 2147483647]
    assert ec.out_of_range(32768, 16) and not ec.out_of_range(32767, 16)
    assert ec.out_of_range(-32769, 16) and not ec.out_of_range(-32768, 16)
    assert ec.out_of_range(2147483648, 32) and not ec.out_of_range(2147483647, 32)
    assert ec.out_of_range(ovf["OVF-03"]["params"]["exact_value"], 32)
    assert ec.out_of_range(ovf["OVF-04"]["params"]["exact_im"], 16)
