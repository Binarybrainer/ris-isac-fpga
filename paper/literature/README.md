# Tài liệu khảo sát (T2.1–T2.6)

Ngày chụp dữ liệu: **2026-12-24**. Mọi nội dung dựa trên **metadata + abstract** của 50 bài đã xác minh DOI; chưa đọc toàn văn (xem cảnh báo trong `reading_notes.md`).

| Tệp | Task | Nội dung |
| --- | --- | --- |
| `references_verified.json` | T2.1/T2.2 | Snapshot metadata OpenAlex (tiêu đề, tác giả, năm, venue, DOI, abstract, OpenAlex ID) + kết quả xác minh Crossref/arXiv |
| `matrix.csv` | T2.1 | Bảng phân loại 50 bài: loại, mô hình kênh, loại RIS, waveform, thuật toán, metric, phần cứng, mã nguồn |
| `verified_titles.md` | T2.2 | Danh sách 50 tiêu đề đã xác minh, chia 5 nhóm, kèm DOI và nguồn xác minh |
| `reading_notes.md` | T2.3 | Ghi chú 50 bài (giả thiết, ý chính, hạn chế, khoảng trống) từ abstract |
| `related_work_draft.md` | T2.4 | Bản nháp related work 3–5 trang (2730 từ, có bảng cuối "Bài của tôi khác gì?") |
| `positioning.md` | T2.5 | Trang định vị, bảng "bài của tôi khác gì", khoảng trống có số đếm |
| `docs/adr/ADR-002-rq-contributions.md` | T2.6 | Chốt RQ1–RQ4, C1–C3, giới hạn L1–L4 |

## Nguồn và cách xác minh

- **Metadata ban đầu:** OpenAlex Works API (`https://api.openalex.org/works`), chọn từ truy vấn RIS/ISAC/OFDM/FPGA/prototype.
- **Xác minh độc lập:** Crossref REST API `https://api.crossref.org/works/{doi}` cho 49 DOI (tiêu đề similarity = 1.0; năm trùng 39/49, lệch đúng 1 năm ở 10/49 giữa online-first và số phát hành; venue trùng nguyên văn 43/49, 6/49 khác chuẩn hóa); arXiv API `https://export.arxiv.org/api/query?id_list=1905.05130` cho 1 preprint (tiêu đề khớp).
- Không dùng trích dẫn ngoài danh sách đã xác minh; không chép công thức không có trong abstract.

## Việc còn thiếu trước khi gửi bài

1. Đọc toàn văn 30–40 bài để xác nhận công thức, giả thiết và hạn chế chi tiết (T2.3 hiện ở mức abstract).
2. Người duyệt (thầy hướng dẫn/đồng nghiệp) xem `positioning.md` để đủ tiêu chí G2.
3. Khi bổ sung bài mới: chạy lại xác minh DOI, thêm dòng vào `references_verified.json`/`matrix.csv`/`verified_titles.md`/`reading_notes.md`, cập nhật số đếm trong `positioning.md`.
