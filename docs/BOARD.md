# Project Board — RIS-OFDM-ISAC (Level A)

> Nguồn yêu cầu: `PLAN.md`. Cập nhật bởi `pm-scrum`; đồng bộ `Commit` / `Test Status` / `Last Update` bằng `python3 scripts/update_board.py --junit reports/junit.xml`.
> Trạng thái hợp lệ: `Chưa bắt đầu`, `Đang làm`, `Chờ duyệt (QA)`, `Bị chặn`, `Xong`.
> Chỉ chuyển `Xong` khi DoD 4 mục trong `AGENTS.md` đủ và `qa-auditor` kết luận `PASS`.

| Task | Gate | Owner | Status | Test Status | Test / Evidence | T1.4 Log | Commit | Last Update | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D3 | G1 | - | Bị chặn | - | Chưa chốt Icarus vs Verilator | - | - | 2026-12-24 | Cần xác nhận |
| T1.2 | G1 | - | Chưa bắt đầu | - | pytest | - | - | 2026-12-24 | - |
| T4.15 | G4 | - | Chưa bắt đầu | - | sim/ | - | - | 2026-12-24 | Coordinate descent 1-2 bit |

## Handoff packets

- Mẫu: `docs/handoffs/TEMPLATE.md`
- Đặt tên: `docs/handoffs/<T>.md` (ví dụ `T1.2.md`, `T4.15.md`)

## Ghi chú cho `pm-scrum`

- Bảng trên chỉ là khởi tạo từ mô tả ban đầu; khi `PLAN.md` được điền đầy đủ, rà soát lại danh sách task, gate và owner.
- Mỗi lần cập nhật phải ghi `Last Update` (YYYY-MM-DD) và để lại bằng chứng trong `Test / Evidence`.
