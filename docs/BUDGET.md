# Ngân sách và danh sách mua sắm (T1.6)

Ngày lập: 2026-12-24. Phạm vi: mức A (D1 Arty A7-100, D2 hoãn RIS vật lý, không mua SDR/anten/RIS thật). Đơn vị tiền: **chưa chốt** — bảng dùng ô `[Cần khảo giá]` thay vì bịa giá; khi có báo giá thực, điền cột đơn giá/thành tiền và cập nhật ngày.

## Danh sách hạng mục

| # | Hạng mục | SL | Trạng thái thực tế (2026-12-24) | Đơn giá | Thành tiền | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Board Digilent Arty A7-100 (`xc7a100tcsg324-1`) | 1 | **Đã có** — nhận qua JTAG `xc7a100t_0`, `PART=xc7a100t`, `IDCODE=0x13631093` (`reports/jtag_probe.log`) | `[Cần khảo giá]` | — | D1 đã chốt; không cần mua thêm nếu board hiện tại thuộc đề tài |
| 2 | Cáp USB (FT2232H trên board, `lsusb` thấy `0403:6010`) | 1 | **Đã có** — board đã kết nối được qua JTAG | `[Cần khảo giá]` | — | Dùng cho JTAG/UART; UART thô cần quyền `dialout` (xem `docs/TOOLCHAIN.md`) |
| 3 | Nguồn cho board (12 V DC hoặc cấp qua USB) | 1 | `[Cần xác nhận]` đang dùng nguồn nào | `[Cần khảo giá]` | — | Kiểm tra nhãn nguồn/đèn LED thực tế trước khi ghi nhận; không mua nếu đã có nguồn phù hợp |
| 4 | Logic analyzer (mức tối thiểu cho T9.11–T9.12) | 1 | **Chưa có** — `lsusb` không thấy thiết bị logic analyzer | `[Cần khảo giá]` | — | Cần cho đo timing shift register; có thể mượn phòng lab trước khi mua (rủi ro R-003) |
| 5 | RIS vật lý | 0 | Không mua | 0 | 0 | D2 đã hoãn; giai đoạn 8 tùy chọn, xem lại sau G6 |
| 6 | SDR (USRP/LimeSDR/Pluto...) | 0 | Không mua | 0 | 0 | Mức A không có RF; mức B mới xét |
| 7 | Anten, mục tiêu phản xạ, buồng hấp thụ | 0 | Không mua | 0 | 0 | Không có đo RF trong mức A |

## Tổng hợp

- **Đã xác nhận có:** hạng mục 1–2 (board + cáp USB hoạt động qua JTAG).
- **Chưa chốt:** hạng mục 3 (nguồn thực tế) và 4 (logic analyzer chưa có; có thể mượn).
- **Tổng tiền mua sắm bắt buộc cho mức A:** phụ thuộc giá logic analyzer nếu không mượn được; mọi ô giá để `[Cần khảo giá]` cho tới khi có báo giá thật. Không ghi số tiền ước đoán không nguồn.
- **Không mua:** RIS vật lý, SDR, anten/buồng RF (đúng phạm vi mức A/D2).

## Việc theo dõi

- [ ] Người dùng xác nhận board hiện tại và nguồn đang dùng thuộc đề tài (T1.6).
- [ ] Khảo giá/mượn logic analyzer trước T9.11 (R-003).
- [ ] Thêm quyền `dialout` hoặc udev rule cho user để mở UART `/dev/ttyUSB1` trước T9.1.
- [ ] Khi có báo giá, điền đơn giá, thành tiền, ngày khảo giá và người cung cấp vào bảng trên.
