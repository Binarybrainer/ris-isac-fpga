"""Ca bien T7.4 (PLAN): bao hoa, tran, dau vao 0, mat khung, cap nhat cau hinh RIS giua khung.

Chi la du lieu thuan: KHONG goi RTL, KHONG mo phong. Moi ca co:
  id (duy nhat), type, name, description, input (du lieu cu the),
  params (tham so, bit-width, nguong), expected (ky vong dinh tinh, khong phai so do).

Tham so ghi [Giả định] den khi T5.5 chot bit-width va T6.13 chot khung/CP/cua so cap nhat RIS.
"""

from __future__ import annotations

import numpy as np

IQ_BITS = 16            # [Giả định] do rong bit I/Q dau vao, chot tai T5.5
ACC_BITS = 32           # [Giả định] do rong bo cong don cua so tuong quan
N_FFT = 64              # [Giả định] kich thuoc FFT
CP_LEN = 16             # [Giả định] do dai CP (mau)
N_SYM_STD = 14          # [Giả định] so ky hieu OFDM chuan trong mot khung (gom preamble)
PREAMBLE_SYM = 2        # [Giả định] so ky hieu preamble trong khung
CORR_WINDOW = 8         # [Giả định] do dai cua so tuong quan L
SYM_LEN = N_FFT + CP_LEN
FRAME_SAMPLES = N_SYM_STD * SYM_LEN

QMAX = 2 ** (IQ_BITS - 1) - 1
QMIN = -(2 ** (IQ_BITS - 1))

TYPES = ("bao_hoa", "tran", "zero", "mat_khung", "cp_cat", "cap_nhat_ris")


ASSUMED_BY_TYPE = {
    "bao_hoa": ("IQ_BITS",),
    "tran": ("IQ_BITS", "ACC_BITS", "CORR_WINDOW"),
    "zero": ("N_FFT", "CP_LEN", "N_SYM_STD"),
    "mat_khung": ("N_SYM_STD", "PREAMBLE_SYM"),
    "cp_cat": ("CP_LEN", "N_SYM_STD"),
    "cap_nhat_ris": ("N_FFT", "CP_LEN"),
}


def _case(cid, ctype, name, description, inp, params, expected):
    return {
        "id": cid,
        "type": ctype,
        "name": name,
        "description": description,
        "input": inp,
        "params": params,
        "expected": expected,
    }


def _sat_cases():
    tail = lambda i, q: [[i, q]] * 4  # noqa: E731 - 4 mau cung gia tri
    return [
        _case("SAT-01", "bao_hoa", "bao hoa duong", "I=Q=max dai dương",
              {"samples_iq": tail(QMAX, QMAX)},
              {"iq_bits": IQ_BITS, "touches_boundary": True},
              "Mau dat dung bien duong; sau luong tu/bao hoa khong vuot QMAX."),
        _case("SAT-02", "bao_hoa", "bao hoa am", "I=Q=min (bien am)",
              {"samples_iq": tail(QMIN, QMIN)},
              {"iq_bits": IQ_BITS, "touches_boundary": True},
              "Mau dat dung bien am; khong tran ra duoi QMIN."),
        _case("SAT-03", "bao_hoa", "bao hoa lan dau", "I=max, Q=min",
              {"samples_iq": tail(QMAX, QMIN)},
              {"iq_bits": IQ_BITS, "touches_boundary": True},
              "Hai thanh phan cham hai bien khac dau; xu ly doc lap I va Q."),
        _case("SAT-04", "bao_hoa", "ngay duoi bien duong", "I=Q=max-1",
              {"samples_iq": tail(QMAX - 1, QMAX - 1)},
              {"iq_bits": IQ_BITS, "touches_boundary": False},
              "Khong bi cat som: gia tri nam duoi bien giu nguyen."),
        _case("SAT-05", "bao_hoa", "ngay tren bien am", "I=Q=min+1",
              {"samples_iq": tail(QMIN + 1, QMIN + 1)},
              {"iq_bits": IQ_BITS, "touches_boundary": False},
              "Khong bi cat som: gia tri nam tren bien am giu nguyen."),
    ]


