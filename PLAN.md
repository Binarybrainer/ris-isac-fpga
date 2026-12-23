# Kế hoạch chi tiết: Testbed ISAC hỗ trợ RIS trên FPGA, kết hợp Digital Twin bằng Python

Tài liệu chia công trình thành các giai đoạn, mỗi giai đoạn gồm việc cụ thể (mã T x.y), đầu ra và tiêu chí hoàn thành. Làm tuần tự; chỉ sang giai đoạn sau khi đạt tiêu chí giai đoạn trước.

Lưu ý: tên bài báo, linh kiện, công cụ và số liệu tham khảo là gợi ý từ kiến thức chung, cần tự kiểm tra trước khi dùng. Chỗ đánh dấu **[Giả định]** là chưa được xác nhận, cần người dùng chốt.

Trạng thái (2026-12-23): đã có báo cáo LaTeX lý thuyết RIS (chương 1–8, `chapters/`: mô hình SISO/MISO, tối ưu pha, lượng tử hóa pha). Chưa có mã mô phỏng, RTL. Board: **Digilent Arty A7-100 (XC7A100T)** (D1).

* **Định nghĩa hoàn thành (DoD) chung:** có đầu ra trong repo (file, commit), có test hoặc tiêu chí kiểm tra đạt, có dòng trong nhật ký thí nghiệm (T1.4), và hình (nếu có) sinh bằng script.
* Trạng thái mỗi việc: chưa bắt đầu / đang làm / xong / bị chặn. Ghi người phụ trách khi bắt đầu.

### Cổng quyết định và mốc kiểm tra

| ID | Nội dung | Hạn (tuần) | Điều kiện đi tiếp |
| --- | --- | --- | --- |
| D1 | Chọn board (T6.1) | 4 | **Đã chốt: Digilent Arty A7-100 (XC7A100T)** (2026-12-23) |
| D2 | Có làm RIS vật lý không (T8.1) | 4 | **Đã quyết: hoãn**, không làm trong phạm vi hiện tại. Xét lại sau G6 (xem G7) |
| D3 | Chọn trình mô phỏng RTL (T1.3) | 2 | **Đã chốt: Icarus Verilog 12.0** (2026-12-24; ADR-001). Verilator 5.020 chỉ giữ tùy chọn (lint/tăng tốc), không phải runner chính thức |
| G1 | Hết giai đoạn 1 | 2 | Clone repo chạy được `pytest` |
| G2 | Hết giai đoạn 2 | 8 | Bảng 40+ bài và trang positioning được xem |
| G3 | Hết giai đoạn 3 | 12 | Tài liệu mô hình 4–6 trang đối chiếu được với T3.7 |
| G4 | Bài báo thứ nhất | 32 | Bài hội nghị hoặc letter dựa trên mô phỏng và mô hình fixed-point (RTL chưa xong ở mốc này; kết quả FPGA dành cho bài sau G8) |
| G5 | Hết giai đoạn 5 | 36 | Bảng bit-width đạt ngưỡng mục 0.2 |
| G6 | RTL bit-exact | 50 | Mismatch rate = 0 (T7.2) |
| G7 | RIS vật lý (tùy chọn, giai đoạn 8) | — | Chỉ xét sau G6, nếu D2 được mở lại. Không chặn tiến độ chính |
| G8 | Dữ liệu mô phỏng và FPGA đủ | 62 | E1–E10 (bản mô phỏng và FPGA) có khoảng tin cậy |
| G9 | Chuyển sang kiểm chứng phần cứng (tùy chọn) | sau G8 | Đạt toàn bộ tiêu chí định lượng ở mục "Cổng G9" (Giai đoạn kiểm chứng phần cứng). Không đạt thì dừng ở mức A, không chặn bài báo |

## 0. Chốt đề tài và phạm vi (làm trước hết)

### 0.1 Đề tài đề xuất

Tên làm việc: "Real-time RIS-assisted OFDM ISAC on FPGA: a hardware-aware algorithm and a bit-exact Python digital twin".

Ý tưởng một câu: thiết kế thuật toán chọn pha RIS rời rạc (1–2 bit) để cân bằng truyền thông và cảm biến, lượng tử hóa và hiện thực nó trên FPGA (Arty A7-100) với độ trễ đo bằng bộ đếm chu kỳ, và chứng minh bằng một digital twin Python khớp từng bit với RTL.

### 0.2 Câu hỏi nghiên cứu (RQ)

> **Đã chốt tại T2.6 (ADR-002, 2026-12-24):** giữ 4 RQ dưới đây; RQ1 gắn với RIS pha rời rạc 1–2 bit + chuỗi OFDM-ISAC, RQ2 ngưỡng bit-width cụ thể chốt tại T5.5, RQ3 đo bằng `cycle_counter` trên FPGA (không gồm switching RIS), RQ4 yêu cầu bit-exact `mismatch_rate == 0` cho khối số học. Chi tiết và ánh xạ khoảng trống: `docs/adr/ADR-002-rq-contributions.md`.

* RQ1: Với RIS pha rời rạc N phần tử, chiến lược chọn cấu hình nào đạt đánh đổi tốt nhất giữa tốc độ truyền thông (rate) và độ chính xác cảm biến (CRB hoặc RMSE của range, angle, Doppler)?
* RQ2: Bao nhiêu bit fixed-point là đủ cho chuỗi xử lý (ước lượng kênh, range-Doppler, chọn pha RIS) mà suy giảm hiệu năng dưới ngưỡng cho trước (ví dụ dưới 0,5 dB SNR hoặc dưới 5% RMSE)?
* RQ3: Độ trễ xử lý vòng "đo, tính, cập nhật cấu hình RIS" trên FPGA (đo bằng bộ đếm chu kỳ, không gồm chuyển trạng thái RIS thật) là bao nhiêu, và nó giới hạn tốc độ di chuyển của mục tiêu hoặc người dùng đến mức nào (ước lượng từ mô hình)?
* RQ4: Digital twin khớp với RTL và với mô phỏng Python đến mức nào (bit-exact cho khối số học, sai số dB cho chuỗi đầy đủ)? Mô hình RIS khớp với phần cứng thật đến đâu là giới hạn, không kiểm chứng trong phạm vi này.

### 0.3 Đóng góp dự kiến (contributions)

> **Đã chốt tại T2.6 (ADR-002):** C1–C3 giữ đúng phạm vi mức A; tiêu chí kiểm chứng và giới hạn L1–L4 ghi trong `docs/adr/ADR-002-rq-contributions.md`.

* C1: Thuật toán chọn pha RIS rời rạc có độ phức tạp thấp, thân thiện với FPGA (ví dụ tìm kiếm theo codebook hoặc coordinate descent từng phần tử, không cần nghịch đảo ma trận).
* C2: Kiến trúc FPGA pipeline cho OFDM-ISAC có RIS mô phỏng, trên Arty A7-100. Báo cáo tài nguyên (LUT, FF, DSP, BRAM) và tần số từ Vivado, độ trễ đo bằng bộ đếm chu kỳ. Công suất ước lượng từ Vivado, không đo thực.
* C3: Digital twin Python bit-exact với RTL, công bố mã nguồn và bộ dữ liệu mô phỏng cùng số liệu đo trên FPGA.

### 0.4 Ba mức phạm vi (đã chọn mức A)

| Mức | Nội dung | Phần cứng cần | Khả năng ra bài báo |
| --- | --- | --- | --- |
| A (mục tiêu) | Mô phỏng Python + RTL mô phỏng + hiện thực trên Arty A7-100 (không RF) | PC, Arty A7-100 | Hội nghị hoặc letter về thuật toán và kiến trúc |
| B (mở rộng) | A + SDR ngoài nối PC (USRP, LimeSDR) và RIS vật lý hoặc RIS giả lập; kiểm chứng theo H1–H10 sau cổng G9 | Thêm SDR, RIS 8×8 | Bài tạp chí hoặc hội nghị mạnh |
| C (không trong phạm vi) | B + đo over-the-air nhiều kịch bản, có mục tiêu chuyển động | Thêm anten, mục tiêu phản xạ, không gian đo | Bài tạp chí mạnh |

Mức B chỉ xét khi mức A xong và còn thời gian. Khi trượt tiến độ, cắt phạm vi về đúng mức A (bỏ mọi phần mở rộng và tùy chọn).

### 0.5 Tham số hệ thống ban đầu [Giả định: chốt ở T3.1–T3.2]

Lưu ý: khoảng cách subcarrier phải nhất quán với băng thông và số subcarrier (Δf ≈ B/K); các cặp 15/30 kHz với 256/1024 subcarrier không cho 20–40 MHz, cần chọn lại một bộ nhất quán.

| Tham số | Giá trị khởi điểm | Lý do |
| --- | --- | --- |
| Tần số sóng mang (tham số mô hình) | 2,4 hoặc 5,8 GHz (ISM) | Chọn cho mô hình. Quy định phát xạ chỉ áp dụng khi có đo RF |
| Băng thông | 20–40 MHz | Phân giải khoảng cách 3,75–7,5 m. Khớp SDR AD9361 nếu sau này có đo RF |
| Số subcarrier | 256 hoặc 1024 | FFT 2^n dễ làm trên FPGA |
| Khoảng cách subcarrier | 15 kHz hoặc 30 kHz (hoặc theo băng thông/N) | Giữ chu kỳ ký hiệu hợp lý cho Doppler |
| Số ký hiệu OFDM mỗi khung | 64–128 | Đủ phân giải Doppler |
| RIS (mô phỏng) | 8×8 = 64 phần tử, 1 bit (mở rộng 2 bit) | 64 bit điều khiển qua shift register. Đủ thấy hiệu ứng beamforming |
| Anten (mô hình) | 1 Tx, 1–2 Rx (mức đầu), sau đó mở rộng | Giữ độ phức tạp thấp |

## Định hướng và giới hạn (nguồn chính; các mục khác chỉ tham chiếu về đây)

* **Mức mục tiêu:** mức A (mục 0.4): mô phỏng Python, RTL, hiện thực và đo trên Arty A7-100, không có RF thực.
* **RIS:** chỉ là mô hình (bảng pha và biên độ lượng tử hóa, tham số sai số giả định) nạp vào Python và FPGA. RIS vật lý là giai đoạn 8, tùy chọn (D2 đã hoãn, xét lại sau G6; cổng G7).
* **Độ trễ (RQ3):** đo bằng bộ đếm chu kỳ, chỉ gồm xử lý số trên board, không gồm thời gian chuyển trạng thái của RIS thật.
* **Đối chiếu (RQ4):** digital twin so với RTL (bit-exact) và với mô phỏng Python; không có đo RF.
* **Thí nghiệm E1–E10:** mô phỏng và đo trên FPGA (giai đoạn 9). Thí nghiệm RF thực thuộc phần tùy chọn.
* **Hai nhóm test:** (a) test chạy được **trước** khi có RIS và BS thật (Python, RTL, board, IQ giả lập): T4.20–T4.28 (mục 4.4) và T9.9–T9.15 (mục 9.4), nằm trên đường chính; (b) test chỉ chạy được **sau** khi có RIS và BS thật: H1–H10 (mục "Giai đoạn kiểm chứng phần cứng"), tùy chọn, chỉ làm khi qua cổng G9. Pass nhóm (a) không bảo đảm pass nhóm (b); nhóm (a) chỉ giảm rủi ro bằng cách đưa các hiện tượng phần cứng vào mô hình và chuẩn bị sẵn giao diện dữ liệu.
* **Giới hạn phải nêu trong bài báo (L1–L4):** L1 không có đo RF; L2 RIS là mô hình; L3 không có ADC/DAC thực, "real-time" chỉ áp dụng cho xử lý số trên board; L4 độ trễ không gồm chuyển trạng thái RIS, công suất chỉ là ước lượng Vivado. Nêu thêm băng thông và số phần tử đã dùng.

