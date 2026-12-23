# Nhật ký thí nghiệm (T1.4)

Mỗi thí nghiệm ghi tối thiểu: **ID**, **ngày**, **cấu hình**, **commit**, **kết quả**, **bằng chứng/tái lập**. Thư mục `reports/` bị gitignore; các log dẫn chiếu có thể sinh lại bằng lệnh ghi kèm.

## Quy ước định dạng

- Bảng tổng hợp nằm ngay sau tiêu đề `## Bảng tổng hợp`; mỗi dòng là một thí nghiệm.
- Cột bắt buộc: `ID` (dạng `EXP-<task>-<số>`), `Ngày` (`YYYY-MM-DD`), `Cấu hình`, `Commit` (bắt đầu bằng hash hex 7–40 ký tự), `Kết quả`, `Bằng chứng / tái lập`.
- ID không được trùng; ghi rõ phiên bản công cụ, seed và lệnh/script tái lập.
- Kiểm tra tự động: `.venv/bin/python scripts/validate_experiment_log.py docs/EXPERIMENT_LOG.md` (pytest: `tests/test_T1_4_experiment_log.py`).

## Bảng tổng hợp

| ID | Ngày | Task | Cấu hình | Commit | Kết quả | Bằng chứng / tái lập |
| --- | --- | --- | --- | --- | --- | --- |
| EXP-T1.1-01 | 2026-12-24 | T1.1 | Python 3.12.3; pytest 9.2.0; repo local `main` | `142c923` | PASS 4/4 test cấu trúc; clone sạch (sau pull) pytest 14/14 PASS | `.venv/bin/pytest tests/test_T1_1_structure.py -q`; log tại `docs/EXPERIMENT_LOG.md` |
| EXP-T1.2-01 | 2026-12-24 | T1.2 | Python 3.12.3; `.venv`; 9 gói pin trong `requirements.txt` | `cbda200` (kiểm tra lại ở `142c923`) | `pip check`: no broken requirements; pytest 14/14 PASS; `sim/demo.py` exit 0; cài từ requirements trong clone sạch thành công | `.venv/bin/pytest --junitxml=reports/junit.xml -q`; `.venv/bin/python sim/demo.py`; `reports/junit.xml` |
| EXP-T1.3-01 | 2026-12-24 | T1.3 | Icarus Verilog 12.0 (stable); cocotb 2.1.0; Python 3.12.3; seed `20261224` | `d9ab839` | PASS 1/1 test, 32/32 vector; 0 failure/skip | `.venv/bin/python scripts/run_t1_3_cocotb.py`; `reports/junit_t1_3.xml` |
| EXP-T1.3-02 | 2026-12-24 | T1.3 | Vivado 2023.1 (64-bit), part `xc7a100tcsg324-1`; RTL `rtl/cmul_smoke.v` | `d9ab839` | PASS tổng hợp/opt/place/route; exit 0; `VIVADO_T1_3_CHECK_OK`; 295 LUT, 0 FF, 0 DSP, 0 BRAM (dummy); timing NA do không có ràng buộc clock | `vivado -mode batch -nojournal -nolog -source hw/tcl/check_xc7a100t.tcl`; `reports/vivado_t1_3.log`, `reports/vivado_t1_3/{utilization,timing}.rpt` |
| EXP-T1.3-03 | 2026-12-24 | T1.3 | Vivado `hw_server`; board USB FT2232H (Digilent); thao tác chỉ đọc | `d9ab839` | PASS nhận target `localhost:3121/xilinx_tcf/Digilent/210319AE1BC4A`; device `xc7a100t_0`; `PART=xc7a100t`; `IDCODE=0x13631093`; `JTAG_PROBE_DONE` | `vivado -mode batch -nojournal -nolog -source hw/tcl/probe_jtag.tcl`; `reports/jtag_probe.log` |

## Chi tiết

### EXP-T1.1-01 — Cấu trúc repo và clone sạch

