# ADR-003 — Quyết định phạm vi T5.3 (FFT) và ngưỡng RQ2 (T5.4)

- **Ngày:** 2026-12-27
- **Người đề xuất:** `cto-architect` (ghi lại bởi PM-scribe)
- **Trạng thái:** Chấp nhận (người dùng quyết định 2026-12-27)

> Đây là quyết định về phạm vi và tiêu chí, KHÔNG phải kết quả đo. Chưa có số liệu mới nào được tạo ra.

## Bối cảnh

- T5.3: cần chốt FFT có nằm trong phạm vi mô hình fixed-point hay không (PLAN dòng ~242 đề cập FFT trong phạm vi).
- T5.4: ngưỡng RQ2 gồm "dưới 0,5 dB SNR" và "dưới 5% RMSE"; PLAN ghi đây là "ví dụ" (dòng 42), chưa quy định AND hay OR.

## Quyết định

1. T5.3: FFT NẰM TRONG phạm vi fixed-point. Phải quét bit-width cho FFT; T6.5 (FFT) dựa trên kết quả quét này.
2. T5.4: ngưỡng RQ2 dùng AND: cả "dưới 0,5 dB SNR" VÀ "dưới 5% RMSE" phải đạt. Đây là lựa chọn của người dùng, không phải điều PLAN quy định; AND giống tiêu chí chặt của G9.

## Lựa chọn đã cân nhắc

- T5.3: loại FFT khỏi phạm vi (giảm khối lượng nhưng T6.5 thiếu cơ sở bit-width) - không chọn.
- T5.4: OR (đạt một trong hai) - lỏng hơn, không chọn.

## Hệ quả

- Khối lượng T5.4 tăng: thêm quét bit-width FFT bên cạnh SQNR/BER/RMSE.
- Tiêu chí RQ2 chặt hơn; có thể cần nhiều bit hơn, ảnh hưởng tài nguyên `xc7a100t`.
- T5.3/T5.4 vẫn theo trạng thái thật trên BOARD; chưa đánh Xong.
- PLAN.md không bị sửa; việc đưa các quyết định này vào PLAN cần người dùng chốt riêng.