## Quy ước theo dõi

* Mỗi việc ghi kèm **[Ước lượng: X ngày; Phụ thuộc: ...]**: số ngày làm việc của một người, là ước lượng ban đầu, xác nhận lại sau 2 tuần đầu.
* Đệm: cộng 25% vào tổng mỗi giai đoạn.

## Việc tiếp theo (2 tuần tới)

* Tuần 1: T1.1, T1.2, T1.4, T2.1.
* Tuần 2: chốt D3, T1.3, T1.6, T1.5, bắt đầu T2.2.

Kiểm tra cuối 2 tuần: đạt G1; bảng tài liệu 10+ dòng; xác nhận Vivado hỗ trợ XC7A100T; bảng ngân sách đã gửi thầy hướng dẫn.

## Giai đoạn 1: Chuẩn bị môi trường và quản lý dự án (tuần 1–2)

* T1.1: Tạo repo Git (GitHub hoặc GitLab) với cấu trúc thư mục: **[Ước lượng: 1; Phụ thuộc: —]**
    * `sim/` mô phỏng Python (kênh, waveform, thuật toán, metric)
    * `fixedpoint/` mô hình fixed-point và so sánh
    * `rtl/` mã Verilog/SystemVerilog hoặc HLS
    * `tb/` testbench cocotb và vector kiểm thử
    * `fw/` phần mềm điều khiển (script Python trên PC qua UART hoặc Ethernet, và firmware MicroBlaze nếu có)
    * `hw/` cấu hình board (script Tcl Vivado, ràng buộc XDC)
    * `data/` dữ liệu mô phỏng và đo trên FPGA (kèm metadata)
    * `paper/` LaTeX và hình (đã có báo cáo lý thuyết)
    * `docs/` nhật ký thí nghiệm
* T1.2: Cài môi trường Python cố định phiên bản: `environment.yml` hoặc `requirements.txt` gồm numpy, scipy, matplotlib, pytorch (nếu dùng học máy), cvxpy, pytest, cocotb, fxpmath, pandas, h5py. **[Ước lượng: 1; Phụ thuộc: T1.1]**
* T1.3: Cài công cụ FPGA: Vivado (bản miễn phí; **[Giả định]** hỗ trợ XC7A100T, phải kiểm tra), Vitis HLS (nếu dùng HLS), trình mô phỏng RTL theo D3, GTKWave, cocotb. Chạy `test_cmul` với dữ liệu giả để xác nhận cocotb. Ghi phiên bản. **[Ước lượng: 3; Phụ thuộc: D3]**
* T1.4: Thiết lập nhật ký thí nghiệm: mỗi thí nghiệm có ID, ngày, cấu hình, hash commit, kết quả. Dùng file Markdown hoặc Jupyter. **[Ước lượng: 0,5; Phụ thuộc: T1.1]**
* T1.5: Thiết lập quy ước: mọi hình trong bài báo phải sinh từ script trong repo, có seed ngẫu nhiên cố định. **[Ước lượng: 0,5; Phụ thuộc: T1.2]**
* T1.6: Lập bảng ngân sách và danh sách mua sắm: board Arty A7-100 (**[Giả định]** chưa có sẵn, cần xác nhận), cáp USB, nguồn. Không mua RIS hay SDR. **[Ước lượng: 1; Phụ thuộc: —]**

Tiêu chí hoàn thành: clone repo về máy mới, chạy một lệnh `pytest` và một script demo, đều pass. Cổng G1.

## Giai đoạn 2: Khảo sát tài liệu (tuần 3–8)

* T2.1: Lập bảng so sánh (spreadsheet) với các cột: tên bài, năm, loại (lý thuyết, mô phỏng, prototype), mô hình kênh, loại RIS (pha liên tục hay rời rạc, passive hay active), waveform ISAC, thuật toán, metric, có phần cứng hay không, có mã nguồn hay không. **[Ước lượng: 2; Phụ thuộc: T1.4]**
* T2.2: Đọc theo nhóm. Danh sách gợi ý (hãy tìm đúng tiêu đề và xác minh trước khi trích dẫn): **[Ước lượng: 15; Phụ thuộc: T2.1]**
    * RIS cơ bản: Wu và Zhang (IRS joint active and passive beamforming, IEEE TWC 2019; Towards smart and reconfigurable environment, IEEE Commun. Mag. 2019); Di Renzo và cộng sự (Smart radio environments empowered by RIS: how it works, IEEE JSAC 2020).
    * ISAC cơ bản: Liu Fan và cộng sự (Joint radar and communication design, IEEE TCOM 2020; Integrated sensing and communications: toward dual-functional wireless networks for 6G and beyond, IEEE JSAC 2022); Sturm và Wiesbeck (Waveform design and signal processing aspects for fusion of wireless communications and radar sensing, Proc. IEEE 2011) cho radar OFDM.
    * RIS cộng ISAC: tìm các bài về "RIS-aided ISAC", "Cramér-Rao bound RIS sensing", "discrete phase shift RIS ISAC", "RIS target localization".
    * Prototype RIS: RFocus (NSDI 2020), các bài RIS prototyping and field trials (Dai và cộng sự, Pei và cộng sự), các testbed RIS mở trong IEEE Access, TVT, TWC.
    * FPGA cho SDR và radar: tìm "FPGA OFDM radar implementation", "RFSoC ISAC", "real-time channel estimation FPGA", "FPGA beamforming controller".
* T2.3: Với mỗi bài đọc kỹ (khoảng 30–40 bài), ghi lại: giả thiết, công thức chính, điểm hạn chế, "khoảng trống" mà bạn có thể lấp. **[Ước lượng: 15; Phụ thuộc: T2.2]**
* T2.4: Viết 3–5 trang "related work" nháp, chia theo chủ đề, kết thúc bằng bảng "bài của tôi khác gì". **[Ước lượng: 5; Phụ thuộc: T2.3]**
* T2.5: Xác định khoảng trống chính (ví dụ: nhiều bài chỉ mô phỏng, ít bài báo cáo độ trễ và tài nguyên FPGA khi RIS ISAC chạy thời gian thực; hầu hết giả định pha liên tục). **[Ước lượng: 2; Phụ thuộc: T2.3]**
* T2.6: Chốt lại RQ và contributions (mục 0.2 và 0.3) cho khớp với khoảng trống tìm thấy. **[Ước lượng: 1; Phụ thuộc: T2.5]**

Tiêu chí hoàn thành: bảng so sánh có tối thiểu 40 dòng, đoạn related work nháp, và một trang "positioning" được thầy hướng dẫn hoặc đồng nghiệp xem qua. Cổng G2.

## Giai đoạn 3: Mô hình hệ thống và phát biểu bài toán (tuần 9–12)

* T3.1: Định nghĩa hình học: vị trí Tx, Rx, RIS, người dùng, mục tiêu. Dùng tọa độ 3D, hệ trục rõ ràng. **[Ước lượng: 1; Phụ thuộc: T2.6]**
* T3.2: Viết mô hình tín hiệu truyền thông. Với subcarrier k, ký hiệu m, kênh hiệu dụng: **[Ước lượng: 2; Phụ thuộc: T3.1]**
    * h\_eff\[k\] = h\_d\[k\] + g\[k\]^T diag(φ) h\_t\[k\]
    * y\[k,m\] = h\_eff\[k\] x\[k,m\] + n\[k,m\]
    * φ\_n thuộc tập rời rạc {exp(j2πl/2^b), l=0..2^b−1} (có thể kèm hệ số suy hao biên độ giả định).
* T3.3: Viết mô hình tín hiệu cảm biến (radar). Phản xạ từ mục tiêu p có trễ τ\_p, Doppler f\_D,p, biên độ α\_p: **[Ước lượng: 2; Phụ thuộc: T3.2]**
    * r\[k,m\] = Σ\_p α\_p exp(−j2π k Δf τ\_p) exp(j2π m T\_s f\_D,p) x\[k,m\] + clutter + nhiễu
    * Tách đường trực tiếp (direct path) và đường qua RIS. Ghi rõ giả thiết quan trọng: RIS giúp tạo thêm đường NLoS tới mục tiêu hoặc giúp "nhìn" vật bị che.
* T3.4: Mô hình RIS: đáp ứng phức của mỗi trạng thái (biên độ, pha) theo mô hình lý tưởng hoặc có sai số giả định (ví dụ độ lệch pha ngẫu nhiên vài độ, suy hao biên độ). Các tham số được đặt thành biến để sau này nạp số đo nếu có. **[Ước lượng: 2; Phụ thuộc: T3.2]**
* T3.5: Định nghĩa metric: **[Ước lượng: 1; Phụ thuộc: T3.2]**
    * Truyền thông: SNR hiệu dụng, rate (bit/s/Hz), BER hoặc EVM.
    * Cảm biến: RMSE của range, velocity, góc; xác suất phát hiện P\_d tại P\_fa cố định; CRB lý thuyết.
    * Phần cứng (trên Arty A7-100): độ trễ (chu kỳ và µs theo tần số đặt), tần số xung nhịp (MHz), LUT/FF/DSP/BRAM, công suất ước lượng từ Vivado, thông lượng (khung/s).
* T3.6: Phát biểu bài toán tối ưu (ví dụ): chọn φ tối đa hóa rate với ràng buộc CRB(τ) nhỏ hơn ngưỡng, φ rời rạc. Ghi rõ biến, ràng buộc, độ khó (NP-hard do tính rời rạc). **[Ước lượng: 2; Phụ thuộc: T3.5]**
* T3.7: Suy ra tham chiếu lý thuyết cần có để kiểm chứng mô phỏng: **[Ước lượng: 2; Phụ thuộc: T3.6]**
* Mất mát lượng tử hóa pha so với pha liên tục: hệ số sinc²(π/2^b) (pha phân bố đều). Báo cáo (mục 1.4, `chapters/ch01.tex`) cho 1–4 bit: −3,92; −0,91; −0,22; −0,056 dB, dùng làm giá trị đối chiếu cho T4.8.
    * Phân giải khoảng cách c/(2B) cho radar đơn tĩnh, hoặc tương ứng trễ cho cấu hình song tĩnh.
    * Phân giải vận tốc λ/(2 M T\_s).
    * Giới hạn không mơ hồ: R\_max = c/(2Δf), v\_max = λ/(4T\_s).

