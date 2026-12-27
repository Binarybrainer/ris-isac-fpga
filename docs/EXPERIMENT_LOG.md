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
| EXP-T1.1-02 | 2026-12-24 | T1.1 | `origin` GitHub HTTPS cấu hình tại local; nhánh `main`; không lưu credential | `3819a66` | BLOCKED: GitHub từ chối push vì thiếu username/token; chưa có nhánh remote được liệt kê | `git ls-remote --exit-code --heads https://github.com/Binarybrainer/ris-isac-fpga.git` (exit 2); `git push -u origin main` (authentication failed); `.venv/bin/pytest tests/test_T1_1_structure.py -q` (4 passed) |
| EXP-T1.1-03 | 2026-12-24 | T1.1 | Remote SSH `origin`; Python 3.12.3; pytest 9.2.0; `main` | `5a85f36` | PASS 8/8 tests; remote `main` trùng; QA recheck PASS; đóng T1.1 | `git ls-remote origin refs/heads/main`; `.venv/bin/pytest tests/test_T1_1_structure.py tests/test_T1_4_experiment_log.py -q`; full pytest 43/43; demo; validator |
| EXP-T1.2-01 | 2026-12-24 | T1.2 | Python 3.12.3; `.venv`; 9 gói pin trong `requirements.txt` | `cbda200` (kiểm tra lại ở `142c923`) | `pip check`: no broken requirements; pytest 14/14 PASS; `sim/demo.py` exit 0; cài từ requirements trong clone sạch thành công | `.venv/bin/pytest --junitxml=reports/junit.xml -q`; `.venv/bin/python sim/demo.py`; `reports/junit.xml` |
| EXP-T1.3-01 | 2026-12-24 | T1.3 | Icarus Verilog 12.0 (stable); cocotb 2.1.0; Python 3.12.3; seed `20261224` | `d9ab839` | PASS 1/1 test, 32/32 vector; 0 failure/skip | `.venv/bin/python scripts/run_t1_3_cocotb.py`; `reports/junit_t1_3.xml` |
| EXP-T1.3-02 | 2026-12-24 | T1.3 | Vivado 2023.1 (64-bit), part `xc7a100tcsg324-1`; RTL `rtl/cmul_smoke.v` | `d9ab839` | PASS tổng hợp/opt/place/route; exit 0; `VIVADO_T1_3_CHECK_OK`; 295 LUT, 0 FF, 0 DSP, 0 BRAM (dummy); timing NA do không có ràng buộc clock | `vivado -mode batch -nojournal -nolog -source hw/tcl/check_xc7a100t.tcl`; `reports/vivado_t1_3.log`, `reports/vivado_t1_3/{utilization,timing}.rpt` |
| EXP-T1.3-03 | 2026-12-24 | T1.3 | Vivado `hw_server`; board USB FT2232H (Digilent); thao tác chỉ đọc | `d9ab839` | PASS nhận target `localhost:3121/xilinx_tcf/Digilent/210319AE1BC4A`; device `xc7a100t_0`; `PART=xc7a100t`; `IDCODE=0x13631093`; `JTAG_PROBE_DONE` | `vivado -mode batch -nojournal -nolog -source hw/tcl/probe_jtag.tcl`; `reports/jtag_probe.log` |
| EXP-T1.4-01 | 2026-12-24 | T1.4 | Python 3.12.3; pytest 9.2.0; nhật ký Markdown | `136ba1a` | PASS 4/4 test validator; log hiện tại hợp lệ (`OK: docs/EXPERIMENT_LOG.md hợp lệ`); toàn bộ pytest 18 passed tại thời điểm commit | `.venv/bin/python scripts/validate_experiment_log.py docs/EXPERIMENT_LOG.md`; `.venv/bin/pytest tests/test_T1_4_experiment_log.py -q` |
| EXP-T1.5-01 | 2026-12-24 | T1.5 | Python 3.12.3; numpy 2.5.5; matplotlib 3.11.2; seed gốc `20261224` | `c345d6a` | PASS 6/6 test: seed con ổn định, rng tái lập, PDF/PNG/JSON giống từng byte giữa hai lần lưu | `.venv/bin/pytest tests/test_T1_5_reproducibility.py -q`; `sim/repro.py`, `sim/plotting.py` |
| EXP-T1.6-01 | 2026-12-24 | T1.6 | Bảng ngân sách mức A; board đã nhận qua JTAG (chỉ đọc) | `df57d59` | PASS 3/3 test nội dung bảng; không bịa giá, không mua RIS/SDR/RF | `.venv/bin/pytest tests/test_T1_6_budget.py -q`; `docs/BUDGET.md` |
| EXP-T2.1-01 | 2026-12-24 | T2.1 | Python 3.12.3; pytest 9.2.0; OpenAlex snapshot + Crossref/arXiv verify | `4cfea0d` | PASS 3/3 test; ma trận 50 × 16 hợp lệ; commit `2581cfa` có 30 tests (không phải 43); QA recheck PASS | `.venv/bin/pytest tests/test_T2_1_literature_matrix.py -q`; `paper/literature/matrix.csv`, `references_verified.json`; QA recheck |
| EXP-T2.2-01 | 2026-12-24 | T2.2 | Python 3.12.3; Crossref 49 DOI + arXiv API 1905.05130 | `4cfea0d` | PASS 3/3 test; 49 Crossref + 1 arXiv; năm/venue discrepancies ghi đúng và có test; QA recheck PASS | `.venv/bin/pytest tests/test_T2_2_verified_titles.py -q`; `paper/literature/verified_titles.md`; QA recheck |
| EXP-T2.3-01 | 2026-12-24 | T2.3 | Python 3.12.3; 50 abstract OpenAlex (chưa đọc toàn văn) | `a6eab82` | PASS 3/3 test: 50 ghi chú đủ 4 mục, đủ DOI, nêu rõ mức metadata+abstract, không bịa công thức | `.venv/bin/pytest tests/test_T2_3_reading_notes.py -q`; `paper/literature/reading_notes.md` |
| EXP-T2.3-02 | 2026-12-26 | T2.3 | Đọc toàn văn 50 bài (P19 đọc một phần do text trống); đọc kỹ lại 24 bài theo mục/công thức/trang | `3ffed96` | Test 5/5 PASS: mỗi mục đúng một dòng Mức đọc và trích dẫn fulltext/Pxx.pdf; 24 mục sửa theo toàn văn (nhiều lỗi trang và chi tiết trong bản cũ) | paper/literature/reading_notes.md; `tests/test_T2_3_reading_notes.py` |
| EXP-T2.3-03 | 2026-12-27 | T2.3 | Sửa lỗi QA: 35 PDF trên máy lab (fulltext/, không commit), đối chiếu số trang bằng pdfinfo; P19 đánh dấu đọc một phần; 15 bài thiếu PDF đánh dấu chưa kiểm chứng | 8180127 (căn cứ) | Test 7/7 PASS: PDF tồn tại, số trang khớp, không nhãn mơ hồ, header 35/50 | paper/literature/reading_notes.md; tests/test_T2_3_reading_notes.py |
| EXP-T2.3-04 | 2026-12-27 | T2.3 | Có đủ 50 PDF trên máy lab (fulltext/, không commit); đối chiếu trích dẫn của 15 bài vừa có PDF bằng 5 nhóm agent, sửa trang/công thức/ký hiệu; gỡ nhãn cho 14 bài, giữ nhãn P42 | b63f1de (căn cứ) | Test 7/7 PASS (PDF tồn tại, số trang khớp pdfinfo, không nhãn mơ hồ, header 50/50, nhãn còn lại đúng 1: P42) | paper/literature/reading_notes.md; tests/test_T2_3_reading_notes.py |
| EXP-T2.4-01 | 2026-12-24 | T2.4 | Python 3.12.3; bản nháp từ 50 abstract; 2730 từ (có bảng cuối) | `4cfea0d` | PASS 3/3 test về cấu trúc; QA CONDITIONAL vì phụ thuộc T2.3 full-text; cần rà bản nháp sau khi T2.3 xong | `.venv/bin/pytest tests/test_T2_4_related_work.py -q`; `paper/literature/related_work_draft.md`; QA recheck |
| EXP-T2.4-02 | 2026-12-27 | T2.4 | Python 3.12.3; viết lại từ ghi chú toàn văn T2.3 (`reading_notes.md`); sửa tác giả P34/P35 và mô tả P02 | `c481630` | PASS 3/3 test T2.4 (độ dài, mục, trích dẫn ∈ ma trận, bảng cuối, từ khóa); chờ QA độc lập | `.venv/bin/pytest tests/test_T2_4_related_work.py -q` |
| EXP-T2.5-01 | 2026-12-24 | T2.5 | Python 3.12.3; số đếm từ `matrix.csv` | `d7cc8f0` | PASS 2/2 test cấu trúc/số đếm; QA BLOCK cho G2 vì chưa có xác nhận người duyệt | `.venv/bin/pytest tests/test_T2_5_positioning.py -q`; `paper/literature/positioning.md`; QA recheck |
| EXP-T2.6-01 | 2026-12-24 | T2.6 | Python 3.12.3; ADR-002 + cập nhật `PLAN.md` mục 0.2–0.3 | `e17700e` | PASS 2/2 test: ADR-002 chốt RQ1–RQ4, C1–C3, G-1–G-4, L1–L4/D1–D3; PLAN trỏ ADR-002, không đổi phạm vi mức A | `.venv/bin/pytest tests/test_T2_6_rq_contributions.py -q`; `docs/adr/ADR-002-rq-contributions.md` |
| EXP-T3.1-01 | 2026-12-27 | T3.1 | Python 3.12.3; số tham chiếu từ công thức trong `tests/test_T3_model.py` | `e991865` | PASS 5/5 test T3 (số và cấu trúc); chưa có QA độc lập | `.venv/bin/pytest tests/test_T3_model.py -q` |
| EXP-T3.2-01 | 2026-12-27 | T3.2 | Python 3.12.3; số tham chiếu từ công thức trong `tests/test_T3_model.py` | `e991865` | PASS 5/5 test T3 (số và cấu trúc); chưa có QA độc lập | `.venv/bin/pytest tests/test_T3_model.py -q` |
| EXP-T3.3-01 | 2026-12-27 | T3.3 | Python 3.12.3; số tham chiếu từ công thức trong `tests/test_T3_model.py` | `e991865` | PASS 5/5 test T3 (số và cấu trúc); chưa có QA độc lập | `.venv/bin/pytest tests/test_T3_model.py -q` |
| EXP-T3.4-01 | 2026-12-27 | T3.4 | Python 3.12.3; số tham chiếu từ công thức trong `tests/test_T3_model.py` | `e991865` | PASS 5/5 test T3 (số và cấu trúc); chưa có QA độc lập | `.venv/bin/pytest tests/test_T3_model.py -q` |
| EXP-T3.5-01 | 2026-12-27 | T3.5 | Python 3.12.3; số tham chiếu từ công thức trong `tests/test_T3_model.py` | `e991865` | PASS 5/5 test T3 (số và cấu trúc); chưa có QA độc lập | `.venv/bin/pytest tests/test_T3_model.py -q` |
| EXP-T3.6-01 | 2026-12-27 | T3.6 | Python 3.12.3; số tham chiếu từ công thức trong `tests/test_T3_model.py` | `e991865` | PASS 5/5 test T3 (số và cấu trúc); chưa có QA độc lập | `.venv/bin/pytest tests/test_T3_model.py -q` |
| EXP-T3.7-01 | 2026-12-27 | T3.7 | Python 3.12.3; số tham chiếu từ công thức trong `tests/test_T3_model.py` | `e991865` | PASS 5/5 test T3 (số và cấu trúc); chưa có QA độc lập | `.venv/bin/pytest tests/test_T3_model.py -q` |
| EXP-T3.8-01 | 2026-12-27 | T3.8 | Python 3.12.3; số tham chiếu từ công thức trong `tests/test_T3_model.py` | `e991865` | PASS 5/5 test T3 (số và cấu trúc); chưa có QA độc lập | `.venv/bin/pytest tests/test_T3_model.py -q` |
| EXP-T3.9-01 | 2026-12-27 | T3.9 | Python 3.12.3; số tham chiếu từ công thức trong `tests/test_T3_model.py` | `e991865` | PASS 5/5 test T3 (số và cấu trúc); chưa có QA độc lập | `.venv/bin/pytest tests/test_T3_model.py -q` |
| EXP-T4.1-01 | 2026-12-27 | T4.1 | Python 3.12.3 (.venv lab); seed cố định; QAM 4/16; K=1024, CP=256 | 9f6d067 | 5 passed (BER=0, công suất, Parseval miền thời gian, kích thước, CP) | `tests/test_T4_1_waveform.py`; `pytest -q` |
| EXP-T4.2-01 | 2026-12-27 | T4.2 | Python 3.12.3 (.venv lab); seed cố định; kênh Rayleigh/Rician/đa đường/UPA | 9f6d067 | 9 passed (E abs(h)^2=1, κ, path loss, UPA, cascade, đa đường) | `tests/test_T4_2_channel.py`; `pytest -q` |
| EXP-T4.3-01 | 2026-12-27 | T4.3 | Python 3.12.3 (.venv lab); seed cố định; lượng tử b=1..3; 20000 mẫu pha ngẫu nhiên | fb2632e | 10 passed (lượng tử, căn pha, E abs(c)^2, kích thước, biên độ) | `tests/test_T4_3_ris.py`; `pytest -q` |
| EXP-T4.4-01 | 2026-12-27 | T4.4 | Python 3.12.3 (.venv lab); seed cố định; K=256, M=32; CA-CFAR Pfa=1e-6 | 41abe94 | 7 passed (đỉnh RD = M·abs(a), CFAR đúng đỉnh, alpha) | `tests/test_T4_4_radar.py`; `pytest -q` |
| EXP-T4.5-01 | 2026-12-27 | T4.5 | Python 3.12.3 (.venv lab); seed cố định; pilot K=64, PDP decay=2, L=8; SNR 30 dB, 5 seed | 9f6d067 | 5 passed (đã thay thế bằng EXP-T4.5-02); sai số range/Doppler tối đa 0,23 bin (ngưỡng 0,5); sai số góc đạt nửa bin | `tests/test_T4_5_estimation.py`; `pytest -q` |
| EXP-T4.6-01 | 2026-12-27 | T4.6 | Python 3.12.3 (.venv lab); seed cố định; Q/Q⁻¹ bisection; CRB trễ theo Liu et al. 2022 Eq. (23) | fb2632e, 462279b | 11 passed (BER, EVM, rate, RMSE, P_d, Q⁻¹, CRB) | `tests/test_T4_6_metrics.py`; `pytest -q` |
| EXP-T4.8-01 | 2026-12-27 | T4.8 | Python 3.12.3 (.venv lab); seed cố định; lưới tất định 2^20 điểm; b=1..3 và b=20 | 41abe94 | 8 passed; b=1..4 khớp −3,92; −0,91; −0,22; −0,056 dB (sai số ≤0,005 dB) | `tests/test_T4_8_sinc2.py`; `pytest -q` |
| EXP-T4.9-01 | 2026-12-27 | T4.9 | Python 3.12.3 (.venv lab); seed cố định; N=4,16,64; 20000 mẫu pha ngẫu nhiên | 9f6d067 | 2 passed; độ dốc log-log 2,0000 (căn pha) và 0,9973 (ngẫu nhiên) | `tests/test_T4_9_gain.py`; `pytest -q` |
| EXP-T4.4-02 | 2026-12-27 | T4.4 | Python 3.12.3 (.venv lab); seed cố định; K=256, M=32; dF=1 MHz, T_s=10 µs, f_c=1 GHz | 0e1d03e | 9 passed (gồm echo vật lý R/v/RCS khớp bin nguyên và thập phân trong 0,5 bin) | `tests/test_T4_4_radar.py`; `pytest -q` |
| EXP-T4.5-02 | 2026-12-27 | T4.5 | Python 3.12.3 (.venv lab); seed 90–94; N=16, G=1024; SNR 30 dB | d259196 | 6 passed; góc lệch bin sai số tối đa 0,26 bin (ngưỡng 0,5) | `tests/test_T4_5_estimation.py`; `pytest -q` |

