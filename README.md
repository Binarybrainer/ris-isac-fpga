# RIS-OFDM-ISAC on FPGA (Arty A7-100, mức A)

Khung làm việc cho đề tài **RIS-assisted OFDM ISAC on FPGA** trên **Digilent Arty A7-100 (`xc7a100tcsg324-1`)**, phạm vi **mức A** (mô phỏng Python, fixed-point, RTL, đo trên board; không có RF thực, RIS vật lý là tùy chọn giai đoạn 8).

- Yêu cầu gốc: [`PLAN.md`](PLAN.md)
- Hiến chương vận hành & DoD: [`AGENTS.md`](AGENTS.md)
- Bảng tiến độ: [`docs/BOARD.md`](docs/BOARD.md)
- Quyết định kiến trúc: [`docs/adr/`](docs/adr/), rủi ro: [`docs/RISK_MAP.md`](docs/RISK_MAP.md)

## Cấu trúc thư mục

| Thư mục | Nội dung |
| --- | --- |
| `sim/` | Mô phỏng Python (kênh, waveform, thuật toán, metric) |
| `fixedpoint/` | Mô hình fixed-point và so sánh |
| `rtl/` | Mã Verilog/SystemVerilog |
| `tb/` | Testbench cocotb và vector kiểm thử |
| `fw/` | Phần mềm điều khiển PC / firmware |
| `hw/` | Tcl Vivado, ràng buộc XDC |
| `data/` | Dữ liệu mô phỏng và đo (kèm metadata) |
| `paper/` | LaTeX và hình cho bài báo |
| `figures/` | Hình sinh tự động bởi script |
| `docs/` | Nhật ký thí nghiệm, handoff, ADR, bảng tiến độ |
| `tests/` | Test pytest cho môi trường và mô hình Python |

## Cài đặt nhanh (máy mới)

Yêu cầu: Python 3.12, Icarus Verilog 12.0, Vivado 2023.1 (cho `xc7a100t`), GTKWave (tùy chọn).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt   # nếu cache pip lỗi, thêm --no-cache-dir
mkdir -p reports
.venv/bin/pytest
.venv/bin/python sim/demo.py
.venv/bin/python scripts/run_t1_3_cocotb.py
```

- `pytest` chạy smoke test môi trường (G1); kiểm tra định dạng nhật ký T1.4 bằng `.venv/bin/python scripts/validate_experiment_log.py docs/EXPERIMENT_LOG.md` (cũng nằm trong pytest).
- `sim/demo.py` chạy demo kiểm tra import và vài phép tính số học mẫu.
- `scripts/run_t1_3_cocotb.py` chạy `test_cmul_T1_3` với Icarus Verilog 12.0 và ghi `reports/junit_t1_3.xml`.

## Quy ước hình & seed (T1.5)

Xem [`docs/CONVENTIONS.md`](docs/CONVENTIONS.md): seed gốc `MASTER_SEED = 20261224`, `sim/repro.py` sinh seed con theo nhãn, `sim/plotting.py` lưu PDF/PNG + metadata cố định byte vào `figures/`; mọi thí nghiệm ghi log T1.4 trong `docs/EXPERIMENT_LOG.md`.

## Trạng thái môi trường đã kiểm tra (2026-12-24)

Xem [`docs/TOOLCHAIN.md`](docs/TOOLCHAIN.md). Tóm tắt (kiểm tra 2026-12-24): Vivado 2023.1 tổng hợp/place/route được cho `xc7a100tcsg324-1`; Icarus Verilog 12.0, Verilator 5.020, cocotb 2.1.0, pytest 9.2.0 hoạt động; **board đã nhận qua JTAG** (`xc7a100t_0`, `PART=xc7a100t`, IDCODE `0x13631093`, chỉ đọc, chưa nạp bitstream). Chưa có logic analyzer; UART thô cần quyền `dialout`; chưa thấy `chapters/` trong repo làm việc.