* T3.8: Vẽ sơ đồ hệ thống (BS–RIS–UE–mục tiêu) và sơ đồ thang thời gian (mẫu, ký hiệu OFDM, chuyển trạng thái RIS, khung, coherence time). Vẽ bằng TikZ trong LaTeX, chú thích tiếng Việt. **[Ước lượng: 2; Phụ thuộc: T3.1]**
* T3.9: Lập danh sách hình lý thuyết và gán cho từng RQ: suy hao tích 1/(d₁²d₂²) theo vị trí RIS; ranh giới trường gần 2D²/λ; ambiguity function; đáp ứng phức của từng cell; ICI khi RIS đổi trạng thái giữa ký hiệu. **[Ước lượng: 1; Phụ thuộc: T3.7]**

Tiêu chí hoàn thành: tài liệu 4–6 trang (LaTeX) chứa mô hình và bài toán, các công thức đều đối chiếu được với lý thuyết cơ bản ở T3.7. Cổng G3.

## Giai đoạn 4: Xây mô phỏng Python (tuần 13–30, gồm mục 4.4)

Nguyên tắc: mỗi module là một file riêng, có test đơn vị, có docstring nêu đơn vị và quy ước kích thước mảng.

### 4.1 Các module cơ bản (tuần 13–16)

* T4.1: `waveform.py`: sinh OFDM (QAM mapping, IFFT, thêm CP) và giải điều chế. Test: không nhiễu, kênh lý tưởng cho BER = 0. **[Ước lượng: 2; Phụ thuộc: T1.2]**
* T4.2: `channel.py`: kênh đa đường (Rayleigh, Rician), mô hình LoS 3D theo hình học, suy hao đường truyền, kênh cascade Tx→RIS→Rx với vector chỉ hướng của mảng phẳng đều (UPA). Test: công suất trung bình đúng như công thức. **[Ước lượng: 3; Phụ thuộc: T4.1]**
* T4.3: `ris.py`: mô hình RIS với pha lý tưởng, pha lượng tử hóa b bit, và có biên độ phụ thuộc pha. Hàm `apply_ris(phi, g, h)`. **[Ước lượng: 2; Phụ thuộc: T4.2]**
* T4.4: `radar.py`: sinh tín hiệu echo từ danh sách mục tiêu (range, velocity, RCS); xử lý: chia từng phần tử theo ký hiệu truyền, IFFT theo subcarrier ra range, FFT theo ký hiệu ra Doppler, CFAR (CA-CFAR) để phát hiện. **[Ước lượng: 3; Phụ thuộc: T4.1]**
* T4.5: `estimation.py`: ước lượng kênh (LS, MMSE), ước lượng range, Doppler, góc (MUSIC hoặc FFT). **[Ước lượng: 3; Phụ thuộc: T4.4]**
* T4.6: `metrics.py`: BER, EVM, rate, RMSE, P\_d, CRB. **[Ước lượng: 1; Phụ thuộc: T4.5]**
Ví dụ tối giản cho xử lý range-Doppler kiểu OFDM-radar (kiểm tra bằng một mục tiêu duy nhất, chỉ số đỉnh phải khớp range và Doppler cài đặt):

```python
import numpy as np

def ofdm_radar_rd_map(rx, tx):
    """rx, tx: mảng phức dạng [M ký hiệu, K subcarrier] (miền tần số, đã bỏ CP)."""
    ratio = rx / tx                        # chia từng phần tử, bỏ ảnh hưởng dữ liệu
    rng = np.fft.ifft(ratio, axis=1)       # theo subcarrier -> range
    rd = np.fft.fftshift(np.fft.fft(rng, axis=0), axes=0)  # theo ký hiệu -> Doppler
    return np.abs(rd)
```

* T4.7: Viết test hồi quy: với seed cố định, so sánh kết quả với file tham chiếu đã lưu (golden). Dùng pytest. **[Ước lượng: 2; Phụ thuộc: T4.6]**

### 4.2 Kiểm chứng mô phỏng (tuần 17–18)

* T4.8: Kiểm tra mất mát lượng tử hóa: quét b = 1, 2, 3, ∞ và so với sinc²(π/2^b). **[Ước lượng: 1; Phụ thuộc: T4.3]**
* T4.9: Kiểm tra độ lợi của RIS: SNR tăng theo N² khi pha được căn chỉnh (với kênh LoS) và theo N khi pha ngẫu nhiên. **[Ước lượng: 1; Phụ thuộc: T4.3]**
* T4.10: Kiểm tra radar: RMSE range so với CRB theo SNR; đường RMSE phải chạm gần CRB ở SNR cao. **[Ước lượng: 2; Phụ thuộc: T4.5]**
* T4.11: Ghi lại các kiểm tra này thành "validation notebook", đưa vào phụ lục bài báo. **[Ước lượng: 1; Phụ thuộc: T4.8–T4.10]**

### 4.3 Thuật toán chọn pha RIS (tuần 19–24)

Thực hiện theo thứ tự từ đơn giản đến phức tạp, mỗi thuật toán đều có chi phí tính toán được đếm bằng số phép nhân và cộng.

* T4.12: Baseline 1: pha ngẫu nhiên. **[Ước lượng: 0,5; Phụ thuộc: T4.3]**
* T4.13: Baseline 2: căn pha liên tục (theo kênh biết trước) rồi lượng tử hóa vào tập rời rạc. **[Ước lượng: 1; Phụ thuộc: T4.12]**
* T4.14: Baseline 3: tìm kiếm codebook (DFT hoặc beam sweeping): thử từng beam trong codebook, chọn beam có SNR tốt nhất. **[Ước lượng: 2; Phụ thuộc: T4.13]**
* T4.15: Thuật toán đề xuất A: coordinate descent từng phần tử. Với mỗi phần tử n, thử 2^b trạng thái, giữ trạng thái cho công suất thu lớn nhất, lặp vài vòng. Độ phức tạp O(N·2^b·vòng) và không cần nghịch đảo ma trận. **[Ước lượng: 3; Phụ thuộc: T4.14]**
* T4.16: Thuật toán đề xuất B (cho ISAC): hàm mục tiêu kết hợp J(φ) = w·rate(φ) + (1−w)·(−CRB(φ)) hoặc rate với ràng buộc CRB. Quét w để vẽ đường đánh đổi (Pareto). **[Ước lượng: 3; Phụ thuộc: T4.15]**
* T4.17: Baseline tối ưu hơn để so sánh: AO hoặc SDR (cvxpy) cho cận trên, hoặc thuật toán học (tùy chọn). Chỉ cần ở mức nhỏ (N nhỏ) để biết khoảng cách tới tối ưu. **[Ước lượng: 5; Phụ thuộc: T4.15]**
* T4.18: Chạy Monte Carlo (ít nhất 500–1000 lần mỗi điểm), vẽ khoảng tin cậy. **[Ước lượng: 3; Phụ thuộc: T4.16]**
* T4.19: Các thí nghiệm cần có cho bài báo: **[Ước lượng: 5; Phụ thuộc: T4.18]**
    * Rate và RMSE theo SNR.
    * Rate theo số bit b và số phần tử N.
    * Đường đánh đổi rate–CRB.
    * Độ nhạy với sai số kênh và sai số pha RIS (giả định).
    * Độ phức tạp tính toán so với baseline.

Tiêu chí hoàn thành: thuật toán đề xuất đạt trên 90% (**[Giả định]** ngưỡng cần chốt) hiệu năng của baseline tối ưu với độ phức tạp thấp hơn rõ rệt (ghi số liệu cụ thể), mọi hình sinh bằng một script duy nhất. Dùng cho G4.

### 4.4 Mô phỏng thực tế hóa (tuần 25–30; làm sau 4.3, trước khi chốt G4)

Mục đích: đưa các hiện tượng phần cứng vào mô hình, mỗi hiện tượng bật/tắt được bằng tham số, để đo độ nhạy của kết quả. Thông số lấy từ datasheet, tài liệu hoặc đo sơ bộ; thông số chưa có nguồn đánh dấu **[Giả định]**.

* T4.20: Mô hình RIS không lý tưởng: sai lệch pha ngẫu nhiên từng cell, biên độ không đều, hai trạng thái không lệch đúng 180°. Mỗi tham số là biến, quét các mức (ví dụ sai lệch pha 5°, 10°, 20°). **[Ước lượng: 3; Phụ thuộc: T4.3]**
* T4.21: Phụ thuộc góc tới và coupling giữa các cell: mẫu bức xạ của cell; ma trận coupling lấy từ openEMS nếu có, nếu không dùng giả định **[Giả định]**. **[Ước lượng: 4; Phụ thuộc: T4.20]**
* T4.22: Kênh chuẩn: 3GPP TR 38.901 hoặc công cụ ray tracing (Sionna, QuaDRiGa; kiểm tra hỗ trợ tần số và kịch bản trước khi dùng). Hệ số K Rician và clutter lấy từ tài liệu hoặc **[Giả định]**. Hình học 3D lấy từ T3.1. **[Ước lượng: 4; Phụ thuộc: T4.2, T3.1]**
* T4.23: Lỗi BS và SDR: lệch IQ, phase noise, PA phi tuyến (mô hình Rapp), DC offset, lượng tử hóa và bão hòa ADC, CFO và lệch ppm dao động. Mức A không mua SDR (T1.6), nên thông số lấy từ datasheet một SDR tham chiếu (ví dụ dòng AD9361) và đánh dấu **[Giả định]** cho tới khi chọn thiết bị thật. **[Ước lượng: 4; Phụ thuộc: T4.1]**
* T4.24: Sai số điều khiển RIS: jitter thời gian chuyển trạng thái, lệnh bị mất. Đưa vào vòng chọn pha để xem thuật toán còn hiệu quả hay không. **[Ước lượng: 2; Phụ thuộc: T4.20, T4.15]**
* T4.25: Sai số ước lượng kênh từ pilot có nhiễu. Đo độ suy giảm độ lợi khi sai số tăng dần. **[Ước lượng: 2; Phụ thuộc: T4.5]**
* T4.26: Báo cáo phân vị: với các tham số lấy trong khoảng có thể xảy ra (Monte Carlo, T4.18), báo cáo p10 và trung bình, không chỉ trung bình. **[Ước lượng: 1; Phụ thuộc: T4.18]**
* T4.27: Ngân sách sai lệch: bảng dB suy giảm theo từng hiện tượng (T4.20–T4.25). Bảng này được T9.8 dùng lại để đối chiếu (T9.8 làm sau, ở giai đoạn 9). **[Ước lượng: 2; Phụ thuộc: T4.20–T4.26]**
* T4.28: Test lệch mô hình (model mismatch, "twin sai"): thuật toán chọn pha chạy trên twin lý tưởng (hoặc twin có tham số danh định), còn "thế giới" được mô phỏng bằng twin có tham số lệch lấy ngẫu nhiên trong khoảng của T4.20–T4.25 và thuật toán không được biết. Đo: độ lợi SNR và rate thực tế so với khi twin khớp hoàn toàn. Pass: ở p10, độ lợi đạt ≥ 80% (theo dB) so với trường hợp khớp, và thuật toán đề xuất vẫn không kém baseline codebook (T4.14) **[Giả định: ngưỡng 80% cần chốt]**. Đây là cách gần nhất trong mô phỏng với tình huống RIS thật khác twin. **[Ước lượng: 2; Phụ thuộc: T4.26]**

