# Toolchain — kiểm tra ngày 2026-12-24

Tài liệu ghi lại các công cụ đã kiểm tra thực tế trên máy làm việc, phục vụ T1.2 / T1.3 và các giới hạn phần cứng của mức A.

## Python (T1.2)

- Python hệ thống: **3.12.3** (`/usr/bin/python3`), venv tại `.venv/`.
- Cài đặt: `.venv/bin/pip install -r requirements.txt` (nếu cache pip gây lỗi hash, dùng thêm `--no-cache-dir`).
- Gói đã cài và pin trong `requirements.txt` (đối chiếu `importlib.metadata` và `pip check`: khớp, không lỗi phụ thuộc):

| Gói | Phiên bản |
| --- | --- |
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| matplotlib | 3.11.2 |
| cvxpy | 1.10.0 |
| pytest | 9.2.0 |
| cocotb | 2.1.0 |
| fxpmath | 0.4.10 |
| pandas | 3.1.2 |
| h5py | 3.16.0 |

- `torch` không cài vì mức A không dùng học máy (`PLAN.md` T1.2 ghi "pytorch (nếu dùng học máy)"). Nếu sau này thêm học máy, bổ sung và pin phiên bản vào `requirements.txt`.
- Kiểm chứng:
  - `.venv/bin/pytest --junitxml=reports/junit.xml -q`: **14 passed** (`tests/test_T1_1_structure.py` 4 test + `tests/test_T1_2_environment.py` 10 test).
  - `.venv/bin/python sim/demo.py`: in phiên bản các gói, `demo OK` (nhân phức, FFT, Fxp).
  - Không ghi `.venv/`, `reports/`, `.pytest_cache/`, `__pycache__/`, `.Xil/` vào git (`.gitignore`).

## Mô phỏng RTL (D3, T1.3)

- **Trình mô phỏng chính thức: Icarus Verilog 12.0 (stable)** — chốt D3 tại `docs/adr/ADR-001-d3-rtl-simulator.md` (2026-12-24).
- cocotb 2.1.0 (dùng `cocotb_tools.runner`), Python 3.12.3.
- Máy còn có Verilator 5.020 (tùy chọn lint/tăng tốc) và GTKWave 3.3.116 (xem dạng sóng); không dùng làm runner chính thức.
- Kiểm chứng:
  - `.venv/bin/python scripts/run_t1_3_cocotb.py` (seed `20261224`)
  - RTL: `rtl/cmul_smoke.v` (nhân phức dummy 8-bit có dấu → 18-bit, **không phải** khối `T6.4` thật).
  - Test: `tb/cocotb_t1_3_cmul.py::test_cmul_T1_3` — **1 test PASS, 32 vector** (7 cố định + 25 ngẫu nhiên seed `20261224`) so với Python int.
  - Kết quả JUnit: `reports/junit_t1_3.xml` (thư mục `reports/` bị gitignore); script kiểm tra thêm XML và trả mã khác 0 nếu có failure/error/skip.

## Vivado (T1.3 / xác nhận hỗ trợ XC7A100T)

- Phiên bản: **Vivado v2023.1 (64-bit)**, SW Build 3865809, ngày build 2023-05-07, tại `/home/cuongtaigioi/Vivado/2023.1/bin/vivado`.
- Kiểm chứng tái lập được: `vivado -mode batch -nojournal -nolog -source hw/tcl/check_xc7a100t.tcl` (chạy từ thư mục gốc repo).
  - Part: `xc7a100tcsg324-1` (khớp D1: Arty A7-100).
  - Log `reports/vivado_t1_3.log` xác nhận `Got license for feature 'Synthesis' and/or device 'xc7a100t'` và `Got license for feature 'Implementation' and/or device 'xc7a100t'`.
  - `synth_design`, `opt_design`, `place_design`, `route_design` hoàn tất; script in `VIVADO_T1_3_CHECK_OK`, exit code 0.
  - Báo cáo: `reports/vivado_t1_3/utilization.rpt`, `reports/vivado_t1_3/timing.rpt` (bị gitignore). Thiết kế dummy `cmul_smoke` dùng 295 LUT, 0 FF, 0 DSP, 0 BRAM; timing `NA` vì là mạch tổ hợp không có ràng buộc clock (chỉ để kiểm tra luồng công cụ, không phải số liệu thiết kế cuối).
  - **Chưa tạo bitstream** vì chưa có XDC/thiết kế đầy đủ; bước này thuộc giai đoạn 6.
- **Vitis:** thư mục `/home/cuongtaigioi/Vitis/2023.1` có `vitis`/`v++` nhưng không thấy `vitis_hls`; PLAN chỉ dùng Vitis HLS "nếu dùng HLS", mức A hiện ưu tiên Verilog/SystemVerilog + IP Xilinx nên không cài thêm.

## Công cụ khác

- Build: gcc/g++, make, cmake, git; sudo khả dụng.
- LaTeX: `pdflatex`, `lualatex`, `latexmk`, `biber`, `bibtex`; TikZ, pgfplots, booktabs có. **Thiếu `IEEEtran.cls`** (cần cho T10.7; có thể cài bổ sung sau).
- Không cài openEMS/Sionna/QuaDRiGa: PLAN cho phép dùng giả định/mô hình tự viết cho T4.21/T4.22 nếu không có công cụ.

## Phần cứng đã kiểm tra (2026-12-24)

- **Đã nhận board Arty A7-100 qua JTAG**:
  - `lsusb`: `0403:6010 Future Technology Devices International, Ltd FT2232C/D/H Dual UART/FIFO IC`; khi chưa có tiến trình JTAG giữ interface thì có `/dev/ttyUSB0`, `/dev/ttyUSB1`.
  - `vivado -mode batch -nojournal -nolog -source hw/tcl/probe_jtag.tcl`: target `localhost:3121/xilinx_tcf/Digilent/210319AE1BC4A`, device `xc7a100t_0`, `PART=xc7a100t`, `IDCODE=00010011011000110001000010010011` (`0x13631093`), kết thúc `JTAG_PROBE_DONE` (log `reports/jtag_probe.log`, bị gitignore).
  - Đây là kiểm tra chỉ đọc (không nạp bitstream).
- **UART thô chưa dùng được bằng tài khoản hiện tại:** user không thuộc nhóm `dialout`; mở `/dev/ttyUSB1` bị `Permission denied`. Cần thêm user vào `dialout` (hoặc udev rule) trước T9.1 nếu dùng UART; chưa thay đổi cấu hình hệ thống.
- **Không phát hiện logic analyzer** trong `lsusb` tại thời điểm kiểm tra; các task cần logic analyzer (T9.11–T9.12) chưa thể làm.
- **`chapters/`** (báo cáo LaTeX lý thuyết chương 1–8 mà `PLAN.md` nhắc trong dòng trạng thái) không có trong repo làm việc; cần người dùng cung cấp bản gốc hoặc xác nhận vị trí trước các task cần nguồn lý thuyết (T3/T4).
