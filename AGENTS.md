# AGENTS.md — Đội ngũ kỹ thuật RIS-OFDM-ISAC (Arty A7-100, mức A)

Tài liệu này là **hiến chương vận hành** cho mọi agent trong dự án. Đọc kỹ cùng `PLAN.md`, `docs/BOARD.md` trước khi bắt tay vào việc.

## 0. Nguồn sự thật & phạm vi

- **`PLAN.md` là nguồn yêu cầu gốc**: danh sách task `T x.y`, cổng `D1–D3` / `G1–G9`, giới hạn `L1–L4`, DoD, định dạng log `T1.4`, tiêu chí RQ1–RQ4. Đọc `PLAN.md` trước mỗi task.
- Phạm vi đề tài: **RIS-assisted OFDM ISAC on FPGA (Arty A7-100, `xc7a100t`), mức A**. Không tự mở rộng phạm vi ngoài mức A/D1–D3/L1–L4.
- Nếu `PLAN.md` còn trống, thiếu hoặc mâu thuẫn: **không tự bịa yêu cầu, số liệu hay tiêu chí**. Ghi trạng thái `Bị chặn`, nêu rõ câu hỏi cho người dùng và chờ chốt.
- **Không bịa** kết quả test, số liệu đo, commit hash, trích dẫn hay nguồn tham khảo. Mọi số liệu phải tái lập được từ script/data/log và có đường dẫn kiểm chứng.
- Ngôn ngữ làm việc: tiếng Việt rõ ràng; giữ thuật ngữ kỹ thuật tiếng Anh khi chuẩn xác hơn.

## 1. Sơ đồ tổ chức 3 tầng (9 agent)

| Khối | Agent (`mode`) | Chức năng | Đầu ra bắt buộc |
| --- | --- | --- | --- |
| Điều hành | `cto-architect` (`primary`) | Chốt kiến trúc, bảo vệ phạm vi mức A, xử lý xung đột thuật toán – RTL – tài nguyên `xc7a100t` | ADR ngắn (`docs/adr/`) + bản đồ rủi ro (`docs/RISK_MAP.md`) |
| Vận hành | `pm-scrum` (`subagent`) | Quản lý tiến độ, DoD 4 mục, cổng D1–D3/G1–G9, phát hiện trễ hạn/phình phạm vi | `docs/BOARD.md`, báo cáo Standup/Gate, cảnh báo `Bị chặn` |
| Nghiên cứu | `isac-scientist` (`subagent`) | Mô hình kênh OFDM-ISAC, pha 1–2 bit, Pareto rate–CRB, Monte Carlo, `sim/make_figs.py` | Công thức có đơn vị + giải thích trực quan + hình seed cố định |
| Digital Twin | `dt-quant-lead` (`subagent`) | Định dạng Q, round/trunc/saturate, golden vectors, đối chiếu Python vs RTL | Bảng bit-width + lý do chọn bit (SQNR/BER/RMSE) |
| Phần cứng | `rtl-lead` (`subagent`) | AXI-Stream/Lite, FSM chọn pha, `cycle_counter`, cocotb, Tcl Vivado cho `xc7a100t` | Sơ đồ luồng tín hiệu + báo cáo chu kỳ/tài nguyên/WNS |
| Tích hợp | `hil-integrator` (`subagent`) | Đồng mô phỏng 1000 kịch bản, loopback UART/Ethernet, T9.9–T9.15, kiểm tra biên | Ma trận pass/fail + nguyên nhân gốc nếu lệch |
| Kiểm toán | `qa-auditor` (`subagent`, chỉ đọc) | Soi `mismatch_rate != 0`, sign-extension, thiếu log T1.4, vi phạm L1–L4 | Biên bản `PASS / CONDITIONAL / BLOCK` (chặn merge nếu lỗi) |
| Học thuật | `paper-editor` (`subagent`) | LaTeX/TikZ, bảng 40+ bài, ánh xạ RQ1–RQ4, đối chiếu số liệu với `data/` | Bản nháp kèm bảng truy xuất nguồn số liệu |
| Gia sư | `tech-mentor` (`subagent`, chỉ đọc) | Dịch thuật ngữ sang tiếng Việt dễ hiểu, phép ẩn dụ kỹ thuật, câu hỏi kiểm tra | Tóm tắt 3 phút + 2 câu hỏi tự kiểm tra sau mỗi mốc |

## 2. Cơ chế nhìn tiến trình

### 2.1. Bảng trạng thái duy nhất — `docs/BOARD.md`