Tiêu chí hoàn thành: mỗi hiện tượng có tham số riêng và bật/tắt được; bảng ngân sách sai lệch (T4.27) có đủ các hiện tượng; kết quả chính được báo cáo ở phân vị p10; T4.28 có kết quả. Tổng ước lượng khoảng 24 ngày làm việc (khoảng 6 tuần kể cả đệm 25%), đã tính vào tuần 25–30 và lịch mục 12.

### 4.5 Bộ hình mô phỏng

* T4.29: Sinh toàn bộ hình mô phỏng bằng một script (`sim/make_figs.py`, seed cố định, xuất PDF vào `figures/`): EVM theo phase noise và theo công suất PA; đường Pareto rate–sensing (T4.16); tornado chart độ nhạy (T4.27); so sánh coherence time với thời gian chuyển trạng thái và độ trễ điều khiển; độ lợi N² so với N (T4.9). Mỗi hình có trục, đơn vị và chú giải. **[Ước lượng: 4; Phụ thuộc: T4.27, T4.19]**
* T4.30: Sinh các hình kênh, phân giải và thuật toán (bổ sung cho T4.29, cùng quy ước): (a) SNR theo hệ số K Rician và mức clutter; (b) giới hạn Doppler và vận tốc, sai số Doppler đo so với đặt; (c) ROC hoặc P_d theo SNR tại P_fa cố định, có và không RIS (NLoS); (d) hội tụ coordinate descent theo số vòng và độ trễ theo vòng; (e) độ lợi theo góc tới và coupling (từ T4.21); (f) RMSE range và vận tốc so với CRB theo SNR; (g) độ lợi so với độ phức tạp (số phép nhân và cộng), so với baseline; (h) range–Doppler map của một mục tiêu, có và không RIS. **[Ước lượng: 4; Phụ thuộc: T4.21, T4.22, T4.15]**

## Giai đoạn 5: Mô hình fixed-point và thiết kế "hardware-aware" (tuần 31–36)

* T5.1: Vẽ sơ đồ khối chuỗi xử lý sẽ đưa lên FPGA, chia thành: (1) nhận mẫu (từ PC, thay cho ADC), (2) đồng bộ, (3) bỏ CP và FFT, (4) ước lượng kênh, (5) range-Doppler hoặc ước lượng cảm biến, (6) tính chỉ số chất lượng, (7) chọn pha RIS, (8) xuất cấu hình RIS mô phỏng. **[Ước lượng: 1; Phụ thuộc: T4.19]**
* T5.2: Quyết định phần nào vào FPGA (đường dữ liệu thời gian thực: FFT, tính tương quan, chọn pha) và phần nào ở PC (cấu hình, ghi log, sinh mẫu). **[Ước lượng: 1; Phụ thuộc: T5.1]**
* T5.3: Viết hàm fixed-point cho từng khối trong Python bằng `fxpmath` hoặc tự viết (phép làm tròn và bão hòa giống phần cứng): FFT, nhân phức, cộng dồn, chia (nếu có). **[Ước lượng: 3; Phụ thuộc: T5.2]**
* T5.4: Phân tích độ rộng bit cho từng khối: quét số bit nguyên và bit thập phân, đo SQNR (so với floating-point) và hiệu năng cuối (BER, RMSE). **[Ước lượng: 4; Phụ thuộc: T5.3]**
* T5.5: Chọn độ rộng bit nhỏ nhất đạt ngưỡng (RQ2), ghi vào bảng thông số "bit-width table". **[Ước lượng: 1; Phụ thuộc: T5.4]**
* T5.6: Tránh phép chia và căn bậc hai nếu có thể; thay bằng bảng tra (LUT), CORDIC hoặc xấp xỉ. **[Ước lượng: 2; Phụ thuộc: T5.5]**
* T5.7: Tạo bộ vector kiểm thử: đầu vào và đầu ra mong đợi cho từng khối (file `.npy` hoặc `.hex`), sinh từ mô hình fixed-point. Đây là "golden vectors". **[Ước lượng: 2; Phụ thuộc: T5.5]**
* T5.8: Ước lượng tài nguyên sơ bộ bằng tay (số DSP cho nhân phức, số BRAM cho bộ đệm) để biết có vừa XC7A100T hay không. **[Ước lượng: 1; Phụ thuộc: T5.5]**

Tiêu chí hoàn thành: mô hình fixed-point cho kết quả suy giảm hiệu năng nằm dưới ngưỡng ở mục 0.2 (RQ2) và có bảng bit-width đầy đủ. Cổng G5.

## Giai đoạn 6: Thiết kế RTL trên FPGA (tuần 37–48)

Làm theo nguyên tắc: từng khối nhỏ, tự kiểm tra, rồi mới ghép.
### 6.1 Chọn board và kiến trúc

* T6.1: **Đã chốt D1: Arty A7-100 (XC7A100T).** Việc còn lại: đối chiếu ước lượng T5.8 với tài nguyên XC7A100T trước khi chốt kiến trúc; nếu không vừa, xử lý theo rủi ro "Tài nguyên FPGA không đủ" (mục 13), không đổi board. **[Ước lượng: 0 (đã xong); Phụ thuộc: T5.8]**
* T6.2: Chọn luồng thiết kế: Verilog/SystemVerilog thủ công cho phần điều khiển và RIS, IP Xilinx (FFT, FIR, DDS, CORDIC) cho đường dữ liệu, HLS cho thuật toán chọn pha nếu dễ mô tả bằng C++. Viết script Tcl để dựng lại dự án. **[Ước lượng: 1; Phụ thuộc: T6.1]**
* T6.3: Chọn giao diện bus giữa các khối: AXI-Stream cho dữ liệu, AXI-Lite cho thanh ghi cấu hình. Quy ước: tín hiệu `tdata`, `tvalid`, `tready`, `tlast`. **[Ước lượng: 1; Phụ thuộc: T6.2]**

### Hệ quả của Arty A7-100

* **Chip và tài nguyên tham khảo:** XC7A100T có 240 DSP48E1 và 135 khối BRAM 36Kb (kiểm tra lại trong datasheet Xilinx trước khi dùng cho ước lượng).
* **Không có ADC/DAC RF và không có FMC:** FPGA chỉ xử lý mẫu số do Python sinh và gửi từ PC (giới hạn L3).
* **CPU là MicroBlaze (soft core), không có ARM:** PYNQ không áp dụng trực tiếp. Điều khiển từ Python trên PC qua UART hoặc Ethernet (cần lõi Ethernet lite), hoặc phần mềm trên MicroBlaze qua Vitis.
* **Điều khiển RIS mô phỏng:** vẫn xuất cấu hình 64 bit qua shift register (3 chân: dữ liệu, xung nhịp, chốt), kiểm tra bằng logic analyzer hoặc LED.

### 6.2 Các khối RTL (làm lần lượt)

* T6.4: Khối nhân phức (3 hoặc 4 DSP) có pipeline, tham số hóa độ rộng bit. Test cocotb so với Python. **[Ước lượng: 3; Phụ thuộc: T6.3, T5.7]**
* T6.5: Khối FFT/IFFT (dùng IP hoặc tự viết radix-2 SDF). Test với tín hiệu hình sin và với vector ngẫu nhiên, so SQNR với mô hình fixed-point. **[Ước lượng: 5; Phụ thuộc: T6.4]**
* T6.6: Khối xử lý OFDM: bỏ CP, FFT, ước lượng kênh LS theo pilot, cân bằng (equalizer). Test với tín hiệu OFDM sinh từ Python. **[Ước lượng: 5; Phụ thuộc: T6.5]**
* T6.7: Khối range-Doppler: chia theo ký hiệu truyền (cần bộ chia hoặc nhân với nghịch đảo của ký hiệu pilot, thường dùng pilot cố định để đơn giản hóa), IFFT theo subcarrier, bộ đệm xoay ma trận (corner-turn bằng BRAM), FFT theo ký hiệu, tính biên độ bình phương. **[Ước lượng: 6; Phụ thuộc: T6.6]**
* T6.8: Khối CFAR hoặc tìm đỉnh đơn giản: so sánh với ngưỡng, xuất vị trí và biên độ đỉnh. **[Ước lượng: 2; Phụ thuộc: T6.7]**
* T6.9: Khối đo chỉ số chất lượng phục vụ chọn pha RIS: công suất thu hoặc tương quan tại tần số cần quan tâm. **[Ước lượng: 2; Phụ thuộc: T6.6]**
* T6.10: Khối chọn pha RIS (thuật toán đề xuất A hoặc B): FSM lặp qua các phần tử, ghi cấu hình thử lên RIS mô phỏng, đo, so, giữ tốt nhất. Tham số hóa thời gian chờ ổn định (settling) theo mô hình. **[Ước lượng: 4; Phụ thuộc: T6.9, T4.15]**
* T6.11: Khối điều khiển RIS mô phỏng: chuyển cấu hình N bit sang shift register (SPI-like), có chốt (latch) để cập nhật đồng loạt, có bảng hiệu chỉnh pha từng phần tử (giá trị mô hình). **[Ước lượng: 3; Phụ thuộc: T6.10]**
* T6.12: Khối giao tiếp PC: thanh ghi điều khiển, bộ đệm dữ liệu đo (DMA hoặc BRAM) để đọc ra Python qua UART hoặc Ethernet. **[Ước lượng: 4; Phụ thuộc: T6.8]**
* T6.13: Khối đồng bộ: phát hiện khung (tương quan với preamble) và đồng bộ thời gian giữa lúc cập nhật cấu hình RIS với ký hiệu OFDM (cập nhật phải nằm trong khoảng bảo vệ hoặc giữa khung). **[Ước lượng: 4; Phụ thuộc: T6.6]**

### 6.3 Quy tắc chất lượng

* T6.14: Mỗi khối có ít nhất một testbench tự kiểm tra (tự so, in PASS/FAIL), chạy được tự động trong CI. **[Ước lượng: 2; Phụ thuộc: từng khối]**
* T6.15: Phân tích thời gian (timing): đạt tần số mục tiêu (**[Giả định]** 100–250 MHz, chốt theo kết quả Vivado trên XC7A100T) không vi phạm setup/hold; xử lý đa miền xung nhịp (CDC) bằng FIFO bất đồng bộ hoặc bộ đồng bộ hai flip-flop. **[Ước lượng: 3; Phụ thuộc: T6.12]**
* T6.16: Ghi báo cáo tài nguyên và công suất (ước lượng) cho từng khối và toàn hệ thống từ Vivado. **[Ước lượng: 2; Phụ thuộc: T6.15]**

Skeleton testbench cocotb so sánh RTL với golden Python:

```python
import cocotb
import numpy as np
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge

@cocotb.test()
async def test_cmul(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    golden = np.load("tb/vectors/cmul_golden.npy")      # [N, 3]: a, b, out (đã fixed-point)
    for a, b, expected in golden:
        dut.a.value = int(a); dut.b.value = int(b)
        dut.valid_in.value = 1
        await RisingEdge(dut.clk)
        dut.valid_in.value = 0
        while not dut.valid_out.value:
            await RisingEdge(dut.clk)
        assert int(dut.out.value) == int(expected), f"mismatch {int(dut.out.value)} vs {int(expected)}"
```
Tiêu chí hoàn thành: mỗi khối pass test bit-exact so với mô hình fixed-point; hệ thống ghép lại pass test end-to-end trong mô phỏng với tín hiệu sinh từ Python. Cổng G6 đóng ở giai đoạn 7.