## Chi tiết

### EXP-T1.1-01 — Cấu trúc repo và clone sạch

- **Ngày:** 2026-12-24.
- **Cấu hình:** Python 3.12.3, pytest 9.2.0, git nhánh `main`.
- **Commit kiểm tra:** `142c923` (`fix(T1.1): giữ thư mục rỗng constraints và python_dt bằng .gitkeep`), sau `64b63a1`.
- **Kết quả:**
  - `tests/test_T1_1_structure.py`: 4 passed.
  - Clone từ repo local sang `/tmp/ris-isac-clone-CGETDm`, tạo venv mới và cài `requirements.txt`: cài thành công ở lần thử lại (lần đầu pip gặp lỗi tạm thời `JSONDecodeError` từ index); sau đó `pytest` 14 passed, `sim/demo.py` exit 0, `run_t1_3_cocotb.py` 1 test / 32 vector PASS.
- **Giới hạn:** chưa cấu hình remote GitHub/GitLab; clone sạch được kiểm tra từ repo local.

### EXP-T1.1-02 — Kiểm tra remote GitHub

- **Ngày:** 2026-12-24.
- **Cấu hình:** Remote `origin` trỏ tới `https://github.com/Binarybrainer/ris-isac-fpga.git`; nhánh local `main`; không dùng hoặc ghi credential.
- **Commit tại thời điểm kiểm tra:** `3819a66`.
- **Kết quả:** Endpoint GitHub trả HTTP 200 nhưng chưa liệt kê branch remote; `git push -u origin main` bị từ chối vì chưa có xác thực. T1.1 vẫn bị chặn, chưa được QA recheck.
- **Bằng chứng:** `.venv/bin/pytest tests/test_T1_1_structure.py -q` → 4 passed; `.venv/bin/python scripts/validate_experiment_log.py docs/EXPERIMENT_LOG.md` → OK; lệnh GitHub ghi tại dòng EXP-T1.1-02.

