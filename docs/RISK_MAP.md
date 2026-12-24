# Risk Map — RIS-OFDM-ISAC (Level A)

> Cập nhật bởi `cto-architect` sau mỗi quyết định kiến trúc hoặc khi có rủi ro mới.

| ID | Rủi ro | Xác suất | Tác động | Giảm thiểu | Owner | Trạng thái |
| --- | --- | --- | --- | --- | --- | --- |
| R-001 | `PLAN.md` chưa được điền đầy đủ (từng trống) | Cao | Cao | **Đóng (2026-12-24):** `PLAN.md` đã có 120 việc mức A + tùy chọn; đã sắp xếp lại thứ tự và khôi phục Phụ lục D (commit `62de3c5`, `1f39e11`); `docs/BOARD.md` đã điền 120 việc (commit `8052a8d`) | cto-architect | Đóng |
| R-002 | Chưa chốt simulator (Icarus vs Verilator) cho D3 | Cao | Trung bình | **Đóng (2026-12-24):** chốt Icarus Verilog 12.0 (`docs/adr/ADR-001`); `test_cmul_T1_3` 32 vector PASS; Verilator 5.020 chỉ tùy chọn | cto-architect | Đóng |
| R-003 | Thiếu logic analyzer; UART thô chưa mở được do user chưa thuộc nhóm `dialout` (board Arty A7-100 đã nhận qua JTAG) | Trung bình | Cao | Board đã kiểm tra qua JTAG (`xc7a100t_0`, `PART=xc7a100t`, IDCODE `0x13631093`, log `reports/jtag_probe.log`); với UART cần thêm user vào `dialout`/udev trước T9.1; mượn/mua logic analyzer cho T9.11–T9.12 (đã đưa vào `docs/BUDGET.md` với giá `[Cần khảo giá]`); vẫn làm các task G1–G6 trước | pm-scrum | Mở |
| R-004 | Thiếu `chapters/` (báo cáo LaTeX lý thuyết chương 1–8) dù `PLAN.md` nhắc tới | Trung bình | Trung bình | Yêu cầu người dùng cung cấp bản gốc; nếu không có, tái dựng mô hình lý thuyết từ T3.7 có đối chiếu nguồn, không tự bịa | paper-editor | Mở |
| R-005 | Chưa có remote GitHub/GitLab nên T1.1 mới QA `CONDITIONAL` | Cao | Trung bình | Người dùng cung cấp URL/tài khoản để thêm remote và push `main`, hoặc chốt waiver local-only bằng văn bản (BOARD/ADR); QA kiểm lại để PASS | cto-architect | Mở |
| R-006 | Khảo sát T2.3 mới đọc metadata + abstract của 50 bài, chưa đọc toàn văn 30–40 bài; chưa có người duyệt positioning (G2). QA vòng 1: T2.3 `BLOCK`, T2.5 `CONDITIONAL`; T2.1/T2.2/T2.4 `CONDITIONAL` đã sửa ở `4cfea0d`, chờ QA vòng 2 | Cao | Trung bình | Ghi rõ mức bằng chứng trong mọi tài liệu T2; không chép công thức ngoài abstract; xin quyền truy cập toàn văn và cập nhật `reading_notes.md` trước T10; nhờ thầy/đồng nghiệp xem `positioning.md` và lưu xác nhận trước khi đóng G2 | paper-editor | Mở |

## Hướng dẫn

- Thêm rủi ro mới theo ID tuần tự (`R-003`, ...).
- Nêu rõ bằng chứng/điều kiện đóng rủi ro; không đánh dấu `Đóng` nếu chưa có kiểm chứng.