## Giai đoạn 7: Đồng mô phỏng và xác minh bit-exact (tuần 45–50, chồng nhẹ với giai đoạn 6)

* T7.1: Xây "hệ thống thử nghiệm tự động": Python sinh kịch bản (kênh, mục tiêu, SNR) → lưu vector vào file → chạy mô phỏng RTL → đọc kết quả → so với mô hình fixed-point. **[Ước lượng: 4; Phụ thuộc: T6.14]**
* T7.2: Đo "mismatch rate": tỉ lệ mẫu khác nhau giữa RTL và mô hình fixed-point; mục tiêu bằng 0 (bit-exact) cho khối số học. **[Ước lượng: 2; Phụ thuộc: T7.1]**
* T7.3: Chạy 1000 kịch bản ngẫu nhiên, ghi lại mọi trường hợp lệch và sửa tới khi hết lệch. **[Ước lượng: 3; Phụ thuộc: T7.2]**
* T7.4: Kiểm tra các trường hợp biên: bão hòa, tràn số, đầu vào bằng 0, nhiễu cực lớn, mất khung. **[Ước lượng: 3; Phụ thuộc: T7.3]**
* T7.5: So sánh hiệu năng cuối: BER và RMSE từ RTL so với floating-point; ghi mức suy giảm cuối cùng. **[Ước lượng: 2; Phụ thuộc: T7.4]**
* T7.6: Đóng băng phiên bản RTL (tag Git) để làm thí nghiệm trên FPGA. **[Ước lượng: 0,5; Phụ thuộc: T7.5]**

Tiêu chí hoàn thành: báo cáo xác minh với số kịch bản, tỉ lệ pass, độ chênh với floating-point; mismatch rate = 0 (T7.2). Cổng G6.

Kiểm tra bằng Vivado cho giai đoạn 6 và 7: xem Phụ lục A.3.

## Giai đoạn 8: Phần cứng RIS (TÙY CHỌN; D2 đã hoãn, chỉ xét sau G6, cổng G7)

Không nằm trên đường găng; kế hoạch mức A hoàn thành mà không cần giai đoạn này. Giữ lại để tham khảo khi mở rộng lên mức B.

* T8.1: Xét lại D2 (hiện đã hoãn). Các phương án: mượn RIS có sẵn, tự làm RIS 1 bit (diode PIN hoặc chuyển mạch RF, ô đơn vị 8×8), hoặc RIS giả lập bằng mảng anten và chuyển mạch RF. **[Ước lượng: 3; Phụ thuộc: —]**
* T8.2: Nếu tự làm, thực hiện thứ tự: **[Ước lượng: 15 cộng thời gian gia công; Phụ thuộc: T8.1]**
    * Thiết kế unit cell bằng CST, HFSS hoặc openEMS: tối ưu đáp ứng hai trạng thái (độ chênh pha gần 180°, suy hao thấp) tại tần số chọn.
    * Mô phỏng mảng 8×8, kiểm tra coupling giữa các ô.
    * Thiết kế mạch phân cực (bias) cho diode: điện trở hạn dòng, tụ chặn RF, cuộn chặn RF (RF choke).
    * Thiết kế mạch điều khiển: shift register (ví dụ dòng 74HC595, TPIC6B595) hoặc driver dòng, mức logic phù hợp với GPIO FPGA (có level shifter nếu cần).
    * Vẽ PCB nhiều lớp, chọn vật liệu nền (Rogers hoặc FR-4 ở tần số thấp), gửi gia công.
    * Lắp ráp, kiểm tra thông mạch, kiểm tra từng ô bằng đo công suất phản xạ.
* T8.3: Đo đặc tính RIS bằng máy phân tích mạng (VNA) hoặc SDR trong buồng hấp thụ: đo biên độ và pha phản xạ của mỗi trạng thái. Lưu thành bảng để nạp ngược vào mô hình (T3.4). **[Ước lượng: 5; Phụ thuộc: T8.2 hoặc RIS mượn]**
* T8.4: Đo thời gian chuyển trạng thái (switching time) của RIS và công suất tiêu thụ. **[Ước lượng: 2; Phụ thuộc: T8.3]**
* T8.5: Driver: FPGA nhận một mảng 64 bit → xuất ra RIS. Kiểm tra bằng logic analyzer. **[Ước lượng: 3; Phụ thuộc: T6.11, T8.3]**
* T8.6: Hiệu chỉnh: tìm sai pha từng ô và độ lệch thời gian; lưu bảng hiệu chỉnh vào FPGA. **[Ước lượng: 3; Phụ thuộc: T8.5]**
* T8.7: Kiểm tra an toàn: giới hạn dòng, nhiệt, ESD, công suất RF vượt giới hạn cho phép của linh kiện. Nếu có phát RF, kiểm tra thêm quy định phát xạ ở băng 2,4 và 5,8 GHz. **[Ước lượng: 2; Phụ thuộc: T8.5]**

Tiêu chí hoàn thành (nếu làm): một tấm RIS có thể cấu hình bằng FPGA, có bảng đặc tính đo được (biên độ, pha, thời gian chuyển).

## Giai đoạn 9: Đo và phân tích trên FPGA và mô phỏng (tuần 49–62)

Không có RF thực (xem mục Định hướng). Thí nghiệm gồm mô phỏng có kiểm soát và đo trên Arty A7-100. T9.1 chỉ bắt đầu sau G6 (tuần 50), nên đầu giai đoạn chồng với giai đoạn 7.

### 9.1 Dựng môi trường đo (không RF)

* T9.1: Thiết lập đường đo trên board: PC gửi mẫu qua UART hoặc Ethernet, FPGA xử lý, PC đọc kết quả; bộ đếm chu kỳ đo độ trễ. **[Ước lượng: 2; Phụ thuộc: G6]**
* T9.2: Chốt cấu hình đo: tần số xung nhịp của thiết kế, kích thước khung, số lần lặp. Ghi vào nhật ký (T1.4). **[Ước lượng: 1; Phụ thuộc: T9.1]**
* T9.3: Baseline: chạy không RIS (cấu hình RIS cố định) và RIS ngẫu nhiên mô phỏng để có điểm so sánh. **[Ước lượng: 1; Phụ thuộc: T9.2]**
* T9.4: Kiểm tra đặc tính xử lý trên board: SQNR và độ trễ ở các độ rộng bit đã chọn (T5.5), so với mô phỏng. **[Ước lượng: 2; Phụ thuộc: T9.2]**

### 9.2 Chuỗi thí nghiệm (làm từng bước, không nhảy cóc)

* E1: Loopback số trên FPGA: PC sinh OFDM, FPGA xử lý, so BER và EVM với Python. Mục tiêu EVM đạt ngưỡng của kiểu điều chế đã chọn. **[Ước lượng: 2; Phụ thuộc: T9.4]**
* E2: Kênh mô phỏng không RIS tại các khoảng cách khác nhau; đối chiếu suy hao với mô hình đường truyền. **[Ước lượng: 2; Phụ thuộc: E1]**
* E3: Quét codebook RIS mô phỏng (beam sweeping), vẽ bản đồ công suất theo cấu hình; so với dự đoán Python. **[Ước lượng: 3; Phụ thuộc: E2, T4.14]**
* E4: Độ lợi thuật toán đề xuất so với baseline (ngẫu nhiên, codebook) ở nhiều vị trí người dùng, trong mô phỏng. **[Ước lượng: 3; Phụ thuộc: E3]**
* E5: Cảm biến mô phỏng: đặt mục tiêu ở khoảng cách đã biết, đo range qua range-Doppler map; tính sai số so với tham số đặt. **[Ước lượng: 2; Phụ thuộc: E1]**
* E6: Cảm biến mô phỏng có RIS: kiểm tra phát hiện mục tiêu bị che (NLoS) nhờ RIS; so P\_d giữa có RIS và không RIS. **[Ước lượng: 3; Phụ thuộc: E3, E5]**
* E7: Mục tiêu chuyển động mô phỏng (vận tốc đã biết): đo Doppler và vận tốc, so với tham số đặt. **[Ước lượng: 2; Phụ thuộc: E5]**
* E8: Độ trễ xử lý trên FPGA khi chạy chuỗi chọn pha: đo bằng bộ đếm chu kỳ, báo cáo trung bình và p99. Không bao gồm chuyển trạng thái RIS thật. **[Ước lượng: 2; Phụ thuộc: T9.1, T6.10]**
* E9: Kiểm tra ổn định (soak test): chạy RTL và chuỗi trên board liên tục nhiều giờ, ghi tỉ lệ lỗi và trôi. **[Ước lượng: 3; Phụ thuộc: E4]**
* E10: Lặp lại mỗi thí nghiệm ít nhất 20–30 lần (seed khác nhau), ghi trung bình, độ lệch chuẩn và khoảng tin cậy. **[Ước lượng: 5; Phụ thuộc: E4–E9]**
* T9.17: Sinh các hình đo và hệ thống: (a) luồng dữ liệu PC–board và vòng HIL, chỉ ra nghẽn thông lượng; (b) range–Doppler map trên board, có và không RIS; (c) dạng sóng timing của shift register (logic analyzer) và kết quả tiêm lỗi; (d) phát lại IQ có lỗi (tỉ lệ khóa khung, EVM) và soak test theo thời gian; (e) ngân sách độ trễ đầu-cuối dạng thanh chồng; (f) hình riêng cho từng E1–E10 (ví dụ bản đồ công suất codebook ở E3, suy hao theo khoảng cách ở E2). **[Ước lượng: 4; Phụ thuộc: T9.14, T9.9, T9.11, T9.12, E3]**

Tiêu chí hoàn thành: bộ hình kết quả cho E1–E10 có khoảng tin cậy, bảng đối chiếu digital twin với Python và RTL, và phần giới hạn L1–L4. Cổng G8.

### 9.3 Quản lý dữ liệu và đối chiếu

* T9.5: Mỗi lần chạy lưu file (HDF5 hoặc `.npz`) kèm metadata: thời gian, cấu hình RIS mô phỏng, tham số mô hình, tần số xung nhịp, hash commit RTL và Python, phiên bản Vivado. Thêm test kiểm tra file có đủ trường. **[Ước lượng: 1; Phụ thuộc: liên tục]**
* T9.6: Viết script `analyze_*.py` đọc dữ liệu và sinh hình tự động. **[Ước lượng: 2; Phụ thuộc: T9.5]**
* T9.7: Đối chiếu digital twin (RQ4): so kết quả trên board với RTL mô phỏng và với Python (bit-exact cho khối số học, sai số dB cho chuỗi đầy đủ). Thêm test đơn vị cho bảng tham số RIS mô phỏng. **[Ước lượng: 3; Phụ thuộc: E10, T9.6]**
* T9.8: Phân tích sai số: lập bảng ngân sách sai số (lượng tử hóa pha, lượng tử hóa số học, sai số tham số RIS giả định, sai số đồng hồ), gộp với bảng T4.27. **[Ước lượng: 2; Phụ thuộc: T9.7, T4.27]**
* T9.16: Vẽ hình đo trên board và so với digital twin: CDF độ trễ (trung bình và p99), EVM theo SNR, đường cong BER. Dùng `analyze_*.py` (T9.6), cùng quy ước hình với T4.29. **[Ước lượng: 2; Phụ thuộc: T9.6, E8]**

