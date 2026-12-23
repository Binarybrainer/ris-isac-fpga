# Quy ước tái lập: seed, thí nghiệm, hình (T1.4–T1.5)

Tài liệu ràng buộc cho mọi mô phỏng, thí nghiệm và hình trong đề tài (mức A).

## 1. Seed ngẫu nhiên cố định

- Seed gốc: `MASTER_SEED = 20261224` trong `sim/repro.py`.
- Mỗi mục đích dùng một nhãn ổn định (ví dụ `"T4.4/rd_map"`, `"T4.2/channel"`); seed con được sinh bằng `derive_seed(label)` (SHA-256 của `seed:label`, 32 bit).
- Tạo bộ sinh bằng `make_rng(label)` (`numpy.random.Generator`). Không dùng `random`/`np.random` toàn cục; không phụ thuộc thứ tự gọi giữa các test.
- Script nhận `--seed` (mặc định `MASTER_SEED`) và ghi seed vào nhật ký thí nghiệm `docs/EXPERIMENT_LOG.md`.
- Không đổi seed của thí nghiệm đã công bố; nếu cần seed mới, ghi rõ lý do và phiên bản.

## 2. Hình vẽ

- Mọi hình trong báo cáo phải sinh bằng script trong repo, không chỉnh tay; script ghi hình vào `figures/` (PDF vector + PNG) và sidecar `.json` có `task`, `seed`, `script`.
- Dùng `sim/plotting.py`: `new_figure()`, `save_figure(fig, "<mã_hình>", metadata={...})`. Hàm đặt metadata PDF cố định (không ngày giờ) để hai lần chạy cho cùng byte; backend `Agg` an toàn cho CI.
- Tên tệp hình dùng mã task/hình, không dấu, không khoảng trắng (ví dụ `T4_29_pareto_rate_crb.pdf`). Trục có đơn vị; có chú giải.
- Hình phải có bảng/hình tương ứng trong `PLAN.md` Phụ lục D; hình chưa có số liệu thì chưa vẽ "giả".

## 3. Nhật ký thí nghiệm

- Ghi vào `docs/EXPERIMENT_LOG.md` theo mẫu: `ID`, `Ngày`, `Task`, `Cấu hình`, `Commit`, `Kết quả`, `Bằng chứng / tái lập`; chi tiết ở mục "Chi tiết".
- Mỗi dòng có hash commit bắt đầu ô `Commit`; ID dạng `EXP-<task>-<số>` không trùng.
- Kiểm tra: `.venv/bin/python scripts/validate_experiment_log.py docs/EXPERIMENT_LOG.md` và test `tests/test_T1_4_experiment_log.py` (nằm trong `pytest`).
- Kết quả thô (log, XML, báo cáo Vivado) để trong `reports/` (gitignore); lệnh tái lập ghi kèm trong log/handoff.