### EXP-T1.1-03 — Xác minh push SSH

- **Ngày:** 2026-12-24.
- **Cấu hình:** Remote SSH `origin`; local branch `main`; commit chứa hồ sơ QA `5a85f36`.
- **Kết quả:** `refs/heads/main` trên remote trùng local; 8 test mục tiêu PASS, full pytest 43/43, demo và validator PASS. QA độc lập recheck kết luận PASS; T1.1 được đóng.
- **Bằng chứng:** `.venv/bin/pytest tests/test_T1_1_structure.py tests/test_T1_4_experiment_log.py -q`; full pytest 43/43 (QA); `.venv/bin/python sim/demo.py` (QA); `.venv/bin/python scripts/validate_experiment_log.py docs/EXPERIMENT_LOG.md`; `git ls-remote origin refs/heads/main`.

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

### EXP-T1.4-01 — Kiểm tra định dạng nhật ký thí nghiệm

- **Ngày:** 2026-12-24.
- **Cấu hình:** Python 3.12.3, pytest 9.2.0; script `scripts/validate_experiment_log.py`.
- **Commit:** `136ba1a` (`feat(T1.4): chuẩn hóa nhật ký thí nghiệm và script kiểm tra định dạng`).
- **Kết quả:** `validate_experiment_log.py docs/EXPERIMENT_LOG.md` in `OK: docs/EXPERIMENT_LOG.md hợp lệ`, exit 0; `tests/test_T1_4_experiment_log.py` 4 passed (bắt lỗi ngày, commit, ID trùng, thiếu cột). Lần chạy đầu phát hiện validator quá chặt với ô commit có backtick/ghi chú; đã sửa cho phép hash ở đầu ô và giữ kiểm tra hash hợp lệ.
- **Bằng chứng:** `scripts/validate_experiment_log.py`, `tests/test_T1_4_experiment_log.py`, `docs/CONVENTIONS.md`.