### 9.4 Test chuẩn bị cho phần cứng thật (nhóm a: chạy được trước khi có RIS và BS thật)

Mục đích: kiểm tra trên board những phần sẽ gặp khi nối RIS và BS thật, để khi có phần cứng chỉ còn thay nguồn dữ liệu. Không chặn G8; là đầu vào của cổng G9. Khi cắt phạm vi về mức A, nhóm này được cắt trước E1–E10. Tổng khoảng 15 ngày (khoảng 3,75 tuần kể cả đệm), vừa trong khoảng trống của tuần 49–62 **[Cần xác nhận khi có ước lượng thực]**.

* T9.9: Phát lại IQ có lỗi phần cứng qua RTL trên board: IQ sinh bởi T4.23 (CFO, phase noise, lệch IQ, DC offset, ADC 12 bit có bão hòa) gửi qua chuỗi trên Arty. Đo: tỉ lệ khóa khung (T6.13), EVM và BER so với Python cùng file. Pass: khóa khung ≥ 99% ở SNR làm việc, chênh EVM board và Python ≤ 0,5 dB, phần số học bit-exact **[Giả định: ngưỡng cần chốt]**. Cần trước: T4.23, G6. **[Ước lượng: 3; Phụ thuộc: E1, T4.23]**
* T9.10: Giao diện dữ liệu IQ chuẩn: đọc và ghi IQ theo định dạng SDR thông dụng (int16 I/Q xen kẽ, metadata SigMF gồm tần số mẫu, tần số sóng mang, thời điểm). Đo: chạy một file SigMF tự sinh (và một file công khai nếu có, kiểm tra giấy phép) qua toàn chuỗi. Pass: kết quả trùng với khi đọc định dạng nội bộ. Ghi rõ thông lượng tối đa của đường PC–board (Arty A7 có Ethernet 10/100 **[Cần xác nhận]**; 100 Mbit/s với I/Q 16 bit tương ứng tối đa khoảng 3 triệu mẫu/s), nên với băng thông 20–40 MHz chỉ phát lại được ngoại tuyến theo khối, không thời gian thực. Cần trước: T9.1. **[Ước lượng: 1; Phụ thuộc: T9.5]**
* T9.11: Kiểm tra mức điện của đường điều khiển RIS: đo chân shift register (dữ liệu, xung nhịp, chốt) bằng logic analyzer. Đo: tần số xung nhịp, setup/hold so với datasheet IC driver dự kiến (ví dụ 74HC595), thời gian ghi đủ 64 bit và chốt. Pass: không vi phạm timing của IC theo datasheet; thời gian ghi và chốt nằm trong khoảng giữa hai khung (T6.13). Cần trước: T6.11 trên board, logic analyzer. **[Ước lượng: 2; Phụ thuộc: T6.11, T9.1]**
* T9.12: Tiêm lỗi đường điều khiển: lật bit, mất xung chốt, mất lệnh (tương ứng T4.24). Thêm đọc ngược (readback, nối chân ra shift register cuối chuỗi về một chân vào) hoặc CRC. Pass: phát hiện 100% lỗi tiêm trên ít nhất 10⁴ lệnh, hệ thống tự gửi lại. Cần trước: T9.11. **[Ước lượng: 2; Phụ thuộc: T9.11]**
* T9.13: Vòng kín hardware-in-the-loop (HIL): FPGA chọn pha và xuất cấu hình qua shift register; cấu hình **đọc ngược từ chân thật** (T9.12) được PC đưa vào twin (có tham số lệch như T4.28) để sinh khung IQ kế tiếp và gửi lại board. Đo: số vòng hội tụ, độ lợi cuối, tỉ lệ cấu hình đọc ngược khớp lệnh. Pass: khớp 100%; độ lợi cuối khớp chạy Python cùng seed trong ±0,1 dB **[Giả định]**. Đây là test gần nhất với vòng FPGA–RIS–BS thật có thể làm không cần RF. Cần trước: T9.12, T4.28. **[Ước lượng: 4; Phụ thuộc: T9.12, E4]**
* T9.14: Ngân sách độ trễ đầu-cuối (mô hình): cộng độ trễ xử lý đo được (E8), thời gian ghi và chốt (T9.11), thời gian chuyển trạng thái RIS lấy từ datasheet linh kiện chuyển mạch dự kiến **[Giả định]**, và độ trễ đường dữ liệu BS–FPGA (ước lượng). So với thời gian kết hợp kênh ở vận tốc mục tiêu đặt ra. Pass: tổng ≤ 1/10 thời gian kết hợp ở vận tốc mục tiêu **[Giả định]**; nếu không đạt, ghi vận tốc tối đa hỗ trợ được (RQ3). Cần trước: E8, T9.11. **[Ước lượng: 1; Phụ thuộc: E8, T9.11]**
* T9.15: Hiệu chỉnh trên twin (calibration-in-the-loop): chạy thủ tục hiệu chỉnh pha từng cell (giống T8.6) trên twin có sai lệch ẩn (T4.20), chỉ dùng phép đo công suất thu như khi có RIS thật. Đo: sai số ước lượng lệch pha RMS và số phép đo cần. Pass: RMS ≤ 10° ở SNR làm việc với số phép đo ≤ 4N **[Giả định]**. Thủ tục này dùng lại nguyên vẹn ở H2/H6. **[Ước lượng: 2; Phụ thuộc: T4.20, T6.9]**

## Giai đoạn 10: Viết bài báo (tuần 53–66, chồng với giai đoạn 9)

### 10.1 Bố cục gợi ý (hội nghị 5–6 trang, hoặc tạp chí 10–12 trang)

1. Abstract: bài toán, phương pháp, kết quả định lượng chính (ví dụ độ trễ chu kỳ và µs, tài nguyên, độ lợi dB).
2. Introduction: động lực, khoảng trống, đóng góp (C1–C3 dưới dạng gạch đầu dòng).
3. Related work.
4. System model và bài toán.
5. Thuật toán đề xuất và phân tích độ phức tạp.
6. Hiện thực hóa FPGA trên Arty A7-100: kiến trúc, fixed-point, tài nguyên.
7. Digital twin và phương pháp xác minh.
8. Đánh giá: mô phỏng và đo trên FPGA, so sánh với baseline.
9. Thảo luận: giới hạn L1–L4 (mục Định hướng), hướng mở rộng gồm RIS vật lý và SDR.
10. Kết luận.

### 10.2 Việc cụ thể

* T10.1: Viết trước phần phương pháp và thiết lập thí nghiệm (dễ nhất, ít phụ thuộc kết quả). **[Ước lượng: 5; Phụ thuộc: T4.19]**
* T10.2: Chốt danh sách hình và bảng chính, mỗi hình có "thông điệp một câu". **[Ước lượng: 2; Phụ thuộc: T10.1]**
    * Sơ đồ hệ thống và ảnh board Arty A7-100.
    * Đường đánh đổi rate–CRB.
    * Hiệu năng theo số bit fixed-point.
    * Bảng tài nguyên, tần số, độ trễ (chu kỳ), công suất ước lượng.
    * Đối chiếu digital twin với RTL và với mô phỏng Python.
* T10.3: Viết phần kết quả, mỗi đoạn trả lời một RQ. **[Ước lượng: 5; Phụ thuộc: G8]**
* T10.4: Viết Introduction và Abstract sau cùng. **[Ước lượng: 3; Phụ thuộc: T10.3]**
* T10.5: Kiểm tra: ký hiệu nhất quán, đơn vị đủ, mọi hình có trục và chú giải, mọi số trong văn bản khớp hình. **[Ước lượng: 2; Phụ thuộc: T10.4]**
* T10.6: Nhờ 2–3 người đọc thử (một người chuyên truyền thông, một người chuyên FPGA, một người ngoài mảng). **[Ước lượng: 5; Phụ thuộc: T10.5]**
* T10.7: Chọn nơi gửi theo mức hoàn thành (bài thứ nhất ở G4, bài chính sau G8), kiểm tra mẫu LaTeX (IEEEtran), giới hạn trang, chính sách dữ liệu và mã nguồn mở. **[Ước lượng: 1; Phụ thuộc: T10.6]**

## Giai đoạn 11: Công bố mã nguồn, dữ liệu và hoàn thiện (tuần 62–71)

* T11.1: Dọn repo: README có hướng dẫn chạy mô phỏng, build Vivado (Tcl) và chạy trên board; giấy phép (MIT hoặc Apache-2.0 cho mã, CC-BY cho dữ liệu). **[Ước lượng: 3; Phụ thuộc: G8]**
* T11.2: Lưu mã và dữ liệu mô phỏng cùng số liệu đo trên FPGA lên Zenodo để có DOI; đưa DOI vào bài báo. **[Ước lượng: 1; Phụ thuộc: T11.1]**
* T11.3: Chuẩn bị bản preprint lên arXiv sau khi gửi bài (kiểm tra chính sách của nơi gửi). **[Ước lượng: 1; Phụ thuộc: T10.7]**
* T11.4: Tạo video demo ngắn (1–2 phút) của chuỗi trên board, hoặc poster. **[Ước lượng: 3; Phụ thuộc: T10.7]**
* T11.5: Chuẩn bị phản hồi reviewer: lưu trữ sẵn dữ liệu bổ sung (thêm baseline, thêm mô phỏng) để trả lời nhanh. **[Ước lượng: 2; Phụ thuộc: T10.7]**
## Giai đoạn kiểm chứng phần cứng (sau G8, tùy chọn; nhóm b: chỉ chạy được khi có RIS và BS thật)

Không nằm trên đường chính và không đánh số giai đoạn; tương ứng mức B (mục 0.4). Chỉ bắt đầu khi qua cổng G9. Nếu đã làm giai đoạn 8 (T8.3, T8.4) thì dùng lại số liệu cho H2, H4.

### Cổng G9: điều kiện đi tiếp sang đo RIS và BS thật

Mọi tiêu chí phải đạt; ngưỡng là **[Giả định]** cho tới khi người dùng chốt.