- **Ngày:** 2026-12-24.
- **Cấu hình:** Python 3.12.3, pytest 9.2.0, git nhánh `main`.
- **Commit kiểm tra:** `142c923` (`fix(T1.1): giữ thư mục rỗng constraints và python_dt bằng .gitkeep`), sau `64b63a1`.
- **Kết quả:**
  - `tests/test_T1_1_structure.py`: 4 passed.
  - Clone từ repo local sang `/tmp/ris-isac-clone-CGETDm`, tạo venv mới và cài `requirements.txt`: cài thành công ở lần thử lại (lần đầu pip gặp lỗi tạm thời `JSONDecodeError` từ index); sau đó `pytest` 14 passed, `sim/demo.py` exit 0, `run_t1_3_cocotb.py` 1 test / 32 vector PASS.
- **Giới hạn:** chưa cấu hình remote GitHub/GitLab; clone sạch được kiểm tra từ repo local.

### EXP-T1.2-01 — Môi trường Python cố định phiên bản

- **Ngày:** 2026-12-24.
- **Cấu hình:** CPython 3.12.3; các gói: numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, cvxpy 1.10.0, pytest 9.2.0, cocotb 2.1.0, fxpmath 0.4.10, pandas 3.1.2, h5py 3.16.0. Không cài `torch` (mức A không dùng học máy).
- **Commit:** `cbda200` (`feat(T1.2): pin môi trường Python 3.12 và smoke test pytest`).
- **Kết quả:** `pip check` → `No broken requirements found.`; `pytest` 14 passed (10 test môi trường T1.2 + 4 test cấu trúc T1.1); `sim/demo.py` in phiên bản và `demo OK`.
- **Bằng chứng:** `requirements.txt`, `pytest.ini`, `tests/test_T1_2_environment.py`, `sim/demo.py`; `reports/junit.xml` (sinh lại bằng lệnh pytest).

### EXP-T1.3-01 — cocotb `test_cmul` với dữ liệu giả

- **Ngày:** 2026-12-24.
- **Cấu hình:** Icarus Verilog 12.0 (stable), cocotb 2.1.0, Python 3.12.3, seed `20261224`, RTL `rtl/cmul_smoke.v` (dummy 8-bit signed → 18-bit signed, không phải khối T6.4).
- **Commit:** `d9ab839`.
- **Kết quả:** `cocotb_t1_3_cmul.test_cmul_T1_3` PASS; 32 vector (7 cố định + 25 ngẫu nhiên) khớp Python int; JUnit ghi 0 failure/error/skip; script kiểm tra XML trả exit 0.
- **Bằng chứng:** `tb/cocotb_t1_3_cmul.py`, `scripts/run_t1_3_cocotb.py`, `reports/junit_t1_3.xml`.

### EXP-T1.3-02 — Vivado hỗ trợ XC7A100T

- **Ngày:** 2026-12-24.
- **Cấu hình:** Vivado v2023.1 (64-bit), SW Build 3865809; part `xc7a100tcsg324-1`; top `cmul_smoke`.
- **Commit:** `d9ab839`.
- **Kết quả:** `synth_design`, `opt_design`, `place_design`, `route_design` thành công; log có license `Synthesis` và `Implementation` cho `xc7a100t`; script in `VIVADO_T1_3_CHECK_OK`; exit code 0. Báo cáo dummy: 295 LUT, 0 FF, 0 DSP, 0 BRAM; timing `NA` vì không có clock constraint. Chưa tạo bitstream (chưa có XDC đầy đủ).
- **Bằng chứng:** `hw/tcl/check_xc7a100t.tcl`; `reports/vivado_t1_3.log`, `reports/vivado_t1_3/utilization.rpt`, `reports/vivado_t1_3/timing.rpt`.

### EXP-T1.3-03 — Nhận board qua JTAG (chỉ đọc)

- **Ngày:** 2026-12-24.
- **Cấu hình:** Vivado 2023.1 `hw_server`, USB FT2232H (Digilent), target `localhost:3121/xilinx_tcf/Digilent/210319AE1BC4A`; không nạp bitstream.
- **Commit:** `d9ab839`.
- **Kết quả:** mở target thành công, thấy device `xc7a100t_0`, `PART=xc7a100t`, `IDCODE=00010011011000110001000010010011` (`0x13631093`), `JTAG_PROBE_DONE`, exit 0.
- **Ghi chú:** UART thô `/dev/ttyUSB1` chưa mở được bằng user hiện tại (`Permission denied`, user chưa thuộc nhóm `dialout`); chưa thấy logic analyzer trong `lsusb`.
- **Bằng chứng:** `hw/tcl/probe_jtag.tcl`; `reports/jtag_probe.log`.