### EXP-T1.5-01 — Quy ước seed cố định và hình tái lập

- **Ngày:** 2026-12-24.
- **Cấu hình:** Python 3.12.3, numpy 2.5.5, matplotlib 3.11.2; seed gốc `20261224`; backend `Agg`.
- **Commit:** `c345d6a` (`feat(T1.5): quy ước seed cố định, sinh hình tái lập và tài liệu CONVENTIONS`).
- **Kết quả:** 6/6 test PASS: `MASTER_SEED=20261224`; `derive_seed`/`make_rng` tái lập và tách theo nhãn; hai lần lưu cùng một hình cho PDF, PNG, JSON giống nhau từng byte; tên hình nguy hiểm bị từ chối.
- **Bằng chứng:** `sim/repro.py`, `sim/plotting.py`, `tests/test_T1_5_reproducibility.py`, `docs/CONVENTIONS.md`.

### EXP-T1.6-01 — Bảng ngân sách và danh sách mua sắm

- **Ngày:** 2026-12-24.
- **Cấu hình:** Mức A (Arty A7-100, không RIS vật lý/SDR); đối chiếu trạng thái board qua log JTAG T1.3.
- **Commit:** `df57d59` (`docs(T1.6): bảng ngân sách và danh sách mua sắm mức A`).
- **Kết quả:** 3/3 test PASS trên `docs/BUDGET.md`: có mục board, cáp USB, nguồn, logic analyzer; ghi nhận board+cáp đã có qua JTAG; không mua RIS/SDR/anten/buồng RF; giá để `[Cần khảo giá]`/`[Cần xác nhận]`, không bịa số tiền.
- **Bằng chứng:** `docs/BUDGET.md`, `tests/test_T1_6_budget.py`.