| # | Tiêu chí | Nguồn số liệu | Ngưỡng |
| --- | --- | --- | --- |
| 1 | G6 và G8 đã đạt | bảng cổng | mismatch rate = 0; E1–E10 có khoảng tin cậy |
| 2 | Tổng suy giảm do hiện tượng phần cứng ở p10 | T4.27 | ≤ 3 dB so với lý tưởng **[Giả định]** |
| 3 | Bền vững khi twin sai | T4.28 | độ lợi p10 ≥ 80% trường hợp khớp, không kém baseline codebook **[Giả định]** |
| 4 | Chuỗi RTL chịu được lỗi BS/SDR | T9.9 | khóa khung ≥ 99%, chênh EVM ≤ 0,5 dB **[Giả định]** |
| 5 | Vòng kín HIL | T9.13 | cấu hình đọc ngược khớp 100%; độ lợi khớp Python ±0,1 dB **[Giả định]** |
| 6 | Ngân sách độ trễ đầu-cuối | T9.14 | ≤ 1/10 thời gian kết hợp ở vận tốc mục tiêu **[Giả định]** |
| 7 | Hiệu chỉnh hội tụ | T9.15 | lệch pha RMS ≤ 10°, ≤ 4N phép đo **[Giả định]** |
| 8 | Phần cứng và điều kiện sẵn có | D2 mở lại, G7 hoặc RIS mượn | có RIS kèm datasheet hoặc số liệu đặc tính; SDR làm BS có vào 10 MHz/PPS; được dùng buồng hấp thụ hoặc không gian đo; ngân sách được duyệt |
| 9 | Đường dữ liệu BS–FPGA | T9.10 | đã chọn phương án: phát lại ngoại tuyến trên Arty, hoặc board có giao diện đủ thông lượng (nếu cần thời gian thực) |

### Danh sách test H1–H10

Làm theo thứ tự H1→H10; mỗi test lưu dữ liệu theo T9.5 và T9.10. Ngưỡng là **[Giả định]**, chưa kiểm chứng.

| ID | Đo gì | Tiêu chí pass | Cần có trước | Test mô phỏng tương ứng |
| --- | --- | --- | --- | --- |
| H1 | Đồng hồ chung 10 MHz/PPS giữa SDR (BS) và FPGA: CFO dư, trôi pha theo thời gian, lệch thời điểm giữa lệnh chốt RIS và đầu khung | CFO dư ≤ 0,1 ppm; lệch thời điểm ≤ 1 µs **[Giả định]** | SDR có vào 10 MHz/PPS; chân nhận PPS trên Arty (Pmod, **[Cần xác nhận]** chân phù hợp); oscilloscope | T4.23 (CFO), T6.13 |
| H2 | Đáp ứng từng cell (biên độ, pha hai trạng thái) bằng VNA hoặc SDR trong buồng hấp thụ, so với tham số twin | lệch pha hai trạng thái 180° ± 20°; chênh biên độ hai trạng thái ≤ 1 dB **[Giả định]**; nạp số đo vào T3.4 rồi chạy lại T4.27 | RIS thật, VNA hoặc SDR, buồng hấp thụ | T4.20, T9.15 |
| H3 | Phụ thuộc góc tới (ví dụ 0–60°) và phân cực (hai phân cực trực giao) | đáp ứng đo nằm trong dải sai lệch đã giả định ở T4.21; nếu ngoài dải, cập nhật T4.21 và chạy lại T4.28 | H2; giá xoay hoặc vị trí anten đặt được góc | T4.21 |
| H4 | Thời gian chuyển trạng thái bằng oscilloscope (tín hiệu chốt và đầu ra bộ tách sóng RF) và jitter | thời gian chuyển và jitter ≤ giá trị đã dùng trong T9.14 và T4.24 | H2; oscilloscope, bộ tách sóng RF | T4.24, T9.14 |
| H5 | Độ trễ điều khiển RIS đầu-cuối: từ lúc FPGA ra quyết định đến lúc công suất RF đổi | ≤ ngân sách T9.14; sai khác với tổng các thành phần ≤ 20% **[Giả định]** | H1, H4 | T9.14, E8 |
| H6 | Độ lợi công suất thu khi bật RIS (cấu hình tối ưu) so với tắt hoặc cấu hình ngẫu nhiên, ở nhiều vị trí người dùng | độ lợi đo nằm trong khoảng p10–p90 twin dự đoán (T4.26) sau khi nạp số liệu H2 **[Giả định]** | H2, T9.15 (hiệu chỉnh) | T4.9, T4.26, E4 |
| H7 | NMSE giữa kênh đo (ước lượng từ pilot) và kênh twin dự đoán, theo vị trí và cấu hình RIS | NMSE ≤ −10 dB **[Giả định]** | H1, H2, hình học đo được (T3.1) | T4.22, T4.25 |
| H8 | Sai số range và Doppler với mục tiêu thật (gương góc tĩnh; mục tiêu chuyển động biết vận tốc, ví dụ trên ray) | RMSE ≤ 2·√CRB tính ở SNR đo **[Giả định]**; xác suất phát hiện với RIS lớn hơn không RIS ở kịch bản NLoS | H1, H7; mục tiêu phản xạ, không gian đo | T4.10, E5–E7 |
| H9 | Phát lại IQ đo thật qua RTL trên Arty (file SigMF ghi từ SDR) so với Python trên cùng file | số học bit-exact; kết quả cuối khớp Python | H1, T9.10 | T9.9, T9.10, T9.7 |
| H10 | Vòng kín trên phần cứng: FPGA chọn pha, điều khiển RIS thật, đo lại qua SDR | độ lợi ≥ 90% của cấu hình tốt nhất tìm bằng quét ngoại tuyến **[Giả định]**; không lệnh lỗi không phát hiện | H5, H6, H9 | T9.13, T9.12 |

Tiêu chí hoàn thành (nếu làm): H1–H9 có kết quả và bảng so sánh đo với twin; tham số twin được cập nhật bằng số đo; giới hạn L1, L2 trong bài báo được thu hẹp tương ứng.

## 12. Lịch tổng quát (khoảng 16–17 tháng, tức khoảng 71 tuần, không tính RIS vật lý và kiểm chứng phần cứng)

| Tháng | Giai đoạn | Mốc cần đạt |
| ----- | --------- | ----------- |
| 1 | 1, 2 | Repo chạy được, xác nhận công cụ cho XC7A100T, bắt đầu đọc tài liệu |
| 2–3 | 2, 3 | Bảng tài liệu 40+ bài, mô hình hệ thống 4–6 trang |
| 3–7 | 4 (gồm 4.4 mô phỏng thực tế hóa) | Mô phỏng Python đã kiểm chứng, thuật toán đề xuất và kiểm tra độ nhạy có kết quả |
| 7–8 | 5 | Bảng bit-width, golden vectors |
| 8–11 | 6, 7 | RTL bit-exact, báo cáo tài nguyên trên XC7A100T |
| 11–14 | 9 | Dữ liệu mô phỏng và đo trên FPGA E1–E10; test chuẩn bị phần cứng T9.9–T9.15 |
| 12–15 | 10 | Bản thảo hoàn chỉnh, gửi bài |
| 14–17 | 11 | Mã nguồn và dữ liệu công bố |
| Tùy chọn | 8 | RIS vật lý, chỉ làm nếu còn thời gian sau G6 |
| Tùy chọn | Kiểm chứng phần cứng | H1–H10, chỉ sau G8 và khi qua G9; thời gian chưa ước lượng |

Lưu ý về lịch: khoảng tuần trong từng giai đoạn là ước lượng chi tiết (1 tháng ≈ 4,3 tuần), có thể lệch vài tuần so với bảng tháng. Khi lệch, giữ mốc tháng và cắt phạm vi về mức A (mục 0.4).

**[Cần xác nhận]** Chênh lệch đã biết: giai đoạn 9 ghi tuần 49–62 và G8 hạn tuần 62, khớp nhau. T10.3 phụ thuộc G8, còn giai đoạn 10 kết thúc tuần 66, nên có khoảng đệm. Cần xác nhận lại sau khi các ước lượng được kiểm chứng.

Bài báo thứ nhất (G4): sau tháng 7–8, hội nghị hoặc letter dựa trên mô phỏng và mô hình fixed-point, để nhận phản hồi sớm.

## 13. Rủi ro thường gặp và cách xử lý

| Rủi ro | Dấu hiệu | Cách xử lý |
| --- | --- | --- |
| Phản biện hỏi về RIS thật | Reviewer yêu cầu đo phần cứng | Nêu giới hạn L1–L4, dẫn kết quả 4.4 (T4.27, T4.28) và 9.4 (T9.13), chỉ tới giai đoạn 8 và kiểm chứng phần cứng (H1–H10) là hướng mở rộng |
| Arty không đủ thông lượng cho IQ thật | Đường PC–board không theo kịp tốc độ mẫu (T9.10) | Phát lại ngoại tuyến theo khối (H9); nếu cần thời gian thực thì chọn board khác ở cổng G9, không đổi board trong mức A |
| Twin lệch xa phần cứng thật | H2, H7 vượt ngưỡng | Nạp số đo vào T3.4, chạy lại T4.27–T4.28, báo cáo độ lệch như một kết quả thay vì bỏ qua |
| RTL không khớp mô hình | Mismatch ở T7.2 | Kiểm tra từng khối riêng, so tín hiệu trung gian, thêm cổng debug (ILA) |
| Timing không đạt trên Arty A7-100 | WNS âm ở T6.15 | Thêm pipeline, giảm tần số mục tiêu, tách miền xung nhịp |
| Digital twin lệch RTL lớn | Lệch vượt ngưỡng ở T9.7 | Kiểm tra làm tròn và bão hòa trong mô hình fixed-point, so tín hiệu từng khối |
| Độ lợi RIS nhỏ trong mô phỏng | Không thấy khác biệt giữa các cấu hình | Tăng số phần tử, tăng khoảng cách tới RIS trong mô hình, kiểm tra tham số |
| Thuật toán không thắng baseline | Pareto trùng nhau | Thay đổi kịch bản (nhiều người dùng, mục tiêu NLoS), nhấn mạnh độ phức tạp và độ trễ thay vì chỉ hiệu năng |
| Tài nguyên FPGA không đủ | Vượt DSP hoặc BRAM trên XC7A100T | Giảm độ rộng bit, giảm FFT size, xử lý tuần tự (time-multiplex), chuyển một phần sang PC |
| Công cụ không hỗ trợ XC7A100T | Vivado bản miễn phí từ chối thiết bị | Kiểm tra sớm ở T1.3; dùng phiên bản Vivado khác hoặc giấy phép của trường |
| Trượt tiến độ | Quá 20% thời gian giai đoạn | Cắt về đúng mức A (mục 0.4), không thêm tính năng mới |

## 14. Danh sách kiểm tra cuối cùng trước khi gửi bài

* Mọi kết quả tái lập được bằng script trong repo (T1.5).
* Hình có khoảng tin cậy; mô phỏng ghi số lần Monte Carlo.
* Ít nhất ba baseline và phân tích độ phức tạp (T4.12–T4.17).
* Báo cáo FPGA đủ mục ở T10.2, kèm phiên bản công cụ và biến thể XC7A100T.
* Phần "limitations" có đủ L1–L4 (mục Định hướng).
* Trích dẫn đúng, tiêu đề các bài khảo sát đã được xác minh.

## 15. Cách làm việc hằng tuần (nhịp độ đề xuất)

* Đầu tuần: ghi 3 mục tiêu cụ thể (mỗi mục có đầu ra kiểm tra được).
* Giữa tuần: chạy thí nghiệm, commit mã mỗi ngày.
* Cuối tuần: cập nhật nhật ký, ghi lại điều đã học, điều bị kẹt và việc tuần sau.
* Mỗi 2 tuần: họp ngắn với người hướng dẫn hoặc đồng nghiệp, trình bày một hình và một số liệu.
* Mỗi tháng: rà lại lịch, quyết định cắt hay giữ phạm vi.

