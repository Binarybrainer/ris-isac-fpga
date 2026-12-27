# Project Board — RIS-OFDM-ISAC (Level A)

> Nguồn yêu cầu: `PLAN.md`. Cập nhật bởi `pm-scrum`; đồng bộ `Commit` / `Test Status` / `Last Update` bằng `python3 scripts/update_board.py --junit reports/junit.xml`.
> Phạm vi bảng: **120 việc mức A** (T1–T7, T9–T11, E1–E10), đúng thứ tự ưu tiên của `PLAN.md`. Không gồm T8.1–T8.7 (tùy chọn, D2 đã hoãn) và H1–H10 (chỉ sau G8 và qua G9).
> Trạng thái hợp lệ: `Chưa bắt đầu`, `Đang làm`, `Chờ duyệt (QA)`, `Bị chặn`, `Xong`.
> Chỉ chuyển `Xong` khi DoD 4 mục trong `AGENTS.md` đủ và `qa-auditor` kết luận `PASS`.

| Task | Gate | Owner | Status | Test Status | Test / Evidence | T1.4 Log | Commit | Last Update | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T1.1 | G1 | cto-architect | Xong | PASS 8/8 | Remote `main` khớp; 8 test + validator PASS; QA recheck PASS; `docs/handoffs/T1.1.md` | EXP-T1.1-03 | 5a85f36 | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: —; QA PASS 2026-12-24 (`docs/qa/2026-12-24-T1.1-T1.3.md`) |
| T1.2 | G1 | rtl-lead | Xong | PASS 10/10 | requirements.txt + venv; pytest smoke pass; `docs/handoffs/T1.2.md` | EXP-T1.2-01 | cbda200 | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T1.1; không cài torch (mức A không ML); QA PASS 2026-12-24 |
| T1.3 | G1 | rtl-lead | Xong | PASS 1/1 | test_cmul PASS; phiên bản Vivado/Icarus; `docs/handoffs/T1.3.md` | EXP-T1.3-01..03 | d9ab839 | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: D3; D3=Icarus 12.0; dummy chưa phải RTL sản xuất; QA PASS 2026-12-24 |
| T1.4 | G1 | pm-scrum | Xong | PASS 4/4 | `scripts/validate_experiment_log.py`; `tests/test_T1_4_experiment_log.py`; `docs/handoffs/T1.4.md`; `docs/qa/2026-12-24-T1.4-T1.6.md` | EXP-T1.4-01 | 136ba1a | 2026-12-24 | Ước lượng: 0,5 ngày; Phụ thuộc: T1.1; QA PASS 2026-12-24; G1 đã đủ điều kiện đóng sau T1.1 QA PASS |
| T1.5 | G1 | isac-scientist | Xong | PASS 6/6 | `sim/repro.py`; `sim/plotting.py`; `docs/CONVENTIONS.md`; `docs/handoffs/T1.5.md`; `docs/qa/2026-12-24-T1.4-T1.6.md` | EXP-T1.5-01 | c345d6a | 2026-12-24 | Ước lượng: 0,5 ngày; Phụ thuộc: T1.2; QA PASS 2026-12-24; G1 đủ điều kiện đóng sau T1.1 QA PASS |
| T1.6 | G1 | pm-scrum | Xong | PASS 3/3 | `docs/BUDGET.md`; `tests/test_T1_6_budget.py`; `docs/handoffs/T1.6.md`; `docs/qa/2026-12-24-T1.4-T1.6.md` | EXP-T1.6-01 | df57d59 | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: —; QA PASS 2026-12-24; nguồn [Cần xác nhận], logic analyzer chưa có, giá [Cần khảo giá] |
| T2.1 | G2 | paper-editor | Xong | PASS 3/3 | `paper/literature/matrix.csv` (50 dòng, 16 cột); `paper/literature/references_verified.json`; `docs/handoffs/T2.1.md`; QA recheck PASS | EXP-T2.1-01 | 4cfea0d | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T1.4; số pytest đúng theo commit; QA PASS 2026-12-24 |
| T2.2 | G2 | paper-editor | Xong | PASS 3/3 | `paper/literature/verified_titles.md`; 49 Crossref + 1 arXiv; `docs/handoffs/T2.2.md`; QA recheck PASS | EXP-T2.2-01 | 4cfea0d | 2026-12-24 | Ước lượng: 15 ngày; Phụ thuộc: T2.1; năm/venue được sửa và kiểm; QA PASS 2026-12-24 |
| T2.3 | G2 | paper-editor | Xong | PASS 7/7 (cấu trúc, PDF, số trang, nhãn) | `paper/literature/reading_notes.md`; `docs/handoffs/T2.3.md`; QA recheck BLOCK (2026-12-26); các vòng sau CONDITIONAL, biên bản chưa lưu | EXP-T2.3-01; EXP-T2.3-02; EXP-T2.3-03; EXP-T2.3-04 | d150b7a | 2026-12-27 | 50/50 bài có PDF trên máy lab; sửa trích dẫn 15 bài; P19 đọc toàn bộ text layer trừ tài liệu tham khảo; P42 đọc phần chính tr. 1–32 (người dùng chấp nhận); người dùng quyết định hoàn thành ngày 2026-12-27, chưa có biên bản QA PASS |
| T2.4 | G2 | paper-editor | Chờ duyệt (QA) | PASS 3/3 (cấu trúc, trích dẫn, bảng cuối) | `paper/literature/related_work_draft.md` (viết lại từ toàn văn T2.3); `docs/handoffs/T2.4.md`; `tests/test_T2_4_related_work.py`; QA trước CONDITIONAL (2026-12-24, do phụ thuộc abstract) | EXP-T2.4-01; EXP-T2.4-02 | c481630 | 2026-12-27 | Ước lượng: 5 ngày; Phụ thuộc: T2.3 (đã Xong); cần QA độc lập kiểm lại bản viết từ toàn văn |
| T2.5 | G2 | paper-editor | Bị chặn | PASS 2/2 | `paper/literature/positioning.md`; `docs/handoffs/T2.5.md`; QA recheck BLOCK | EXP-T2.5-01 | d7cc8f0 | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T2.3; chưa có bằng chứng thầy/đồng nghiệp đã duyệt positioning |
| T2.6 | G2 | cto-architect | Xong | PASS 2/2 | `docs/adr/ADR-002-rq-contributions.md`; `PLAN.md` mục 0.2–0.3; `docs/handoffs/T2.6.md`; `docs/qa/2026-12-24-T2.1-T2.6.md` | EXP-T2.6-01 | e17700e | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T2.5; QA PASS 2026-12-24; RQ/C đã chốt, G2 chưa đóng |
| T3.1 | G3 | isac-scientist | Chờ duyệt (QA) | PASS 8/8 (test_T3_model.py) | Mục hình học 3D + hệ tọa độ; `paper/model/system_model.md`; `docs/handoffs/T3.1.md` | EXP-T3.1-01 | e991865 | 2026-12-27 | Ước lượng: 1 ngày; Phụ thuộc: T2.6; Kiểm tra cấu trúc tài liệu (`test_T3_model.py`), chưa có kiểm số riêng cho hình học |
| T3.2 | G3 | isac-scientist | Chờ duyệt (QA) | PASS 8/8 (test_T3_model.py) | Công thức mô hình truyền thông; `paper/model/system_model.md`; `docs/handoffs/T3.2.md` | EXP-T3.2-01 | e991865 | 2026-12-27 | Ước lượng: 2 ngày; Phụ thuộc: T3.1; Kiểm băng thông; kênh chưa mô phỏng số |
| T3.3 | G3 | isac-scientist | Chờ duyệt (QA) | PASS 8/8 (test_T3_model.py) | Công thức mô hình cảm biến; `paper/model/system_model.md`; `docs/handoffs/T3.3.md` | EXP-T3.3-01 | e991865 | 2026-12-27 | Ước lượng: 2 ngày; Phụ thuộc: T3.2; Có kiểm số trễ/Doppler (hàm mơ hồ, sim/t3_checks.py); mô hình chưa mô phỏng |
| T3.4 | G3 | isac-scientist | Chờ duyệt (QA) | PASS 8/8 (test_T3_model.py) | Mô hình RIS tham số hóa; `paper/model/system_model.md`; `docs/handoffs/T3.4.md` | EXP-T3.4-01 | e991865 | 2026-12-27 | Ước lượng: 2 ngày; Phụ thuộc: T3.2; Tham số chưa nạp vào mã; chưa có file cấu hình |
| T3.5 | G3 | isac-scientist | Chờ duyệt (QA) | PASS 8/8 (test_T3_model.py) | Định nghĩa metric + đơn vị; `paper/model/system_model.md`; `docs/handoffs/T3.5.md` | EXP-T3.5-01 | e991865 | 2026-12-27 | Ước lượng: 1 ngày; Phụ thuộc: T3.2; Đơn vị và công thức đã ghi; chưa có hàm đo |
| T3.6 | G3 | isac-scientist | Chờ duyệt (QA) | PASS 8/8 (test_T3_model.py) | Phát biểu bài toán tối ưu; `paper/model/system_model.md`; `docs/handoffs/T3.6.md` | EXP-T3.6-01 | e991865 | 2026-12-27 | Ước lượng: 2 ngày; Phụ thuộc: T3.5; Chưa có thuật toán giải; có đếm cấu hình (2^(bN)) |
| T3.7 | G3 | isac-scientist | Chờ duyệt (QA) | PASS 8/8 (test_T3_model.py) | Tham chiếu lý thuyết (sinc², CRB...); `paper/model/system_model.md`; `docs/handoffs/T3.7.md` | EXP-T3.7-01 | e991865 | 2026-12-27 | Ước lượng: 2 ngày; Phụ thuộc: T3.6; PASS số tham chiếu; khớp mục 1.4 báo cáo ở ba mức bit |
| T3.8 | G3 | paper-editor | Chờ duyệt (QA) | PASS 8/8 (test_T3_model.py) | Hình TikZ hệ thống + thang thời gian; `paper/model/system_model.md`; `docs/handoffs/T3.8.md` | EXP-T3.8-01 | e991865 | 2026-12-27 | Ước lượng: 2 ngày; Phụ thuộc: T3.1; Đã biên dịch bằng pdflatex (fig_system.pdf, fig_timing.pdf); nhãn tiếng Anh do môi trường thiếu bộ mã T5; caption tiếng Việt chờ LaTeX template |
| T3.9 | G3 | paper-editor | Chờ duyệt (QA) | PASS 8/8 (test_T3_model.py) | Danh sách hình lý thuyết gán RQ; `paper/model/system_model.md`; `docs/handoffs/T3.9.md` | EXP-T3.9-01 | e991865 | 2026-12-27 | Ước lượng: 1 ngày; Phụ thuộc: T3.7; Danh sách hình F1–F7 và bảng gán RQ có; hình vẽ sau T4 |
| T4.1 | G4 | isac-scientist | Xong | 5 passed | sim/waveform.py, tests/test_T4_1_waveform.py; `docs/handoffs/T4.1.md` | EXP-T4.1-01 | 9f6d067 | 2026-12-27 | Ước lượng theo PLAN; QA lần 4 PASS, xem `docs/qa/2026-12-27-T4-r4.md`; QA độc lập; T4.7 hồi quy seed cố định. |
| T4.2 | G4 | isac-scientist | Xong | 9 passed | sim/channel.py, tests/test_T4_2_channel.py; `docs/handoffs/T4.2.md` | EXP-T4.2-01 | 9f6d067 | 2026-12-27 | Ước lượng theo PLAN; QA lần 4 PASS, xem `docs/qa/2026-12-27-T4-r4.md`; QA độc lập; T4.22 mô hình kênh chuẩn sau này. |
| T4.3 | G4 | isac-scientist | Xong | 10 passed | sim/ris.py, tests/test_T4_3_ris.py; `docs/handoffs/T4.3.md` | EXP-T4.3-01 | fb2632e | 2026-12-27 | Ước lượng theo PLAN; QA lần 4 PASS, xem `docs/qa/2026-12-27-T4-r4.md`; QA độc lập; T4.8 và T4.9 đã dùng module này. |
| T4.4 | G4 | isac-scientist | Xong | 9 passed | sim/radar.py, tests/test_T4_4_radar.py; `docs/handoffs/T4.4.md` | EXP-T4.4-02 | 0e1d03e | 2026-12-27 | Ước lượng theo PLAN; QA lần 4 PASS, xem `docs/qa/2026-12-27-T4-r4.md`; QA độc lập; T4.7 hồi quy. |
| T4.5 | G4 | isac-scientist | Chờ duyệt (QA) | 6 passed | sim/estimation.py, tests/test_T4_5_estimation.py; `docs/handoffs/T4.5.md` | EXP-T4.5-01 | d259196 | 2026-12-27 | Ước lượng theo PLAN; QA lần 4 CONDITIONAL (nhãn đã sửa ở 4ec1df1), xem `docs/qa/2026-12-27-T4-r4.md`; QA độc lập; T4.10 RMSE vs CRB. |
| T4.6 | G4 | isac-scientist | Chờ duyệt (QA) | 11 passed | sim/metrics.py, tests/test_T4_6_metrics.py; `docs/handoffs/T4.6.md` | EXP-T4.6-01 | fb2632e, 462279b | 2026-12-27 | Ước lượng theo PLAN; QA lần 4 CONDITIONAL (nhãn đã sửa ở 4ec1df1), xem `docs/qa/2026-12-27-T4-r4.md`; QA độc lập; T4.10 dùng CRB. |
| T4.7 | G4 | isac-scientist | Chờ duyệt (QA) | PASS 4/4 | pytest hồi quy seed cố định; `docs/handoffs/T4.7.md` | EXP-T4.7-01 | 66aa538 | 2026-12-27 | Ước lượng: 2 ngày; Phụ thuộc: T4.6; QA CONDITIONAL |
| T4.8 | G4 | isac-scientist | Xong | 8 passed; b=1..4 khớp −3,92; −0,91; −0,22; −0,056 dB | tests/test_T4_8_sinc2.py; `docs/handoffs/T4.8.md` | EXP-T4.8-01 | 41abe94 | 2026-12-27 | Ước lượng theo PLAN; QA lần 4 PASS, xem `docs/qa/2026-12-27-T4-r4.md`; QA độc lập. |
| T4.9 | G4 | isac-scientist | Xong | 2 passed; độ dốc log-log 2,0000 | tests/test_T4_9_gain.py; `docs/handoffs/T4.9.md` | EXP-T4.9-01 | 9f6d067 | 2026-12-27 | Ước lượng theo PLAN; QA lần 4 PASS, xem `docs/qa/2026-12-27-T4-r4.md`; QA độc lập. |
| T4.10 | G4 | isac-scientist | Chờ duyệt (QA) | PASS 3/3 | Test RMSE vs CRB; `docs/handoffs/T4.10.md` | EXP-T4.10-01 | 66aa538 | 2026-12-27 | Ước lượng: 2 ngày; Phụ thuộc: T4.5; QA CONDITIONAL |
| T4.11 | G4 | isac-scientist | Chưa bắt đầu | - | Validation notebook | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T4.8–T4.10 |
| T4.12 | G4 | isac-scientist | Chờ duyệt (QA) | PASS 3/3 | Baseline pha ngẫu nhiên; `docs/handoffs/T4.12.md` | EXP-T4.12-01 | 66aa538 | 2026-12-27 | Ước lượng: 0,5 ngày; Phụ thuộc: T4.3; QA CONDITIONAL |
| T4.13 | G4 | isac-scientist | Chờ duyệt (QA) | PASS 5/5 | Baseline căn pha + lượng tử hóa; `docs/handoffs/T4.13.md` | EXP-T4.13-01 | 66aa538 | 2026-12-27 | Ước lượng: 1 ngày; Phụ thuộc: T4.12; QA CONDITIONAL |
| T4.14 | G4 | isac-scientist | Chờ duyệt (QA) | 8 passed, 2 xfailed | sim/codebook.py, tests/test_T4_14_codebook.py; `docs/handoffs/T4.14.md` | EXP-T4.14-01 | - | 2026-12-27 | Ước lượng: 2 ngày; Phụ thuộc: T4.13; QA CONDITIONAL; chưa commit; kênh chính LoS chọn hậu nghiệm; ngưỡng [Giả định]; phát hiện random-phase vi phạm ở os=2,4 |
| T4.15 | G4 | isac-scientist | Chưa bắt đầu | - | sim/proposed.py coordinate descent + test | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: T4.14 |
| T4.16 | G4 | isac-scientist | Chưa bắt đầu | - | J(phi) + quét w → Pareto | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: T4.15 |
| T4.17 | G4 | isac-scientist | Chưa bắt đầu | - | AO/SDR (cvxpy) upper bound | - | - | 2026-12-24 | Ước lượng: 5 ngày; Phụ thuộc: T4.15 |
| T4.18 | G4 | isac-scientist | Chưa bắt đầu | - | Monte Carlo ≥500–1000 + CI | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: T4.16 |
| T4.19 | G4 | isac-scientist | Chưa bắt đầu | - | Bộ thí nghiệm chính cho bài báo | - | - | 2026-12-24 | Ước lượng: 5 ngày; Phụ thuộc: T4.18 |
| T4.20 | G4 | isac-scientist | Chờ duyệt (QA) | PASS 27/27 | sim/impairments.py RIS sai lệch; `docs/handoffs/T4.20.md` | EXP-T4.20-01 | chưa commit (code trong 088fd3f; delta/drift/sweep chưa commit) | 2026-12-27 | Ước lượng: 3 ngày; Phụ thuộc: T4.3; QA lại PASS; chờ PM chốt Xong sau commit |
| T4.21 | G4 | isac-scientist | Chờ duyệt (QA) | PASS 10/10 | Coupling + phụ thuộc góc tới; `docs/handoffs/T4.21.md` | EXP-T4.21-01 | chưa commit (code trong 088fd3f; sửa sau chưa commit) | 2026-12-27 | Ước lượng: 4 ngày; Phụ thuộc: T4.20; QA lại PASS; chờ PM chốt Xong sau commit |
| T4.22 | G4 | isac-scientist | Chưa bắt đầu | - | Kênh chuẩn 38.901/ray tracing + clutter | - | - | 2026-12-24 | Ước lượng: 4 ngày; Phụ thuộc: T4.2, T3.1 |
| T4.23 | G4 | isac-scientist | Chờ duyệt (QA) | PASS 75/75 | Mô hình lỗi BS/SDR (datasheet/giả định); `docs/handoffs/T4.23.md` | EXP-T4.23-01 | chưa commit (code trong 088fd3f; sửa sau chưa commit) | 2026-12-27 | Ước lượng: 4 ngày; Phụ thuộc: T4.1; QA lại PASS; chờ PM chốt Xong sau commit |
| T4.24 | G4 | isac-scientist | Chưa bắt đầu | - | Sai số điều khiển RIS (jitter/mất lệnh) | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T4.20, T4.15 |
| T4.25 | G4 | isac-scientist | Chờ duyệt (QA) | PASS 6/6 | Sai số ước lượng kênh từ pilot; `docs/handoffs/T4.25.md` | EXP-T4.25-01 | chưa commit (code trong 088fd3f; sửa sau chưa commit) | 2026-12-27 | Ước lượng: 2 ngày; Phụ thuộc: T4.5; QA lại PASS; chờ PM chốt Xong sau commit |
| T4.26 | G4 | isac-scientist | Chưa bắt đầu | - | Báo cáo phân vị p10/mean | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T4.18 |
| T4.27 | G4 | isac-scientist | Chưa bắt đầu | - | Bảng ngân sách sai lệch dB | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T4.20–T4.26 |
| T4.28 | G4 | isac-scientist | Chưa bắt đầu | - | Test twin sai, p10 ≥80% | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T4.26 |
| T4.29 | G4 | isac-scientist | Chưa bắt đầu | - | sim/make_figs.py → figures/*.pdf | - | - | 2026-12-24 | Ước lượng: 4 ngày; Phụ thuộc: T4.27, T4.19 |
| T4.30 | G4 | isac-scientist | Chưa bắt đầu | - | Hình bổ sung (a)–(h) từ script | - | - | 2026-12-24 | Ước lượng: 4 ngày; Phụ thuộc: T4.21, T4.22, T4.15 |
| T5.1 | G5 | cto-architect | Chưa bắt đầu | - | Sơ đồ khối 8 khối (hình) | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T4.19 |
| T5.2 | G5 | cto-architect | Chưa bắt đầu | - | Phân chia FPGA/PC + ADR | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T5.1 |
| T5.3 | G5 | dt-quant-lead | Chờ duyệt (QA) | PASS 2060/2060; pytest 6/6 | fixedpoint/ mô hình fixed-point | - | - | 2026-12-26 | Handoff docs/handoffs/T5.3.md; bằng chứng ở ~/isac-ris-fpga; Ước lượng: 3 ngày; Phụ thuộc: T5.2; Quyết định ADR-003: FFT trong phạm vi |
| T5.4 | G5 | dt-quant-lead | Đang làm | — | Quét bit-width + SQNR/BER/RMSE | - | - | 2026-12-26 | Phân tích giải tích 9/11 bit; chưa quét SQNR/BER; handoff docs/handoffs/T5.4.md; Ước lượng: 4 ngày; Phụ thuộc: T5.3; RQ2: AND (ADR-003) |
| T5.5 | G5 | dt-quant-lead | Chưa bắt đầu | - | Bảng bit-width chốt | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T5.4 |
| T5.6 | G5 | dt-quant-lead | Chưa bắt đầu | - | Thay chia/căn bằng LUT/CORDIC | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T5.5 |
| T5.7 | G5 | dt-quant-lead | Chờ duyệt (QA) | PASS 2060/2060; mutation FAIL | tb/vectors golden .npy/.hex + test | - | - | 2026-12-26 | Handoff docs/handoffs/T5.7.md; vector .hex (PLAN ghi .npy); Ước lượng: 2 ngày; Phụ thuộc: T5.5 |
| T5.8 | G5 | dt-quant-lead | Chưa bắt đầu | - | Ước lượng DSP/BRAM so XC7A100T | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T5.5 |
| T6.1 | G6 | cto-architect | Chưa bắt đầu | - | Đối chiếu tài nguyên XC7A100T (D1 đã chốt) | - | - | 2026-12-24 | Ước lượng: 0 (đã xong) ngày; Phụ thuộc: T5.8 |
| T6.2 | G6 | rtl-lead | Chưa bắt đầu | - | Script Tcl dựng dự án + IP | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T6.1 |
| T6.3 | G6 | rtl-lead | Chưa bắt đầu | - | Quy ước AXI-Stream/AXI-Lite | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T6.2 |
| T6.4 | G6 | rtl-lead | Chờ duyệt (QA) | PASS tb_cmul + cocotb 2625; DSP 2 (ngoại lệ PM) | rtl/cmul + cocotb test_cmul PASS | - | - | 2026-12-26 | Ngoại lệ PM: chấp nhận 2 DSP thay cho 3–4 (không phải đạt DoD); handoff docs/handoffs/T6.4.md; commit 3ef7522 |
| T6.5 | G6 | rtl-lead | Chưa bắt đầu | - | rtl/fft + test SQNR | - | - | 2026-12-24 | Ước lượng: 5 ngày; Phụ thuộc: T6.4 |
| T6.6 | G6 | rtl-lead | Chưa bắt đầu | - | rtl/ofdm + test vector Python | - | - | 2026-12-24 | Ước lượng: 5 ngày; Phụ thuộc: T6.5 |
| T6.7 | G6 | rtl-lead | Chưa bắt đầu | - | rtl/range_doppler + test RD map | - | - | 2026-12-24 | Ước lượng: 6 ngày; Phụ thuộc: T6.6 |
| T6.8 | G6 | rtl-lead | Chưa bắt đầu | - | rtl/cfar + test đỉnh | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T6.7 |
| T6.9 | G6 | rtl-lead | Chưa bắt đầu | - | rtl/quality + test công suất | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T6.6 |
| T6.10 | G6 | rtl-lead | Chưa bắt đầu | - | rtl/phase_fsm + test cấu hình | - | - | 2026-12-24 | Ước lượng: 4 ngày; Phụ thuộc: T6.9, T4.15 |
| T6.11 | G6 | rtl-lead | Chưa bắt đầu | - | rtl/ris_ctrl + test shift register/latch | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: T6.10 |
| T6.12 | G6 | rtl-lead | Chưa bắt đầu | - | rtl/pc_if + test DMA/BRAM | - | - | 2026-12-24 | Ước lượng: 4 ngày; Phụ thuộc: T6.8 |
| T6.13 | G6 | rtl-lead | Chưa bắt đầu | - | rtl/sync + test cập nhật trong CP/khung | - | - | 2026-12-24 | Ước lượng: 4 ngày; Phụ thuộc: T6.6 |
| T6.14 | G6 | rtl-lead | Chờ duyệt (QA) | scripts/ci.sh ALL PASS (chạy tay) | CI cocotb tất cả khối PASS/FAIL | - | - | 2026-12-26 | Handoff docs/handoffs/T6.14.md; chưa có CI tự động; commit 3ef7522 |
| T6.15 | G6 | rtl-lead | Chờ duyệt (QA) | WNS 2.733 ns / WHS 0.131 ns; CDC: không cảnh báo | Vivado WNS/WHS ≥0 + CDC | - | - | 2026-12-26 | Handoff docs/handoffs/T6.15.md; đã nạp bitstream vòng cuối (sha256 1a1f9261); LED chưa xác nhận |
| T6.16 | G6 | rtl-lead | Chờ duyệt (QA) | LUT 127, FF 177, DSP 2, BRAM 0; công suất 0.103 W (Medium) | Vivado report LUT/FF/DSP/BRAM/power | - | - | 2026-12-26 | Handoff docs/handoffs/T6.16.md; DSP 2 là ngoại lệ PM |
| T7.1 | G6 | hil-integrator | Chưa bắt đầu | - | tb/ tự động sinh vector + chạy RTL + so | - | - | 2026-12-24 | Ước lượng: 4 ngày; Phụ thuộc: T6.14 |
| T7.2 | G6 | hil-integrator | Chờ duyệt (QA) | mismatch 0/2060 | scripts/mismatch.py → mismatch_rate | - | - | 2026-12-26 | Handoff docs/handoffs/T7.2.md; chưa có scripts/mismatch.py; Ước lượng: 2 ngày; Phụ thuộc: T7.1 |
| T7.3 | G6 | hil-integrator | Chưa bắt đầu | - | 1000 kịch bản, báo cáo lệch | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: T7.2 |
| T7.4 | G6 | hil-integrator | Chưa bắt đầu | - | Test biên bão hòa/tràn/0/mất khung | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: T7.3 |
| T7.5 | G6 | hil-integrator | Chưa bắt đầu | - | So BER/RMSE RTL vs float | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T7.4 |
| T7.6 | G6 | hil-integrator | Chưa bắt đầu | - | git tag RTL | - | - | 2026-12-24 | Ước lượng: 0,5 ngày; Phụ thuộc: T7.5 |
| T9.1 | G8 | hil-integrator | Chưa bắt đầu | - | Luồng PC–board UART/Ethernet + đọc kết quả | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: G6 |
| T9.2 | G8 | hil-integrator | Chưa bắt đầu | - | Cấu hình đo ghi T1.4 | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T9.1 |
| T9.3 | G8 | isac-scientist | Chưa bắt đầu | - | Điểm baseline không RIS/ngẫu nhiên | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T9.2 |
| T9.4 | G8 | hil-integrator | Chưa bắt đầu | - | SQNR + độ trễ board vs mô phỏng | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T9.2 |
| T9.5 | G8 | hil-integrator | Chưa bắt đầu | - | File HDF5/.npz + metadata + test | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: liên tục |
| T9.6 | G8 | hil-integrator | Chưa bắt đầu | - | analyze_*.py sinh hình | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T9.5 |
| T9.7 | G8 | dt-quant-lead | Chưa bắt đầu | - | Đối chiếu board/RTL/Python | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: E10, T9.6 |
| T9.8 | G8 | dt-quant-lead | Chưa bắt đầu | - | Bảng ngân sách sai số gộp T4.27 | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T9.7, T4.27 |
| T9.9 | G9 | hil-integrator | Chưa bắt đầu | - | Phát lại IQ lỗi → khóa khung/EVM/BER | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: E1, T4.23 |
| T9.10 | G9 | hil-integrator | Chưa bắt đầu | - | Đọc/ghi SigMF + thông lượng tối đa | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T9.5 |
| T9.11 | G9 | hil-integrator | Chưa bắt đầu | - | Logic analyzer timing shift register vs datasheet | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T6.11, T9.1 |
| T9.12 | G9 | hil-integrator | Chưa bắt đầu | - | Tiêm lỗi + readback, phát hiện 100% | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T9.11 |
| T9.13 | G9 | hil-integrator | Chưa bắt đầu | - | Vòng kín HIL với twin | - | - | 2026-12-24 | Ước lượng: 4 ngày; Phụ thuộc: T9.12, E4 |
| T9.14 | G9 | hil-integrator | Chưa bắt đầu | - | Ngân sách độ trễ đầu-cuối | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: E8, T9.11 |
| T9.15 | G9 | hil-integrator | Chưa bắt đầu | - | Calibration-in-the-loop trên twin | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T4.20, T6.9 |
| T9.16 | G8 | hil-integrator | Chưa bắt đầu | - | Hình CDF trễ/EVM/BER board vs twin | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T9.6, E8 |
| T9.17 | G8 | hil-integrator | Chưa bắt đầu | - | Hình hệ thống (a)–(f) | - | - | 2026-12-24 | Ước lượng: 4 ngày; Phụ thuộc: T9.14, T9.9, T9.11, T9.12, E3 |
| E1 | G8 | hil-integrator | Chưa bắt đầu | - | Loopback số OFDM, BER/EVM | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T9.4 |
| E2 | G8 | isac-scientist | Chưa bắt đầu | - | Kênh mô phỏng không RIS theo khoảng cách | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: E1 |
| E3 | G8 | isac-scientist | Chưa bắt đầu | - | Quét codebook, bản đồ công suất | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: E2, T4.14 |
| E4 | G8 | isac-scientist | Chưa bắt đầu | - | Độ lợi thuật toán vs baseline | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: E3 |
| E5 | G8 | isac-scientist | Chưa bắt đầu | - | Cảm biến mô phỏng, đo range | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: E1 |
| E6 | G8 | isac-scientist | Chưa bắt đầu | - | Phát hiện NLoS có/không RIS (P_d) | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: E3, E5 |
| E7 | G8 | isac-scientist | Chưa bắt đầu | - | Đo Doppler/vận tốc mục tiêu chuyển động | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: E5 |
| E8 | G8 | hil-integrator | Chưa bắt đầu | - | cycle_counter: trung bình + p99 | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T9.1, T6.10 |
| E9 | G8 | hil-integrator | Chưa bắt đầu | - | Soak test nhiều giờ, lỗi/trôi | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: E4 |
| E10 | G8 | hil-integrator | Chưa bắt đầu | - | 20–30 lần seed, mean/std/CI | - | - | 2026-12-24 | Ước lượng: 5 ngày; Phụ thuộc: E4–E9 |
| T10.1 | G4 | paper-editor | Chưa bắt đầu | - | Bản thảo methods + setup | - | - | 2026-12-24 | Ước lượng: 5 ngày; Phụ thuộc: T4.19 |
| T10.2 | G4 | paper-editor | Chưa bắt đầu | - | Danh sách hình + thông điệp một câu | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T10.1 |
| T10.3 | G8 | paper-editor | Chưa bắt đầu | - | Phần kết quả theo RQ1–RQ4 | - | - | 2026-12-24 | Ước lượng: 5 ngày; Phụ thuộc: G8 |
| T10.4 | G8 | paper-editor | Chưa bắt đầu | - | Introduction + Abstract | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: T10.3 |
| T10.5 | G8 | paper-editor | Chưa bắt đầu | - | Checklist nhất quán số liệu/hình | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T10.4 |
| T10.6 | G8 | paper-editor | Chưa bắt đầu | - | 2–3 người đọc thử (ngoài máy) | - | - | 2026-12-24 | Ước lượng: 5 ngày; Phụ thuộc: T10.5 |
| T10.7 | G8 | paper-editor | Chưa bắt đầu | - | Chọn nơi gửi + mẫu LaTeX + policy | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T10.6 |
| T11.1 | G8 | cto-architect | Chưa bắt đầu | - | README + license + hướng dẫn build | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: G8 |
| T11.2 | G8 | paper-editor | Chưa bắt đầu | - | Zenodo DOI + mã/dữ liệu | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T11.1 |
| T11.3 | G8 | paper-editor | Chưa bắt đầu | - | arXiv preprint (kiểm tra policy) | - | - | 2026-12-24 | Ước lượng: 1 ngày; Phụ thuộc: T10.7 |
| T11.4 | G8 | hil-integrator | Chưa bắt đầu | - | Video demo 1–2 phút/poster | - | - | 2026-12-24 | Ước lượng: 3 ngày; Phụ thuộc: T10.7 |
| T11.5 | G8 | paper-editor | Chưa bắt đầu | - | Bộ dữ liệu trả lời reviewer | - | - | 2026-12-24 | Ước lượng: 2 ngày; Phụ thuộc: T10.7 |

## Quyết định & cổng

| ID | Trạng thái | Ghi chú |
| --- | --- | --- |
| D1 | Đã chốt | Digilent Arty A7-100 (XC7A100T) |
| D2 | Đã quyết: hoãn | Không làm RIS vật lý/giai đoạn 8 trong phạm vi mức A |
| D3 | Đã chốt | Icarus Verilog 12.0 (ADR-001, 2026-12-24); Verilator 5.020 chỉ tùy chọn |

## Ngoài bảng (tùy chọn / ngoài mức A)

- T8.1–T8.7: giai đoạn 8, tùy chọn; D2 đã hoãn, chỉ xét lại sau G6 (cổng G7).
- H1–H10: kiểm chứng RIS và BS thật; chỉ làm khi qua G8 và G9.

## Handoff packets

- Mẫu: `docs/handoffs/TEMPLATE.md`
- Đặt tên: `docs/handoffs/<T>.md` (ví dụ `T1.2.md`, `T4.15.md`)

## Ghi chú cho `pm-scrum`

- Cột `Note` giữ ước lượng ngày công và phụ thuộc từ `PLAN.md`; cập nhật khi có ước lượng thực tế.
- Mỗi lần chuyển trạng thái phải có Handoff Packet, QA `PASS`, log T1.4 và `Last Update` (YYYY-MM-DD).