def _ovf_cases():
    return [
        _case("OVF-01", "tran", "tong hai max",
              "a+b voi a=b=QMAX",
              {"op": "add", "a": QMAX, "b": QMAX},
              {"out_bits": IQ_BITS, "exact_value": 2 * QMAX},
              "Tong vuot dai IQ_BITS; phai bao hoa hoac boc theo thiet ke, khong tu y."),
        _case("OVF-02", "tran", "tich hai min",
              "a*b voi a=b=QMIN (tich duong 2^(2*IQ_BITS-2))",
              {"op": "mul", "a": QMIN, "b": QMIN},
              {"out_bits": IQ_BITS, "exact_value": QMIN * QMIN},
              "Tich vuot dai dau ra IQ_BITS; kiem tra ap dung bao hoa hoac boc dung."),
        _case("OVF-03", "tran", "tong cua so tuong quan",
              "tong CORR_WINDOW tich QMAX*QMAX vuot ACC_BITS",
              {"op": "corr_sum", "terms": [[QMAX, QMAX]] * CORR_WINDOW},
              {"out_bits": ACC_BITS, "exact_value": CORR_WINDOW * QMAX * QMAX},
              "Bo cong don tran; can xac nhan do rong ACC_BITS du cho cua so L."),
        _case("OVF-04", "tran", "nhan phuc bien",
              "(QMAX+jQMAX)*(QMAX+jQMAX): phan thuc 0, phan ao 2*QMAX^2",
              {"op": "cmul", "a": [QMAX, QMAX], "b": [QMAX, QMAX]},
              {"out_bits": IQ_BITS, "exact_re": 0, "exact_im": 2 * QMAX * QMAX},
              "Phan ao vuot IQ_BITS; kiem tra ket qua sau nhan phuc."),
    ]


def _zero_cases():
    return [
        _case("ZER-01", "zero", "khung toan 0",
              "Toan bo mau khung bang 0",
              {"n_samples": FRAME_SAMPLES, "fill": 0},
              {"n_symbols": N_SYM_STD, "sym_len": SYM_LEN},
              "Dau ra phai toan 0 (hoac trang thai khong co tin hieu), khong nhieu gia."),
        _case("ZER-02", "zero", "kenh bang 0",
              "Tin hieu phat khac 0 nhung he so kenh h=0",
              {"n_samples": FRAME_SAMPLES, "fill": "nonzero_tx",
               "channel_taps": [[0, 0]] * 3},
              {"n_symbols": N_SYM_STD, "channel_zero": True},
              "Khong duoc chia cho 0 khi uoc luong kenh; can co co bao loi/bo qua ro rang."),
        _case("ZER-03", "zero", "pilot bang 0",
              "Pilot dung de uoc luong kenh LS bang 0",
              {"n_samples": FRAME_SAMPLES, "fill": "nonzero_data",
               "pilot_zero": True},
              {"n_symbols": N_SYM_STD, "pilot_zero": True},
              "Uoc luong LS co nguy co chia cho 0; kiem tra duong xu ly khong chia (T5.6)."),
    ]


def _frame_cases():
    def _lost(cid, name, desc, dropped, n_pre, expected, extra=None):
        p = {"n_symbols_present": N_SYM_STD - len(dropped),
             "dropped_symbols": dropped,
             "preamble_present": n_pre,
             "n_symbols_std": N_SYM_STD}
        if extra:
            p.update(extra)
        return _case(cid, "mat_khung", name, desc,
                     {"n_symbols_present": p["n_symbols_present"]}, p, expected)

    return [
        _lost("LOS-01", "mat 1 ky hieu", "Thieu mot ky hieu OFDM giua khung",
              [5], True, "Phat hien thieu ky hieu; khong xuat ket qua tu ky hieu gia."),
        _lost("LOS-02", "mat 3 ky hieu", "Thieu lien tiep ba ky hieu [Giả định]",
              [4, 5, 6], True, "Co bao loi/bo khung; khong ghep du lieu sai thu tu."),
        _lost("LOS-03", "mat preamble", "Thieu ky hieu preamble",
              [0, 1][:PREAMBLE_SYM], False,
              "Khong khoa khung duoc (T6.13); khong dong bo sai vi tri."),
        _lost("LOS-04", "mat ky hieu dau", "Khung bat dau lech, mat ky hieu dau",
              [0], True, "Phat hien lech khung; khong doan nham chi so."),
        _lost("LOS-05", "khung rong", "Khong con ky hieu nao",
              list(range(N_SYM_STD)), False, "Bao khung rong; khong tao du lieu gia."),
    ]