## Phụ lục A: Danh sách test theo công cụ

Ghi chú: testbench viết bằng cocotb. A.2 dùng **Icarus Verilog 12.0** (đã chốt D3, ADR-001); nếu sau này đổi runner thì bảng giữ nguyên, chỉ đổi trình chạy. Mỗi test ghi rõ tiêu chí pass.

### A.1 Python (pytest và script)

| ID | Test | Đối tượng | Tiêu chí pass |
| --- | --- | --- | --- |
| T1.2 | Demo và `pytest` trên máy mới | môi trường | chạy không lỗi |
| T4.1 | OFDM không nhiễu, kênh lý tưởng | `waveform.py` | BER = 0 |
| T4.2 | Công suất trung bình của kênh | `channel.py` | khớp công thức kỳ vọng |
| T4.4 | Một mục tiêu, đỉnh range-Doppler | `radar.py` | đỉnh khớp range và Doppler cài đặt |
| T4.7 | Hồi quy với seed cố định | toàn bộ `sim/` | khớp file golden |
| T4.8 | Quét b = 1, 2, 3, ∞ | `ris.py` | khớp sinc²(π/2^b) |
| T4.9 | Độ lợi RIS | mô phỏng | N² khi căn pha, N khi ngẫu nhiên |
| T4.10 | RMSE range so với CRB | `estimation.py` | RMSE chạm gần CRB ở SNR cao |
| T5.3–T5.4 | So fixed-point với float (SQNR, BER, RMSE) | `fixedpoint/` | suy giảm dưới ngưỡng mục 0.2 |
| T5.7 | Sinh golden vectors | `fixedpoint/` | file `.npy` hoặc `.hex` đúng định dạng |
| T7.1–T7.3 | Sinh 1000 kịch bản, so RTL với mô hình | hệ thống tự động | mismatch rate = 0 với số học |
| T7.4 | Biên: bão hòa, tràn, đầu vào 0, nhiễu lớn, mất khung | toàn bộ | không lệch, hoặc lệch được giải thích |
| T4.20–T4.25 | Bật/tắt từng hiện tượng phần cứng | `sim/` | tắt hết thì khớp golden T4.7; bật thì có số dB trong T4.27 |
| T4.26–T4.27 | Phân vị p10 và ngân sách sai lệch | `sim/` | đủ hiện tượng; ngưỡng tổng theo G9 mục 2 |
| T4.28 | Lệch mô hình (twin sai) | thuật toán chọn pha | theo T4.28 **[Giả định]** |
| T9.15 | Hiệu chỉnh trên twin có sai lệch ẩn | thủ tục hiệu chỉnh | theo T9.15 **[Giả định]** |

### A.2 Mô phỏng RTL qua cocotb (trình mô phỏng theo D3)

| ID | Test | Đối tượng | Tiêu chí pass |
| --- | --- | --- | --- |
| T1.3 | `test_cmul` với dữ liệu giả | cài đặt cocotb | PASS |
| T6.4 | Nhân phức có pipeline | khối nhân phức | bit-exact với golden |
| T6.5 | FFT/IFFT: sin và ngẫu nhiên | khối FFT | SQNR khớp mô hình fixed-point |
| T6.6 | Ước lượng kênh LS theo pilot, cân bằng | khối OFDM | khớp Python |
| T6.7 | Range-Doppler | khối RD | khớp `ofdm_radar_rd_map` |
| T6.8 | CFAR hoặc tìm đỉnh | khối CFAR | vị trí và biên độ đúng |
| T6.9 | Chỉ số chất lượng (công suất, tương quan) | khối đo | khớp Python |
| T6.10 | FSM chọn pha RIS | khối chọn pha | đúng cấu hình tốt nhất |
| T6.11 | Điều khiển RIS mô phỏng: N bit ra shift register, có latch | khối RIS | đúng tín hiệu và thời điểm chốt |
| T6.12 | Giao tiếp PC, DMA hoặc BRAM | khối giao tiếp | đọc ra đúng dữ liệu |
| T6.13 | Đồng bộ khung, cập nhật cấu hình trong khoảng bảo vệ | khối đồng bộ | không cập nhật giữa ký hiệu |
| T6.14 | Mỗi khối tự in PASS/FAIL, chạy trong CI | tất cả | CI xanh |
| T7.2 | Mismatch rate RTL và fixed-point | khối số học | 0 |

### A.3 Vivado (tổng hợp, timing, tài nguyên)

| ID | Test | Đối tượng | Tiêu chí pass |
| --- | --- | --- | --- |
| T6.2 | Build IP (FFT, FIR, DDS, CORDIC) | dự án Vivado | không lỗi |
| T6.15 | Timing: setup và hold ở tần số mục tiêu | toàn hệ thống | WNS và WHS không âm |
| T6.15 | Kiểm tra CDC | giữa các miền xung nhịp | không cảnh báo CDC chưa xử lý |
| T6.16 | Báo cáo LUT, FF, DSP, BRAM, công suất ước lượng | từng khối và toàn hệ thống | có số liệu, so với ước lượng T5.8 |
| T5.8 | So ước lượng tay với báo cáo Vivado | tài nguyên | chênh lệch được giải thích |
| T6.1 | Tài nguyên XC7A100T so với T5.8 (board đã chốt D1) | kiến trúc | đủ DSP, BRAM, chân điều khiển |

Chỉ một trình mô phỏng chính thức trong CI (theo D3).

### A.4 Đo trên board (không RF)

| ID | Test | Đối tượng | Tiêu chí pass |
| --- | --- | --- | --- |
| T9.1 | Loopback số qua UART hoặc Ethernet | board | dữ liệu đọc về đúng |
| T9.4 | SQNR và độ trễ trên board | board | khớp mô phỏng ở cùng độ rộng bit |
| E1 | Loopback OFDM, BER và EVM | board | EVM đạt ngưỡng |
| E8 | Độ trễ xử lý bằng bộ đếm chu kỳ | board | có trung bình và p99 |
| T9.9 | Phát lại IQ có lỗi BS/SDR | board | theo T9.9 **[Giả định]** |
| T9.10 | Đọc/ghi IQ định dạng SigMF | board và PC | khớp định dạng nội bộ; ghi thông lượng tối đa |
| T9.11 | Mức điện chân shift register (logic analyzer) | board | không vi phạm timing datasheet IC driver |
| T9.12 | Tiêm lỗi đường điều khiển, đọc ngược | board | phát hiện 100% lỗi tiêm |
| T9.13 | Vòng kín HIL với twin | board và PC | theo T9.13 **[Giả định]** |
| T9.14 | Ngân sách độ trễ đầu-cuối | mô hình | theo T9.14 **[Giả định]** |

### A.5 Thử nghiệm RIS vật lý (tùy chọn, giai đoạn 8)

* T8.3–T8.7: chỉ làm nếu G7 mở; tiêu chí pass theo giai đoạn 8.

### A.6 Kiểm chứng với RIS và BS thật (tùy chọn, sau G9)

* H1–H10: chỉ làm khi qua cổng G9; tiêu chí pass theo bảng H1–H10 (mục "Giai đoạn kiểm chứng phần cứng").

## Phụ lục B: Việc còn mở

Trạng thái D1–D3 xem bảng cổng quyết định. Đã chốt: D3 = Icarus Verilog 12.0 (ADR-001); Vivado 2023.1 đã xác nhận hỗ trợ XC7A100T (T1.3). Còn mở:

1. Các chỗ đánh dấu **[Giả định]** / **[Cần xác nhận]** trong tài liệu (tham số 0.5, tần số mục tiêu T6.15, ngưỡng 90% giai đoạn 4, lịch G8 ở mục 12).
2. Ngưỡng cổng G9 và ngưỡng H1–H10 (đều **[Giả định]**), SDR tham chiếu cho T4.23, chân nhận PPS trên Arty (H1), thông lượng Ethernet của Arty (T9.10).

## Phụ lục D: Danh sách 30 hình cần có

Mỗi hình gắn với một việc trong kế hoạch. "Có" là đã nêu tên trong việc cụ thể. "Thêm" là hình được bổ sung trong bản này (T4.30, T9.17, hoặc phần H).

| # | Hình | Gắn với | Trạng thái |
| --- | --- | --- | --- |
| 1 | Sơ đồ hệ thống BS–RIS–UE–mục tiêu (3D) | T3.8 | Có |
| 2 | Sơ đồ khối FPGA, 8 khối | T5.1 | Có |
| 3 | Luồng dữ liệu PC–board và vòng HIL | T9.17(a) | Thêm |
| 4 | Suy hao tích và ranh giới trường gần | T3.9 | Có |
| 5 | Đa đường theo K Rician và clutter | T4.30(a) | Thêm |
| 6 | Phân giải, giới hạn Doppler và vận tốc | T4.30(b) | Thêm |
| 7 | Đáp ứng phức của từng cell | T3.9 | Có |
| 8 | Lượng tử hóa so với sinc², rate theo b và N | T4.8, T4.19 | Có |
| 9 | Coupling và phụ thuộc góc tới | T4.30(e) | Thêm |
| 10 | Ambiguity function | T3.9 | Có |
| 11 | Range–Doppler map, có và không RIS (mô phỏng) | T4.30(h) | Thêm |
| 12 | ICI khi RIS đổi trạng thái | T3.9 | Có |
| 13 | ROC hoặc P_d theo SNR, có và không RIS | T4.30(c) | Thêm |
| 14 | RMSE range và vận tốc so với CRB | T4.30(f) | Thêm |
| 15 | Thang thời gian | T3.8 | Có |
| 16 | Coherence time so với chuyển trạng thái và độ trễ | T4.29 | Có |
| 17 | Ngân sách độ trễ đầu-cuối và vận tốc tối đa | T9.17(e) | Thêm |
| 18 | Gain N² so với N | T4.29 | Có |
| 19 | Pareto rate–CRB | T4.29 | Có |
| 20 | Độ lợi so với độ phức tạp và baseline | T4.30(g) | Thêm |
| 21 | Hội tụ coordinate descent theo số vòng | T4.30(d) | Thêm |
| 22 | Tài nguyên và tần số (bảng); dạng hình WNS | T6.16 (WNS bổ sung) | Có, WNS thêm |
| 23 | EVM theo phase noise và PA | T4.29 | Có |
| 24 | SQNR và BER theo độ rộng bit | T5.4 | Có |
| 25 | Dạng sóng timing shift register và kết quả tiêm lỗi | T9.17(c) | Thêm |
| 26 | Tornado chart và ngân sách sai lệch | T4.29 | Có |
| 27 | CDF độ lợi khi twin khớp và twin sai | T4.28, T9.15 | Thêm |
| 28 | CDF độ trễ, EVM theo SNR, BER trên board | T9.16 | Có |
| 29 | Phát lại IQ có lỗi và soak test | T9.17(d) | Thêm |
| 30 | Nhóm H1–H10 trên phần cứng thật | Mục kiểm chứng phần cứng (sau G8) | Thêm |
