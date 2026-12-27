# Ngưỡng kiểm thử nội bộ (THRESHOLDS)

**Quyết định ngày 2026-12-27:** các ngưỡng thống kê KHÔNG đưa vào PLAN.md. Lý do: ngưỡng thống kê không phải tiêu chí cổng. Chỉ tiêu chí cổng (T4.19 90%, G9, H1–H10) nằm ở PLAN.

Tài liệu này ghi các ngưỡng dưới nhãn **"ngưỡng kiểm thử nội bộ, không phải tuyên bố khoa học"**.

## Ngưỡng HẬU NGHIỆM (chọn/đổi sau khi thấy kết quả) — đừng nhầm là đặt trước
- T4.10: hệ số 0,5 và 1,1 (RMSE/√CRB) — estimator đổi sau khi thấy bias.
- T4.14: sinc²(π/2^b) + grid_loss_bound_db − 4·SE — kênh LoS chọn sau khi thấy random-phase vi phạm.
- T4.23: xấp xỉ 6,02b+1,76 với |lệch| ≤ 2 dB ở b≤4 (thực đo −0,53 dB ở b=4).

## Bảng ngưỡng

| Task | Test/file | Ngưỡng | Nguồn/căn cứ | Trạng thái |
|---|---|---|---|---|
| T4.5/T4.6 | góc | 0,5 bin | không có nguồn | quy ước thống kê |
| T4.5/T4.6 | dung sai số học | 1e-12, 1e-9 | không có nguồn | quy ước thống kê |
| T4.5/T4.6 | số lần lặp / seed | 300 lần, seed 11 | không có nguồn | quy ước thống kê |
| T4.10 | RMSE/√CRB | hệ số 0,5 và 1,1 | estimator đổi sau khi thấy bias | hậu nghiệm |
| T4.10 | RMSE/√CRB ở SNR ≥ 15 dB | hệ số 2 | lấy từ H8 (H8 là [Giả định]) | [Giả định] |
| T4.12 | thống kê | 4·SE; 5σ | không có nguồn | quy ước thống kê |
| T4.13 | thống kê | 4·SE; 0,01 dB | không có nguồn | quy ước thống kê |
| T4.14 | kênh LoS | sinc²(π/2^b) + grid_loss_bound_db − 4·SE | LoS chọn sau khi thấy random-phase vi phạm | hậu nghiệm |
| T4.14 | kênh random-phase | vi phạm ở os=2,4 | quan sát thực nghiệm | hậu nghiệm |
| T4.20 | sai số | 2% | PM chốt, không có nguồn | đặt trước chưa có bằng chứng |
| T4.20 | tổ hợp | 3% | không có nguồn | quy ước thống kê |
| T4.20 | so khớp tay | 1e-12 | không có nguồn | quy ước thống kê |
| T4.21 | thứ tự coupling | 1e-3 | không có nguồn | quy ước thống kê |
| T4.22 | so với suy hao UMi LOS | 1 dB | chưa xác minh | chưa xác minh đặt trước |
| T4.23 | sine | ≤ 0,1 dB | không có nguồn | quy ước thống kê |
| T4.23 | Gauss | ≤ 0,5 dB | không có nguồn | quy ước thống kê |
| T4.23 | xấp xỉ 6,02b+1,76 | \|lệch\| ≤ 2 dB ở b≤4 (đo −0,53 dB ở b=4) | thấy kết quả trước | hậu nghiệm |
| T4.23 | drift/phase noise | 15% | không có nguồn | [Giả định] |
| T4.23 | số học | 1e-12 | không có nguồn | quy ước thống kê |
| T4.25 | mức | −3 dB và −0,1 dB | không có nguồn, lỏng | quy ước thống kê |
| T4.25 | MSE LS | 5% | không có nguồn | [Giả định] |
| T7.3 | đỉnh AGC | 1 LSB | không có nguồn | [Giả định] |