### EXP-T2.1-01 — Ma trận so sánh 50 bài

- **Ngày:** 2026-12-24.
- **Cấu hình:** Python 3.12.3, pytest 9.2.0; metadata OpenAlex chụp 2026-12-24; xác minh Crossref/arXiv (xem EXP-T2.2-01).
- **Commit:** `2581cfa` (`feat(T2.1): ma trận so sánh 50 bài và metadata đã xác minh`).
- **Kết quả:** `paper/literature/matrix.csv` 50 dòng, 16 cột bắt buộc; 5 nhóm; 50 DOI duy nhất; tiêu đề/năm/venue/DOI khớp `references_verified.json`. Test `tests/test_T2_1_literature_matrix.py` 3 passed. Toàn bộ pytest **tại commit `2581cfa`**: 30 passed (27 test T1 + 3 test T2.1); 43 passed là trạng thái HEAD sau khi thêm các test T2.2–T2.6 (đã sửa theo QA vòng 1).
- **Bằng chứng:** `paper/literature/matrix.csv`, `paper/literature/references_verified.json`, `paper/literature/README.md`.

### EXP-T2.2-01 — Xác minh tiêu đề/DOI

- **Ngày:** 2026-12-24.
- **Cấu hình:** Python 3.12.3; OpenAlex API; Crossref REST API `/works/{doi}`; arXiv API `id_list=1905.05130`.
- **Commit:** `ee270cf` (`feat(T2.2): danh sách 50 tiêu đề đã xác minh Crossref/arXiv`).
- **Kết quả:** 49/49 DOI Crossref trả về đúng tiêu đề (similarity = 1.0); 1 preprint arXiv xác minh đúng tiêu đề RFocus; 50/50 bài có DOI; `verified_titles.md` liệt kê đủ 50 mã và DOI. Năm: 39/49 bài Crossref trùng năm OpenAlex, 10/49 bài lệch đúng 1 năm (P03, P07, P20, P28, P31, P33, P34, P36, P38, P40 — online-first vs số phát hành, dùng năm OpenAlex trong danh sách); venue: 43/49 trùng nguyên văn, 6/49 khác chuẩn hóa (P09, P27, P29, P42, P48, P49). Test `tests/test_T2_2_verified_titles.py` 3 passed (đã bổ sung kiểm tra năm/venue theo QA vòng 1).
- **Bằng chứng:** `paper/literature/references_verified.json`, `paper/literature/verified_titles.md`.

