# Positioning — khoảng trống và khác biệt của đề tài (T2.5)

- **Ngày:** 2026-12-24. **Người lập:** `paper-editor` / `isac-scientist` (nháp cho `cto-architect` chốt tại T2.6).
- **Bằng chứng:** 50 bài đã xác minh DOI (`verified_titles.md`), ma trận phân loại (`matrix.csv`), ghi chú đọc từ abstract (`reading_notes.md`). **Chưa đọc toàn văn**; mọi con số dưới đây đếm từ `matrix.csv`, không phải khảo sát toàn bộ tài liệu.
- **Trạng thái duyệt (tiêu chí G2):** `Chờ thầy hướng dẫn/đồng nghiệp xem qua` — **chưa có người duyệt**, không tự ghi nhận đã duyệt.

## 1. Khoảng trống chính (từ 50 bài)

| # | Khoảng trống | Bằng chứng đếm từ `matrix.csv` | Liên quan |
| --- | --- | --- | --- |
| G-1 | Thiếu đồng thời **pha RIS rời rạc 1–2 bit** và **chuỗi OFDM-ISAC** | 24/50 bài thuộc nhóm RIS + ISAC/sensing; chỉ 1 bài [P33] nêu pha rời rạc rõ ràng và đó là mô phỏng không OFDM; 5/50 bài nêu pha rời rạc/1-bit/2-bit [P05,P08,P12,P13,P33], trong đó 4 bài là prototype/thí nghiệm truyền thông | RQ1, C1 |
| G-2 | Thiếu **tài nguyên FPGA và độ trễ đo bằng cycle counter** cho vòng RIS-ISAC | 24/24 bài RIS + ISAC/sensing ghi `hardware=Không` (mô phỏng/lý thuyết); các bài FPGA [P48–P50] chỉ làm OFDM/radar, không có RIS; không bài nào báo cáo cycle counter cập nhật RIS | RQ3, C2 |
| G-3 | Thiếu **đánh giá fixed-point và bit-exact Python–RTL** | Không bài nào trong 50 bài báo cáo SQNR/RMSE theo bit-width kèm đối chiếu bit-exact; [P50] dùng floating-point để tránh suy giảm fixed-point | RQ2, RQ4, C2, C3 |
| G-4 | Thiếu **mã nguồn/dữ liệu tái lập** cho RIS-ISAC | Chỉ [P47] OpenISAC nêu mã nguồn mở nhưng chạy host PC/USRP, không RIS, không FPGA; 49/50 bài không nêu mã nguồn trong abstract | RQ4, C3 |

**Kiểm đếm nguồn:** `category="RIS + ISAC / sensing"` có 24 dòng; `hardware="Không"` đủ 24 dòng; các dòng có `ris_type` chứa `rời rạc`/`1-bit`/`2-bit` gồm P05, P08, P12, P13, P33; `hardware="Có"` toàn bảng gồm 15 dòng (9 prototype/đo RIS, 2 radar/ISAC, 4 testbed/FPGA OFDM); `open_source` khác "không nêu" chỉ có P47. Các đếm này dựa trên abstract.

## 2. Bài của tôi khác gì?

| Tiêu chí | Nhóm RIS-ISAC tối ưu [P22–P45] | OFDM-ISAC/FPGA [P21, P47–P50] | Pha rời rạc [P33] | Đề tài mức A này |
| --- | --- | --- | --- | --- |
| Waveform | Đa số không nêu OFDM; [P22] dùng OFDM pulse cho sensing | OFDM (trừ [P50] FMCW) | Constant-modulus, không OFDM | **OFDM-ISAC** mô phỏng số |
| RIS | Thụ động/chủ động, chủ yếu pha liên tục | Không có RIS | RIS pha rời rạc (mô phỏng) | **RIS mô phỏng 8×8, pha rời rạc 1–2 bit** |
| Thuật toán | AO/SDR/MM/SCA... độ phức tạp cao | Xử lý FFT/beamformer/radar | AO + hai sơ đồ pha rời rạc | **Chọn pha rời rạc thân thiện FPGA** (coordinate descent/codebook, không nghịch đảo ma trận) |
| Hiện thực | Không (mô phỏng/lý thuyết) | Có FPGA/testbed, không RIS | Không | **Arty A7-100 (`xc7a100t`)**: RTL, tổng hợp/place/route, tài nguyên LUT/FF/DSP/BRAM |
| Độ trễ | Không đo | Không cycle counter cho RIS | Không | **cycle_counter** cho vòng đo–tính–cập nhật cấu hình |
| Fixed-point/DT | Không | Không bit-exact | Không | **Fixed-point + DT Python bit-exact với RTL** (`mismatch_rate == 0`) |
| Mã nguồn/log | Không nêu | Chỉ [P47] mở | Không nêu | **Công bố mã nguồn + seed + log T1.4 có hash commit** |

## 3. RQ và đóng góp được chốt (xem `docs/adr/ADR-002-rq-contributions.md`)

- **RQ1:** chiến lược chọn pha RIS rời rạc N phần tử nào đạt đánh đổi rate–CRB/RMSE tốt nhất (mô phỏng Python) so với baseline? → lấp G-1, kiểm chứng bằng Pareto T4.16–T4.19.
- **RQ2:** bit-width fixed-point tối thiểu cho ước lượng kênh, range–Doppler và chọn pha RIS để suy giảm dưới ngưỡng chốt tại T5.5? → lấp G-3, kiểm chứng bảng bit-width T5.4–T5.5.
- **RQ3:** độ trễ xử lý vòng đo–tính–cập nhật cấu hình RIS trên FPGA (cycle counter, không gồm switching) là bao nhiêu và giới hạn tốc độ mục tiêu ra sao? → lấp G-2, kiểm chứng T6.15–T6.16/E8.
- **RQ4:** DT Python khớp RTL đến mức nào (bit-exact khối số học, sai số dB chuỗi đầy đủ)? → lấp G-3/G-4, kiểm chứng T7.1–T7.4.

**C1–C3** giữ đúng phạm vi mức A như `PLAN.md` mục 0.3: thuật toán chọn pha rời rạc độ phức tạp thấp; kiến trúc FPGA Arty A7-100 báo cáo tài nguyên/tần số/độ trễ/công suất ước lượng; digital twin Python bit-exact + mã nguồn/dữ liệu/log.

## 4. Giới hạn phải nêu (L1–L4) và việc chưa làm được

- **L1:** không có đo RF; mọi kết quả là mô phỏng Python/RTL và đo số trên board.
- **L2:** RIS là mô hình toán (8×8, 1–2 bit, tham số sai số giả định), không phải RIS vật lý (D2 hoãn).
- **L3:** không có ADC/DAC thực; "real-time" chỉ áp dụng cho xử lý số trên board.
- **L4:** độ trễ không gồm chuyển trạng thái RIS; công suất chỉ là ước lượng Vivado, không đo.
- **Chưa có người duyệt positioning:** cần thầy hướng dẫn/đồng nghiệp xem qua để đủ tiêu chí G2; hiện giữ trạng thái chờ, không đánh dấu đạt G2.
- **Chưa đọc toàn văn 30–40 bài:** T2.3 mới đạt mức metadata + abstract; cần bổ sung trước khi gửi bài (không chặn việc lập kế hoạch RQ/đóng góp, nhưng phải nêu rõ).
