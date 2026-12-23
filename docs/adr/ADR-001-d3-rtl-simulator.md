# ADR-001 — Chọn Icarus Verilog 12.0 làm trình mô phỏng RTL chính thức (D3)

- **Ngày:** 2026-12-24
- **Người đề xuất:** `cto-architect`
- **Trạng thái:** Đã chốt

## Bối cảnh

- `PLAN.md` để D3 (chọn trình mô phỏng RTL cho cocotb) còn mở, hạn tuần 2; Phụ lục A.2 tạm giả định Icarus Verilog.
- Máy hiện có cả **Icarus Verilog 12.0** và **Verilator 5.020**; cocotb 2.1.0 đã cài trong `.venv`.
- Phạm vi mức A cần cocotb chạy bit-exact các khối RTL (`T6.4`–`T6.14`), mô phỏng 1000 kịch bản (`T7.3`), và một runner chính thức duy nhất trong CI (Phụ lục A.3).
- Trước khi kiểm tra JTAG chưa xác nhận board trong phiên làm việc; D3 được chốt dựa trên mô phỏng + tổng hợp. Sau đó `hw/tcl/probe_jtag.tcl` đã nhận `xc7a100t_0` (`PART=xc7a100t`, IDCODE `0x13631093`) — xem `docs/TOOLCHAIN.md`; việc này không thay đổi quyết định D3.

## Quyết định

- Chọn **Icarus Verilog 12.0** làm trình mô phỏng RTL chính thức cho cocotb và CI (D3).
- Bằng chứng: `scripts/run_t1_3_cocotb.py` chạy `tb/cocotb_t1_3_cmul.py::test_cmul_T1_3` với `rtl/cmul_smoke.v` — **32/32 vector PASS** trên Icarus Verilog 12.0 + cocotb 2.1.0, kết quả ghi `reports/junit_t1_3.xml`.
- Ghi phiên bản theo T1.3: Icarus Verilog 12.0 (stable), cocotb 2.1.0, Python 3.12.3; xem `docs/TOOLCHAIN.md`.
- **Verilator 5.020** chỉ giữ làm công cụ tùy chọn (lint/tăng tốc nếu sau này cần); không phải runner chính thức trong CI.

## Phương án bị loại

- **Verilator 5.020 làm runner chính:** nhanh hơn cho mô phỏng lớn, nhưng tích hợp cocotb cần build C++/timing phức tạp hơn, hỗ trợ SystemVerilog không đầy đủ và chưa cần ở giai đoạn toolchain. Có thể dùng bổ trợ nếu T7.3 vượt thời gian.

## Đánh đổi & rủi ro

- **Được:** cấu hình đơn giản, đã kiểm chứng `test_cmul_T1_3`, đúng giả định A.2, ít lỗi tích hợp cocotb.
- **Mất:** tốc độ mô phỏng thấp hơn Verilator khi chạy 1000 kịch bản (T7.3).
- **Giảm thiểu:** giữ Verilator 5.020 để lint/tăng tốc cục bộ nếu cần; chỉ một runner chính thức trong CI.
- Rủi ro liên quan `R-002` trong `docs/RISK_MAP.md` được đóng sau khi test và QA xác nhận.

## Hệ quả & việc tiếp theo

- Cập nhật D3 và Phụ lục A.2 trong `PLAN.md` sang Icarus Verilog 12.0.
- T1.3 dùng `scripts/run_t1_3_cocotb.py`; T6.4 thay `cmul_smoke` bằng khối nhân phức thật và test bit-exact với golden vector.
- Không thêm trình mô phỏng thứ hai vào CI.