### EXP-T2.3-01 — Ghi chú đọc từ abstract

- **Ngày:** 2026-12-24.
- **Cấu hình:** Python 3.12.3; 50 abstract từ OpenAlex; **chưa đọc toàn văn PDF**.
- **Commit:** `a6eab82` (`docs(T2.3): ghi chú đọc 50 bài từ abstract`).
- **Kết quả:** 50 ghi chú P01–P50, mỗi bài đủ 4 mục Giả thiết/Công thức-ý chính/Hạn chế/Khoảng trống; nêu rõ không chép công thức ngoài abstract; không có placeholder. Test `tests/test_T2_3_reading_notes.py` 3 passed. **Chưa đạt yêu cầu đọc kỹ toàn văn 30–40 bài**; cần bổ sung trước khi gửi bài.
- **Bằng chứng:** `paper/literature/reading_notes.md`.

### EXP-T2.4-01 — Bản nháp related work

- **Ngày:** 2026-12-24.
- **Cấu hình:** Python 3.12.3; thống kê từ `related_work_draft.md` (2730 từ sau khi bổ sung bảng cuối).
- **Commit:** `267037b` (`docs(T2.4): bản nháp related work 3–5 trang`); bổ sung bảng cuối theo QA vòng 1 ở commit kế tiếp.
- **Kết quả:** bản nháp 5 mục, 2730 từ (3–5 trang ước tính), có bảng cuối "Bài của tôi khác gì?", trích dẫn ≥35 bài trong ma trận; mọi mã `[Pxx]` tồn tại; nêu rõ bằng chứng abstract và giới hạn L1–L4. Test `tests/test_T2_4_related_work.py` 3 passed (kiểm thêm bảng cuối).
- **Bằng chứng:** `paper/literature/related_work_draft.md`.

### EXP-T2.4-02 — Viết lại related work từ toàn văn

- **Ngày:** 2026-12-27.
- **Cấu hình:** Python 3.12.3; thống kê từ `related_work_draft.md`; nguồn là `reading_notes.md` (T2.3, toàn văn).
- **Commit:** `c481630` (`docs(T2.4): viết lại related work từ ghi chú toàn văn T2.3, sửa tác giả P34/P35 và mô tả P02`).
- **Kết quả:** `pytest tests/test_T2_4_related_work.py` 3/3 pass; mọi mã `[Pxx]` có trong `matrix.csv`; bảng cuối "Bài của tôi khác gì?" có cột "Đề tài mức A này". Đã sửa lỗi tác giả P34 (Yu, không phải Wang) và P35 (Zhong, không phải Liu), và mô tả P02 là pha rời rạc b bit.
- **Bằng chứng:** `paper/literature/related_work_draft.md`, `tests/test_T2_4_related_work.py`.

### EXP-T3.1-01 — Mục hình học 3D và hệ tọa độ

- **Ngày:** 2026-12-27.
- **Cấu hình:** Python 3.12.3; tham số trong `paper/model/system_model.md`.
- **Commit:** `e991865`.
- **Kết quả:** Kiểm tra cấu trúc tài liệu (`test_T3_model.py`), chưa có kiểm số riêng cho hình học.
- **Bằng chứng:** `paper/model/system_model.md`, `tests/test_T3_model.py`.

### EXP-T3.2-01 — Mô hình tín hiệu truyền thông

- **Ngày:** 2026-12-27.
- **Cấu hình:** Python 3.12.3; tham số trong `paper/model/system_model.md`.
- **Commit:** `e991865`.
- **Kết quả:** Kiểm băng thông; kênh chưa mô phỏng số.
- **Bằng chứng:** `paper/model/system_model.md`, `tests/test_T3_model.py`.

