# ADR-002 — Chốt RQ và đóng góp sau khảo sát tài liệu (T2.6)

- **Ngày:** 2026-12-24
- **Người đề xuất:** `cto-architect`
- **Trạng thái:** Đã chốt (trong phạm vi mức A)
- **Liên quan:** T2.5 (`paper/literature/positioning.md`), T2.6, `PLAN.md` mục 0.2–0.3, G2

## Bối cảnh

Khảo sát 50 bài (metadata + abstract, DOI đã xác minh; xem `paper/literature/`) cho thấy bốn khoảng trống:

- **G-1:** thiếu đồng thời ràng buộc pha RIS rời rạc 1–2 bit và chuỗi OFDM-ISAC; [P33] là bài duy nhất nêu pha rời rạc cho RIS-ISAC nhưng chỉ mô phỏng, không OFDM.
- **G-2:** không bài RIS-ISAC nào báo cáo hiện thực FPGA, tài nguyên và độ trễ vòng cập nhật bằng cycle counter; các bài FPGA [P48–P50] không có RIS.
- **G-3:** không bài nào báo cáo bảng bit-width fixed-point kèm đối chiếu bit-exact Python–RTL cho khối RIS/OFDM-ISAC.
- **G-4:** chỉ OpenISAC [P47] nêu mã nguồn mở nhưng không có RIS/FPGA; thiếu dữ liệu tái lập cho RIS-ISAC.

Các khoảng trống này khớp với phạm vi mức A đã chọn (Arty A7-100, không RF, RIS mô hình), nên không cần mở rộng sang mức B/C.

## Quyết định

### RQ chốt (giữ nguyên phạm vi mục 0.2, làm rõ phát biểu)

- **RQ1 (thuật toán, lấp G-1):** Với RIS mô phỏng N phần tử, pha rời rạc 1–2 bit, chiến lược chọn cấu hình nào đạt đánh đổi tốt nhất giữa tốc độ truyền thông (spectral efficiency/rate) và độ chính xác cảm biến (CRB hoặc RMSE của range, angle, Doppler) trên chuỗi OFDM-ISAC, so với baseline (pha ngẫu nhiên, căn pha, codebook), với độ phức tạp thân thiện FPGA?
- **RQ2 (fixed-point, lấp G-3):** Cần bao nhiêu bit fixed-point cho ước lượng kênh, range–Doppler và chọn pha RIS để suy giảm hiệu năng dưới ngưỡng chốt tại T5.5 (ví dụ dưới 0,5 dB SNR hoặc dưới 5% RMSE), và ngưỡng đó được kiểm chứng bằng SQNR/BER/RMSE?
- **RQ3 (độ trễ FPGA, lấp G-2):** Độ trễ xử lý vòng "đo, tính, cập nhật cấu hình RIS" trên FPGA đo bằng `cycle_counter` (không gồm thời gian chuyển trạng thái RIS vật lý) là bao nhiêu chu kỳ/thời gian, và từ mô hình suy ra giới hạn tốc độ mục tiêu/người dùng đến mức nào?
- **RQ4 (digital twin, lấp G-3/G-4):** Digital twin Python khớp RTL đến mức nào: **bit-exact** cho khối số học (`mismatch_rate == 0`) và sai số dB cho chuỗi đầy đủ? Giới hạn kiểm chứng với phần cứng RIS thật được nêu rõ (không kiểm chứng trong mức A)?

### Đóng góp chốt (C1–C3)

- **C1:** Thuật toán chọn pha RIS rời rạc 1–2 bit độ phức tạp thấp, thân thiện FPGA (coordinate descent/codebook, không cần nghịch đảo ma trận), đánh giá Pareto rate–CRB/RMSE so với baseline (T4.15–T4.19).
- **C2:** Kiến trúc FPGA pipeline cho OFDM-ISAC có RIS mô phỏng trên Arty A7-100 (`xc7a100tcsg324-1`), báo cáo tài nguyên LUT/FF/DSP/BRAM và tần số từ Vivado, độ trễ `cycle_counter`; công suất chỉ ước lượng Vivado, không đo (T5–T6).
- **C3:** Digital twin Python bit-exact với RTL, công bố mã nguồn, seed cố định, golden vectors, log thí nghiệm T1.4 có hash commit và dữ liệu mô phỏng/đo số trên FPGA (T7, T9, T11).

### Giới hạn bắt buộc giữ (L1–L4, D1–D3)

- D1 Arty A7-100 (`xc7a100t`), D2 hoãn RIS vật lý (giai đoạn 8/H1–H10 ngoài phạm vi), D3 Icarus Verilog 12.0.
- L1 không RF; L2 RIS là mô hình; L3 không ADC/DAC thực, "real-time" chỉ cho xử lý số trên board; L4 độ trễ không gồm switching RIS, công suất chỉ là ước lượng Vivado.

## Phương án bị loại

- **Mở rộng sang active RIS/bảo mật/MEC/học sâu** (theo [P34–P45]): loại vì tăng độ phức tạp thuật toán/phần cứng và vượt thời gian mức A, không cần để lấp G-1–G-4.
- **Đổi sang pha liên tục cho đơn giản:** loại vì trùng khoảng trống đã có nhiều bài (G-1) và không tận dụng được lợi thế của điều khiển shift register/FPGA.
- **Mua SDR/RIS vật lý để đo RF:** loại theo D2 và mức A (L1, L4); giữ ngân sách hiện có (`docs/BUDGET.md`).

## Đánh đổi & rủi ro

- **Được:** RQ gắn trực tiếp với 4 khoảng trống có số đếm từ ma trận; phạm vi vẫn mức A; tiêu chí kiểm chứng rõ (T4–T9).
- **Mất:** không có kết quả RF/RIS thật nên không thể khẳng định mô hình khớp phần cứng thật; không so sánh trực tiếp với prototype đo.
- **Rủi ro:** nếu T5.5 chốt ngưỡng bit-width quá chặt có thể không đạt trên Arty A7-100; giảm thiểu bằng quét bit-width T5.4 trước khi chốt T5.5. Chất lượng khảo sát tài liệu hiện dựa trên abstract; cần đọc toàn văn 30–40 bài trước khi gửi bài (R-004 vẫn mở).

## Hệ quả & việc tiếp theo

- Cập nhật `PLAN.md` mục 0.2–0.3 bằng ghi chú trỏ về ADR này (không đổi phạm vi).
- T2.1–T2.6 cần QA và (với G2) người duyệt positioning; chưa tự đóng G2.
- Các task T3.1+ kế thừa đúng RQ/C/L1–L4 này; mọi thay đổi RQ sau này phải có ADR mới.