def _cp_cases():
    def _cp(cid, name, kept, expected):
        return _case(cid, "cp_cat", name,
                     f"CP chi giu {kept}/{CP_LEN} mau [Giả định CP_LEN]",
                     {"cp_kept": kept, "n_symbols_present": N_SYM_STD},
                     {"cp_len": CP_LEN, "cp_kept": kept, "n_symbols_std": N_SYM_STD},
                     expected)

    return [
        _cp("CP-01", "CP cat mot nua", CP_LEN // 2,
            "Lech ISI tang; ghi nhan suy giam, khong dung ket qua im lang."),
        _cp("CP-02", "CP cat mat het", 0,
            "Khong con bao ve ISI; ky vong suy giam ro, co bao cao."),
        _cp("CP-03", "CP cat thieu 1 mau", CP_LEN - 1,
            "Lech nho; kiem tra nguong nhay cua bo dong bo."),
    ]


def _ris_cases():
    def _ris(cid, name, t, expected):
        return _case(cid, "cap_nhat_ris", name,
                     f"Cap nhat cau hinh RIS tai mau {t} trong khung (T6.13)",
                     {"t_update_sample": t},
                     {"sym_len": SYM_LEN, "cp_len": CP_LEN, "t_update_sample": t},
                     expected)

    return [
        _ris("RIS-01", "cap nhat trong khoang CP", 0,
             "Cap nhat nam trong khoang bao ve, khong lam hong ky hieu."),
        _ris("RIS-02", "cap nhat giua ky hieu", SYM_LEN // 2,
             "Khong duoc cap nhat giua ky hieu; phai bi tu choi hoac phat hien."),
        # t = SYM_LEN - 1: mau cuoi cua ky hieu, sat ranh gioi ky hieu ke tiep (hop le: 0 <= t < SYM_LEN).
        # Y nghia ca giu nguyen: kiem tra cap nhat o ranh gioi ky hieu (t = SYM_LEN se la mau 0 cua ky hieu sau, trung RIS-01).
        _ris("RIS-03", "cap nhat sat ranh gioi ky hieu", SYM_LEN - 1,
             "Mau cuoi ky hieu, sat ranh gioi: nam ngoai khoang bao ve CP nen ky vong bi tu choi/phat hien (T6.13)."),
        _ris("RIS-04", "cap nhat cuoi CP", CP_LEN,
             "Ranh gioi CP-dau du lieu: ky vong xu ly dung hoac bao loi."),
    ]


def build_cases():
    """Tra ve danh sach ca bien (list dict). Khong goi RTL."""
    cases = (_sat_cases() + _ovf_cases() + _zero_cases()
             + _frame_cases() + _cp_cases() + _ris_cases())
    for c in cases:
        c["assumed"] = True  # moi ca phu thuoc hang [Giả định] (xem assumed_params)
        c["assumed_params"] = list(ASSUMED_BY_TYPE[c["type"]])
        if c["id"] == "LOS-02":
            c["assumed_params"].append("dropped_symbols")
    return cases


def materialize_zero(case):
    """Sinh mang mau phuc cho ca zero (dung de kiem tra 'toan 0')."""
    inp = case["input"]
    return np.zeros(inp["n_samples"], dtype=complex)


def out_of_range(value, bits):
    lo = -(2 ** (bits - 1))
    hi = 2 ** (bits - 1) - 1
    return value < lo or value > hi