### EXP-T3.3-01 — Mô hình tín hiệu cảm biến

- **Ngày:** 2026-12-27.
- **Cấu hình:** Python 3.12.3; tham số trong `paper/model/system_model.md`.
- **Commit:** `e991865`.
- **Kết quả:** Chưa có kiểm số; mô hình chỉ viết ở mức công thức.
- **Bằng chứng:** `paper/model/system_model.md`, `tests/test_T3_model.py`.

### EXP-T3.4-01 — Mô hình RIS tham số hóa

- **Ngày:** 2026-12-27.
- **Cấu hình:** Python 3.12.3; tham số trong `paper/model/system_model.md`.
- **Commit:** `e991865`.
- **Kết quả:** Tham số chưa nạp vào mã; chưa có file cấu hình.
- **Bằng chứng:** `paper/model/system_model.md`, `tests/test_T3_model.py`.

### EXP-T3.5-01 — Metric và đơn vị

- **Ngày:** 2026-12-27.
- **Cấu hình:** Python 3.12.3; tham số trong `paper/model/system_model.md`.
- **Commit:** `e991865`.
- **Kết quả:** Đơn vị và công thức đã ghi; chưa có hàm đo.
- **Bằng chứng:** `paper/model/system_model.md`, `tests/test_T3_model.py`.

### EXP-T3.6-01 — Phát biểu bài toán tối ưu

- **Ngày:** 2026-12-27.
- **Cấu hình:** Python 3.12.3; tham số trong `paper/model/system_model.md`.
- **Commit:** `e991865`.
- **Kết quả:** Chưa có thuật toán giải; chỉ phát biểu.
- **Bằng chứng:** `paper/model/system_model.md`, `tests/test_T3_model.py`.

### EXP-T3.7-01 — Tham chiếu lý thuyết: sinc²

- **Ngày:** 2026-12-27.
- **Cấu hình:** Python 3.12.3; tham số trong `paper/model/system_model.md`.
- **Commit:** `e991865`.
- **Kết quả:** PASS số tham chiếu; khớp mục 1.4 báo cáo ở ba mức bit.
- **Bằng chứng:** `paper/model/system_model.md`, `tests/test_T3_model.py`.

### EXP-T3.8-01 — Sơ đồ TikZ hệ thống và thang thời gian

- **Ngày:** 2026-12-27.
- **Cấu hình:** Python 3.12.3; tham số trong `paper/model/system_model.md`.
- **Commit:** `e991865`.
- **Kết quả:** Chưa biên dịch: không có LaTeX template; thang thời gian chưa làm.
- **Bằng chứng:** `paper/model/system_model.md`, `tests/test_T3_model.py`.

### EXP-T3.9-01 — Danh sách hình lý thuyết F1–F7 và gán RQ

- **Ngày:** 2026-12-27.
- **Cấu hình:** Python 3.12.3; tham số trong `paper/model/system_model.md`.
- **Commit:** `e991865`.
- **Kết quả:** Bảng gán RQ có; hình chưa vẽ.
- **Bằng chứng:** `paper/model/system_model.md`, `tests/test_T3_model.py`.

### EXP-T2.5-01 — Trang positioning

- **Ngày:** 2026-12-24.
- **Cấu hình:** Python 3.12.3; số đếm từ `matrix.csv` (50 dòng).
- **Commit:** `d7cc8f0` (`docs(T2.5): trang positioning và bằng chứng khoảng trống`).
- **Kết quả:** trang positioning có bảng "Bài của tôi khác gì"; số đếm khớp ma trận: 24/50 RIS-ISAC, 24/24 không phần cứng, 5/50 pha rời rạc, 15 dòng có phần cứng, 49/50 không nêu mã nguồn; ghi rõ **chưa có người duyệt** (tiêu chí G2 chưa đạt). Test `tests/test_T2_5_positioning.py` 2 passed.
- **Bằng chứng:** `paper/literature/positioning.md`.

### EXP-T2.6-01 — Chốt RQ/đóng góp