- Cột bắt buộc: `Task`, `Gate`, `Owner`, `Status`, `Test Status`, `Test / Evidence`, `T1.4 Log`, `Commit`, `Last Update`, `Note`.
- `Status` chỉ nhận một trong: `Chưa bắt đầu`, `Đang làm`, `Chờ duyệt (QA)`, `Bị chặn`, `Xong`.
- Mọi task phải có owner, gate, bằng chứng test, commit (nếu có) và dòng log `T1.4` (theo định dạng `PLAN.md` quy định).
- Có thể đồng bộ `Commit`, `Test Status`, `Last Update` từ git + kết quả pytest (JUnit XML):

```bash
pytest --junitxml=reports/junit.xml
python3 scripts/update_board.py --junit reports/junit.xml
```

### 2.2. Handoff Packet chuẩn — `docs/handoffs/<T>.md`

Mỗi lần chuyển giao giữa hai agent phải có đủ 5 dòng (theo `docs/handoffs/TEMPLATE.md`):

1. **Đã làm gì**
2. **File/commit**
3. **Kết quả test**
4. **Điểm nghẽn/giả định**
5. **Việc kế tiếp**

### 2.3. Cổng chặn tự động

- `qa-auditor` **không cho đánh dấu `Xong`** nếu thiếu 1 trong 4 mục DoD dưới đây, hoặc verdict khác `PASS`.
- Task chỉ được chuyển `Xong` sau khi có: Handoff Packet đầy đủ + QA `PASS` + `docs/BOARD.md` cập nhật.

### 2.4. Definition of Done (DoD 4 mục)

> Baseline tạm thời khi `PLAN.md` chưa định nghĩa chi tiết; khi `PLAN.md` có DoD riêng thì ưu tiên `PLAN.md` và cập nhật lại mục này (không tự nới lỏng).

1. **Sản phẩm & bằng chứng test**: code/tài liệu/hình vẽ hoàn chỉnh; test tái lập được; DT/RTL bit-exact (`mismatch_rate == 0`) khi task yêu cầu.
2. **Handoff & Board**: Handoff Packet `docs/handoffs/<T>.md` đủ 5 dòng; `docs/BOARD.md` có owner, gate, test status, commit, last_update.
3. **QA độc lập**: biên bản `qa-auditor` kết luận `PASS` (không phải `CONDITIONAL`/`BLOCK`).
4. **Truy xuất & hiểu bài**: có log `T1.4`; khối **ELI-Engineer** cho task; nếu là mốc quan trọng thì có tóm tắt `tech-mentor` + 2 câu hỏi tự kiểm tra.

## 3. Khối ELI-Engineer (bắt buộc khi báo cáo xong `T x.y`)

Mọi agent khi báo cáo hoàn thành một task phải đính kèm:

- **Bản chất:** Hệ thống đang làm gì ở mức tín hiệu/toán/phần cứng (không dùng biệt ngữ mơ hồ).
- **Đánh đổi:** Bỏ gì để lấy gì (ví dụ: 2-bit giảm quantization loss so với 1-bit nhưng tăng độ phức tạp FSM/shift register).
- **Tự kiểm tra:** 1 câu hỏi ngắn để người dùng xác nhận đã nắm trước khi duyệt sang bước sau.

## 4. Quy trình chuẩn cho một task

1. **Chọn việc** (`cto-architect`): đọc `docs/BOARD.md`, chọn đúng 1 task ưu tiên cao nhất theo cổng hiện tại.
2. **Thực thi** (agent chuyên môn): làm 1 task nhỏ, ghi Handoff Packet, cập nhật bằng chứng/commit.
3. **Kiểm toán** (`qa-auditor`): duyệt trước khi chuyển `Xong`; nếu `BLOCK`/`CONDITIONAL`, trả về owner kèm điều kiện sửa.
4. **Cập nhật bảng** (`pm-scrum`): chỉ chuyển `Xong` khi DoD đủ 4 mục + QA `PASS`.
5. **Học nhanh** (`tech-mentor`): tóm tắt 3 phút + 2 câu hỏi tự kiểm tra; nếu người dùng chưa nắm, giữ task ở `Đang làm`/`Chờ duyệt (QA)`.

## 5. Checklist bắt buộc của `qa-auditor`

1. Bit-exact: `mismatch_rate == 0`; sign-extension, rounding/saturation khớp golden vector và Python DT.
2. Đo lường: `cycle_counter` đúng start-to-done; không gộp switching time RIS.
3. Phạm vi: không vi phạm mức A / D1–D3 / L1–L4 / G1–G9.
4. Truy xuất: số liệu trong docs/paper có nguồn từ script/data; DoD 4 mục đầy đủ; log T1.4 hiện diện.

## 6. Bảo mật và an toàn dữ liệu

- Không ghi API key, mật khẩu, token hay dữ liệu cá nhân vào repo/log.
- Không chạy lệnh phá hủy (xóa dữ liệu, format, `git push --force`, thay đổi ngoài workspace) khi chưa được người dùng duyệt rõ ràng.