- **Ngày:** 2026-12-24.
- **Cấu hình:** Python 3.12.3; ADR-002; cập nhật `PLAN.md` mục 0.2–0.3.
- **Commit:** `e17700e` (`docs(T2.6): chốt RQ, đóng góp và cập nhật PLAN theo ADR-002`).
- **Kết quả:** ADR-002 chốt RQ1–RQ4, C1–C3, ánh xạ G-1–G-4, giới hạn L1–L4/D1–D3; `PLAN.md` trỏ ADR-002, không đổi phạm vi mức A/D2. Test `tests/test_T2_6_rq_contributions.py` 2 passed.
- **Bằng chứng:** `docs/adr/ADR-002-rq-contributions.md`, `PLAN.md`.
| EXP-T4.7-01 | 2026-12-27 | T4.7 | Python 3.12.3 (.venv lab); seed MASTER_SEED qua repro.make_rng; QPSK, M=8, K=64, CP=16, N=16 RIS b=2, SNR 10 dB | 66aa538 | 4 passed (golden 1e-12 và 3 test hành vi); QA CONDITIONAL, chưa Xong | `./.venv/bin/python -m pytest tests/test_T4_7_regression.py -q`; `docs/handoffs/T4.7.md` |
| EXP-T4.10-01 | 2026-12-27 | T4.10 | Python 3.12.3 (.venv lab); seed make_rng T4.10/snr; M=32, K=256, SNR -5..20 dB, 200 lần lặp | 66aa538 | 3 passed; RMSE/√CRB trong 0,96–1,09 theo docstring test; QA CONDITIONAL | `./.venv/bin/python -m pytest tests/test_T4_10_rmse_crb.py -q` (~52 s); `docs/handoffs/T4.10.md` |
| EXP-T4.12-01 | 2026-12-27 | T4.12 | Python 3.12.3 (.venv lab); seed 20240612; N=64, 20000 lần thử pha ngẫu nhiên | 66aa538 | 3 passed; công suất kỳ vọng khớp Σ\|g\|²\|h\|² trong 4·SE; QA CONDITIONAL | `./.venv/bin/python -m pytest tests/test_T4_12_random_baseline.py -q`; `docs/handoffs/T4.12.md` |
| EXP-T4.13-01 | 2026-12-27 | T4.13 | Python 3.12.3 (.venv lab); seed 20240613; lưới pha tất định N=64 và 4096, b=1..4 | 66aa538 | 5 passed; tỉ lệ khớp sinc²(π/2^b), dung sai 0,01 dB [Giả định]; QA CONDITIONAL | `./.venv/bin/python -m pytest tests/test_T4_13_aligned_quant_baseline.py -q`; `docs/handoffs/T4.13.md` |
| EXP-T4.20-01 | 2026-12-27 | T4.20 | Python 3.12.3 (.venv lab); seed 20260; N=16, M=20000; sigma 5/10/20 độ, d 0,2/0,5/1,0 | 088fd3f | 27 passed; sweep sai số tương đối ≤ 0,03% so với lý thuyết (ngưỡng 2% đặt trước); QA lại PASS; phần delta/drift/sweep chưa commit | `./.venv/bin/python scripts/sweep_impairments.py`; `./.venv/bin/python -m pytest tests/test_T4_20_impairments.py -q`; `docs/handoffs/T4.20.md` |
| EXP-T4.21-01 | 2026-12-27 | T4.21 | Python 3.12.3 (.venv lab); coupling 1 chiều rho=0,2 và g(theta)=cos^q, q=2 là tham số giả định | 088fd3f | 10 passed; rho=0 trả về đầu ra không coupling; QA lại PASS; sửa sau commit chưa commit | `./.venv/bin/python -m pytest tests/test_T4_21_coupling.py -q`; `docs/handoffs/T4.21.md` |
| EXP-T4.23-01 | 2026-12-27 | T4.23 | Python 3.12.3 (.venv lab); seed cố định trong test; IQ, ADC b=1..10, CFO, nhiễu pha, Rapp, DC | 088fd3f | 75 passed; QA lại PASS; phần sửa sau commit chưa commit | `./.venv/bin/python -m pytest tests/test_T4_23_hw_errors.py -q`; `docs/handoffs/T4.23.md` |
| EXP-T4.25-01 | 2026-12-27 | T4.25 | Python 3.12.3 (.venv lab); seed 1; K=64, L=8, 400 trial, SNR pilot -5..20 dB | 088fd3f | 6 passed; MSE LS khớp σ²·7/6 trong 5%; QA lại PASS; phần sửa sau commit chưa commit | `./.venv/bin/python -m pytest tests/test_T4_25_pilot_error.py -q`; `docs/handoffs/T4.25.md` |
| EXP-T4.14-01 | 2026-12-27 | T4.14 | Python 3.12.3 (.venv lab); seed 20240614+os; lưới 4x4, os=1,2,4, b=1..4, 2000 trial; kênh LoS (chính, chọn hậu nghiệm) và pha ngẫu nhiên | chưa commit | 8 passed, 2 xfailed; LoS đạt ngưỡng sinc2_b + grid − 4·SE [Giả định]; pha ngẫu nhiên vi phạm ở os=2,4 (os=4,b=1: −4,96 dB so với ngưỡng −4,45 dB); QA CONDITIONAL | `./.venv/bin/python -m pytest tests/test_T4_14_codebook.py -q`; `docs/handoffs/T4.14.md` |
