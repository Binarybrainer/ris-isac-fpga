# Ghi chú đọc tài liệu (T2.3)

- **Mức bằng chứng:** 38/50 bài đã được **đọc toàn văn PDF** (lưu tại `paper/literature/fulltext/`, không commit); mỗi ghi chú có dòng "Mức đọc" liệt kê mục đã đọc và số trang PDF. Các số trang lập từ vị trí trang trong text trích xuất nên có thể lệch 1 trang; các chi tiết đánh dấu **chưa xác minh** chưa được đối chiếu lại.
- **12 bài chưa có toàn văn:** 10 bài đóng (không có bản open access) và P10, P13 (IEEE trả 404). Các ghi chú này vẫn **chưa đọc toàn văn PDF**, lập từ **metadata + abstract** (OpenAlex, chụp 2026-12-24), Không chép công thức không có trong abstract; mục "Công thức/ý chính (abstract)" chỉ ghi mô hình được abstract nêu tên; khi abstract không nêu công thức cụ thể thì ghi rõ "không nêu công thức cụ thể trong abstract", và hạn chế cần đọc toàn văn được đánh dấu **chưa xác minh toàn văn**.
- **Quy tắc chung:** Cột "Khoảng trống" là đối chiếu của đề tài mức A này, không phải tuyên bố của tác giả bài báo.
- **Việc còn lại của T2.3:** lấy toàn văn 12 bài còn lại (cần quyền truy cập tổ chức) và QA xác nhận; đối chiếu các điểm nghi ngờ đã nêu trong từng ghi chú trước khi QA.

## 1. RIS cơ bản / khảo sát

### P01 — Di Renzo et al. (2020) — `10.1109/jsac.2020.3007211`
- **Giả thiết:** RIS là bề mặt hai chiều gồm nhiều phần tử thụ động dưới bước sóng, điều khiển được bằng phần mềm; bài xem metasurface như một bề mặt vĩ mô có hàm liên tục (không xét từng phần tử rời rạc), và xét cả vùng trường gần lẫn trường xa (tr. 13, 64).
- **Công thức/ý chính:** Mục IV trình bày mô hình vĩ mô của metasurface: mật độ phân cực bề mặt (Eq. 1) và điều kiện biên cho trường (Eq. 2) (tr. 19). Mục V tổng hợp các nghiên cứu về RIS trong mạng không dây; tiểu mục 4 bàn về pha rời rạc và lượng tử hóa pha (tr. 53). Mục VI nêu hướng mô hình path-loss trường gần và mô hình EM tương đương (tr. 64). Bài không đưa ra thuật toán điều khiển hay công thức ISAC cụ thể.
- **Hạn chế:** Bài là tutorial/quan điểm, không có mô phỏng số hay đo đạc của chính tác giả. Bài tự nêu cần mô hình xét ghép nối tương hỗ giữa các phần tử và trường gần (mục VI, tr. 64). Các hạn chế khác chưa xác minh.
- **Khoảng trống:** Bài không đề cập lượng tử hóa pha ở mức phần cứng, tài nguyên FPGA, độ trễ cập nhật cấu hình, hay mô hình ISAC bit-exact. Với RIS-ISAC thời gian thực, bài chỉ cung cấp nền tảng vật lý.
- **Mức đọc:** toàn văn PDF `fulltext/P01.pdf` (74 trang), đọc có chọn lọc: tiêu đề, abstract, mục I, mục IV (phần mô hình), tiểu mục pha rời rạc trong mục V, mục VI và VII. Phần còn lại chỉ lướt theo từ khóa.
### P02 — Huang et al. (2019) — `10.1109/twc.2019.2922609`
- **Giả thiết:** Downlink đa người dùng MISO: BS có M anten, K người dùng một anten, RIS N phần tử pha rời rạc (hữu hạn bit) đặt trên mặt đứng của tòa nhà; bỏ qua đường truyền trực tiếp BS–người dùng; CSI hoàn hảo tại BS; precoder ZF (tr. 2–3).
- **Công thức/ý chính:** Công suất tổng gồm công suất phát/hệ số khuếch đại, công suất tĩnh người dùng, BS và N·Pn(b) cho RIS (Eq. 5–6, tr. 3). Hiệu suất năng lượng EE = BW·Σlog2(1+γk)/P_total (Eq. 7, tr. 4). Bài toán (8) có ràng buộc công suất, QoS và modulus đơn vị của pha, không lồi. Hai thuật toán: (i) luân phiên cực đại hóa, gradient descent cho pha RIS và fractional programming cho công suất phát; (ii) sequential fractional programming cho pha (Algorithm 3, tr. 6). Kết quả mô phỏng: EE cao hơn tới 300% so với relay AF (kết luận, tr. 12).
- **Hạn chế:** Tác giả nêu: không tối ưu số bit b (để lại cho công việc sau); chưa xét đường trực tiếp; chưa phân tích ước lượng kênh và chi phí feedback; chưa xét RIS liên tục (kết luận, tr. 11–12). Kết quả chỉ mô phỏng ngoài trời theo mô hình 3GPP, không có prototype.
- **Khoảng trống:** Bài không có hiện thực số bit-exact, không đo tài nguyên hay độ trễ FPGA, không xét ISAC. Pha 1–2 bit và chi phí phần cứng chỉ là tham số Pn(b), chưa được kiểm chứng bằng phần cứng.
- **Mức đọc:** toàn văn PDF `fulltext/P02.pdf` (13 trang): abstract, mục I, II (mô hình và công suất), III (cả hai thuật toán), IV (bảng tham số, kết quả chính), V (kết luận và hướng tương lai).
### P03 — Wu & Zhang (2019) — `10.1109/mcom.001.1900107`
- **Giả thiết:** IRS là mặt phẳng thụ động gồm nhiều phần tử, mỗi phần tử thay đổi biên độ và/hoặc pha của sóng tới độc lập, tạo passive beamforming 3D; mạng hybrid gồm BS chủ động và IRS thụ động; FPGA đóng vai trò bộ điều khiển (tr. 3–4).
- **Công thức/ý chính:** Mô hình tín hiệu phản xạ y_n = ρ_n e^{jφ_n} x_n cho từng phần tử, kênh ghép dạng keyhole/dyadic (tr. 4). Với pha liên tục, công suất thu tăng theo O(N²); pha b-bit vẫn giữ O(N²) nhưng mất hằng số công suất (tr. 5). Mục IV đưa kết quả số: mất mát hiệu năng của pha 1 bit và 2 bit so với pha liên tục tiến tới khoảng 3,9 dB và 0,9 dB khi N lớn (tr. 6–8). Mục III nêu thách thức: bài toán tối ưu pha rời rạc là NP-khó, và cần tối ưu xen kẽ thụ động–chủ động (tr. 4–5).
- **Hạn chế:** Tác giả nêu đây là bài tổng quan, chưa có thuật toán chi tiết và không có prototype (tr. 9). Ước lượng kênh IRS và triển khai pha rời rạc trên phần cứng được nêu là thách thức mở (mục III.B, tr. 5–6).
- **Khoảng trống:** Bài không có hiện thực FPGA, không đo tài nguyên, độ trễ cập nhật pha hay bit-exact. Các kết quả số dùng pha liên tục hoặc lượng tử hóa lý tưởng, không gắn với ISAC.
- **Mức đọc:** toàn văn PDF `fulltext/P03.pdf` (8 trang): abstract, mục I, II (mô hình tín hiệu và kiến trúc phần cứng), III (các thách thức), IV (kết quả số), V (kết luận). Phần tham khảo đọc lướt.
### P04 — Başar et al. (2019) — `10.1109/access.2019.2935192`
- **Giả thiết:** RIS gồm nhiều metasurface tái cấu hình, mỗi phần tử điều khiển độc lập pha (và góc phản xạ) của tia phản xạ, không có khuếch đại hay giải mã; xét mô hình hai tia với đường LOS và đường phản xạ (tr. 3–4).
- **Công thức/ý chính:** Công suất thu tỉ lệ N² (khi pha được tối ưu) và suy hao theo d² thay vì d⁴ của relay/backscatter (Eq. 3–7, tr. 3–4). Ví dụ N = 100, kích thước RIS ~1 m² ở 30 GHz cho khoảng 40 dB tăng công suất (tr. 4). Mục IV phân tích xác suất lỗi ký hiệu khi RIS dùng pha nhị phân, xấp xỉ dạng exp(−cN²Es) (Eq. 13–22, tr. 6–7; hằng số c chưa xác minh chi tiết).
- **Hạn chế:** Tác giả nêu các giả thiết "thoải mái": pha tối ưu không rời rạc, không có tổn hao phản xạ, biết chính xác pha tại RIS (mục III, tr. 4). Mục VIII nêu mô hình vật lý/EM chính xác còn thiếu và ước lượng kênh, feedback là vấn đề mở (tr. 15).
- **Khoảng trống:** Không có hiện thực FPGA, tài nguyên, độ trễ hay bit-exact. Mô hình chủ yếu giải tích; không có đo đạc RIS. Phần xác suất lỗi dùng pha nhị phân nhưng không gắn với RIS-ISAC.
- **Mức đọc:** toàn văn PDF `fulltext/P04.pdf` (21 trang): abstract, mục I, II (mô hình đường truyền và công suất thu), III (so sánh với relay và backscatter), IV (pha nhị phân và xác suất lỗi), VIII (vấn đề mở), IX (kết luận). Mục V–VII đọc lướt.
### P09 — Liu et al. (2021) — `10.1109/comst.2021.3077737`
- **Giả thiết:** bài tổng quan về RIS (còn gọi IRS hoặc LIS) như bề mặt 2D thụ động có đáp ứng điện từ điều khiển được. Các nghiên cứu được phân loại theo mô hình truyền thông, không theo ISAC (tr. 2–8).
- **Công thức/ý chính:** tổng quan, không có mô hình thống nhất. Mục III.A (tr. 22–23) nêu mô hình suy hao kiểu tích khoảng cách L(d_SR, d_RU) ∝ S(d_SR d_RU)^(-1) cho RIS nhỏ (Eq. 5, tr. 23). Mục IV (tr. 38–40) tổng hợp bài toán beamforming chung với ba trường hợp: biên độ hằng và pha liên tục (Eq. 12, tr. 39), pha rời rạc D (Eq. 13, tr. 39), và phương pháp lượng tử hóa pha (tr. 40). Bài toán thường không lồi và được giải bằng AO. Các mục V (học máy) và VI (NOMA, PLS, SWIPT, UAV, xe tự lái) chỉ lược đọc.
- **Hạn chế:** tác giả nêu (tr. 20–21) rằng hạn chế phần cứng như số mức lượng tử pha, số phần tử và tỉ lệ phủ chưa được phân tích đầy đủ. Tác giả cũng nêu thách thức về CSI (mục VII.B.1, tr. 60–61). Các hạn chế khác chưa xác minh.
- **Khoảng trống:** không có sensing hay radar, không có OFDM-ISAC, không có đánh giá độ trễ hay tài nguyên FPGA. Tổng quan chỉ nhắc FPGA ở mức điều khiển pha lượng tử hóa, không có số liệu phần cứng. Cung cấp bối cảnh pha rời rạc và lượng tử hóa cho đề tài.
- **Mức đọc:** toàn văn PDF `fulltext/P09.pdf` (74 trang). Đã đọc phần giới thiệu, khung bài, mục III.A, mục IV (phần mô hình tối ưu), mục VII (kết luận và thách thức). Mục V và VI chỉ lược đọc, không đọc đủ.
### P10 — Rana et al. (2023) — `10.1109/access.2023.3261547`
- **Giả thiết:** unit cell RIS có thể tune bằng PIN diode, varactor, MEMS, nhiệt, v.v.
- **Công thức/ý chính (abstract):** tổng quan kỹ thuật phần cứng, bảng tham số, thách thức và khoảng trống phần cứng.
- **Hạn chế:** chỉ khảo sát phần cứng; không mô hình ISAC hay kiểm chứng số.
- **Khoảng trống:** liên hệ phần cứng 1-bit/2-bit với kiến trúc điều khiển shift-register trên FPGA.

## 2. Prototype / đo lường RIS

### P05 — Dai et al. (2020) — `10.1109/access.2020.2977772`
- **Giả thiết:** RIS 16×16 = 256 phần tử, mỗi phần tử 2 bit pha bằng 5 diode PIN (cấu hình ON/OFF theo Bảng I), dải S 2,3 GHz; mỗi phần tử có đường bias độc lập; anten tái bức xạ và phân cực trực giao (tr. 2–4).
- **Công thức/ý chính:** Mô hình phần tử: pha bốn trạng thái cách nhau 90° (Bảng II, tr. 4); bàn điều khiển FPGA cấp 256 tín hiệu DC bias (tr. 4); tạo chùm tia bằng tổng hợp chỉ pha (phase-only synthesis) và nạp cấu hình trước (tr. 4–5). Đo trong buồng anechoic: độ lợi 21,7 dBi tại 2,3 GHz, độ rộng chùm 9,1°, quét ±60° với suy giảm 3,7 dB (tr. 7–8); 19,1 dBi tại 28,5 GHz (tr. 8). Prototype OTA: EIRP 51,7 dBm với công suất phát 30 dBm (tr. 8–9).
- **Hạn chế:** Tác giả nêu đây là thử nghiệm truyền thông; RIS dùng ở phía phát, chỉ một chuỗi RF (chú thích 2, tr. 3). Bài không đo độ trễ điều khiển, không có ISAC hay cảm biến, và không cung cấp mã nguồn (chưa xác minh riêng phần này).
- **Khoảng trống:** Bài không có mô phỏng bit-exact của bộ điều khiển FPGA, không có đo tài nguyên hay độ trễ cập nhật pha, và không có xử lý ISAC. Thiết kế anten vật lý không cần thiết cho mức A; nên dùng mô hình pha để mô phỏng.
- **Mức đọc:** toàn văn PDF `fulltext/P05.pdf` (9 trang): abstract, mục I, II (phần tử 2-bit), III (hệ thống prototype), IV (kết quả đo), V (kết luận).
### P06 — Pei et al. (2021) — `10.1109/tcomm.2021.3116151`
- **Giả thiết:** RIS 1100 phần tử (bảng 55×20 trong bo mạch, nhóm 5 phần tử cùng bias theo cột) tại 5,8 GHz; phần tử dùng varactor, chỉ 1 bit pha (hai trạng thái lệch ~180°, tr. 2–3); cấu hình qua phản hồi thời gian thực từ máy thu qua liên kết RIS–UE (tr. 3–4).
- **Công thức/ý chính:** Mục II.A: mô hình RLC của varactor và đáp ứng pha theo điện áp (Bảng II, Hình 3). Thuật toán Algorithm 1 (tr. 7): tham lam theo từng cột/hàng, chỉ cần M+N vòng phản hồi thay vì MN, với codebook DFT và pha lượng tử hóa ±π/2. Kết quả đo: 26 dB tăng công suất trong nhà qua tường bê tông 30 cm; 27 dB ngoài trời ngắn; 32 Mbps qua 500 m với công suất phát 23 dBm (mục E, tr. 9–10 và kết luận). Tác giả ước lượng lý thuyết 26,5 dB, bằng cách trừ 3,9 dB của pha 1 bit.
- **Hạn chế:** Tác giả nêu: dùng 1 bit để đơn giản hóa phần cứng, mất khoảng 3,9 dB so với pha liên tục (tr. 10). Công suất 1 W gồm nhiều chip điều khiển bias; bản thương mại cần giải pháp công suất thấp hơn (mục F, tr. 12). Các mục khác chưa xác minh (ví dụ độ trễ cập nhật cấu hình).
- **Khoảng trống:** Prototype không có ISAC và không đo độ trễ điều khiển. Công suất RIS trong bài là đo đạc cụ thể, khác với ước lượng tài nguyên FPGA trong mô hình mức A. Thuật toán phản hồi không dùng FPGA có tính toán bit-exact.
- **Mức đọc:** toàn văn PDF `fulltext/P06.pdf` (13 trang): abstract, mục I, II (thiết kế phần tử và bo mạch), III (hệ thống và thuật toán), IV–V (thử nghiệm trong nhà, ngoài trời, 500 m), mục F (công suất) và VI (kết luận).
### P07 — Tang et al. (2020) — `10.1109/twc.2020.3024887`
- **Giả thiết:** RIS không có đường trực tiếp Tx–Rx, các phần tử đơn vị có hàm bức xạ F(θ,φ) và độ lợi G; anten Tx/Rx có độ lợi và pattern riêng; phân cực khớp; RIS có N×M phần tử với kích thước dx, dy dưới bước sóng (mục III.A, tr. 6–7).
- **Công thức/ý chính:** Định lý 1 (Eq. 3, tr. 6): công suất thu là tổng trên toàn bộ phần tử của hàm pha reflection, các pattern và khoảng cách. Trường hợp beamforming xa (Eq. 6, tr. 8): path loss tỉ lệ với (d1·d2)², với N²M² phần tử; pha thiết kế theo Eq. 9. Bảng I (tr. 13) tóm tắt bốn công thức: beamforming xa (Eq. 6, 13), broadcasting gần (Eq. 15), và broadcasting cho RIS điện lớn (Eq. 16). Kiểm chứng mô phỏng ở tần số 10 GHz và 4 GHz (tr. 14); đo 3 mẫu metasurface trong buồng anechoic, mẫu lớn ~10,5 GHz (tr. 14, 25).
- **Hạn chế:** Tác giả nêu: chỉ xét path loss trong không gian tự do, không xét fading nhỏ, và bỏ qua đường trực tiếp (chú thích 4, tr. 7; kết luận, tr. 25–26). Chưa xác minh các chi tiết khác.
- **Khoảng trống:** Bài không có điều khiển pha rời rạc trên FPGA, không có ISAC và không có đo độ trễ hay tài nguyên. Mô hình chỉ là kênh large-scale, không đủ cho bộ điều khiển phần cứng.
- **Mức đọc:** toàn văn PDF `fulltext/P07.pdf` (32 trang): abstract, mục I, II (sơ bộ), III (mô hình path loss, các trường hợp và Bảng I), IV (mô phỏng), V (đo đạc, phần thiết lập), VI (kết luận). Các phụ lục chứng minh đọc lướt.
### P08 — Arun & Balakrishnan (2019) — `10.48550/arxiv.1905.05130` (arXiv; RFocus)
- **Giả thiết:** bề mặt phản xạ thụ động gồm nhiều phần tử, mỗi phần tử là công tắc RF 1-bit (cho qua hoặc phản xạ), không có nguồn phát. Bộ điều khiển chỉ nhận RSSI từ đầu cuối, không cần biết vị trí thiết bị và không đo được pha trực tiếp (tr. 2–5).
- **Công thức/ý chính:** kênh là h = c_E + Σ c_i (Eq. 1, tr. 3); với trạng thái nhị phân h = h_Z + Σ b_i h_i, b_i ∈ {0,1} (Eq. 3, tr. 3). Bài toán chọn b_i để tối đa |h| được xấp xỉ 2 lần tối ưu bằng thuật toán bỏ phiếu đa số dựa trên tỉ số RSSI (Lemma 1 và mục 5.3, tr. 5–6). Theo Theorem 2 (tr. 7), chỉ dùng hai trạng thái làm biên độ tín hiệu giảm khoảng π lần so với điều khiển pha liên tục lý tưởng. Kết quả đo cải thiện trung vị (Fig. 11, tr. 11), ghi chú tóm tắt ghi 10,5× nhưng đơn vị chưa xác minh.
- **Hạn chế:** thời gian hội tụ cần khoảng 4000 phép đo với 3720 phần tử (tr. 11). Đồng bộ đồng hồ 30 µs qua dây nối được tác giả nhận là không thực tế khi triển khai (tr. 5). Thiết kế 1-bit bị giảm hiệu năng so với điều khiển liên tục (tr. 7).
- **Khoảng trống:** không có OFDM hoặc ISAC, không có radar hay sensing. Không có độ trễ tính theo chu kỳ xung nhịp FPGA, không đo tài nguyên phần cứng, không có điều khiển bit-exact. Điều khiển qua Arduino với thời gian chuyển cấu hình khoảng 1 ms (tr. 1). Cho thấy 1-bit là khả thi nhưng chưa đủ cho ISAC thời gian thực.
- **Mức đọc:** toàn văn PDF `fulltext/P08.pdf` (13 trang). Đã đọc mục 3, 4, 5, 6.1–6.2, 7.3 và kết luận. Lược đọc mục 7.1–7.2 và phụ lục.
### P11 — Wang et al. (2024) — `10.1109/tcomm.2024.3382332`
- **Giả thiết:** RIS gồm ba phần: bo mạch FPGA điều khiển, mạch dẫn động (drive circuits) và các đơn vị phần tử (unit cells). Phần công suất tĩnh P_static do FPGA và mạch dẫn động tạo ra, còn P_units do các phần tử. Nghiên cứu xét ba loại RIS: PIN diode, varactor, RF switch (tr. 1–4).
- **Công thức/ý chính:** P_RIS = P_static + P_units (Eq. 1, tr. 3); P_static = P_control_board + P_drive (Eq. 2, tr. 3), có biểu thức (3)–(4) theo số tín hiệu điều khiển. Mô hình rút gọn cho RIS PIN và RF switch (Eq. 7, tr. 4–5) và mô hình tổng quát P_units (Eq. 9–10, tr. 5). Bốn RIS PIN, một varactor và một RF switch được đo để kiểm chứng (mục III, tr. 5–9). Số đo tiêu biểu: P_static khoảng 15,73 W và 6,52 W tùy mẫu, công suất mỗi PIN khoảng 12,56 mW, toàn bộ diode bật đo được 103,2 W (tr. 7).
- **Hạn chế:** mô hình được hiệu chỉnh bằng khớp dữ liệu đo (data fitting, tr. 7). Tác giả coi thiết kế công suất thấp là vấn đề mở cho nghiên cứu sau (tr. 12). Hạn chế khác chưa xác minh.
- **Khoảng trống:** bài không xét thông lượng, độ trễ hay ISAC. Mô hình coi FPGA là hằng số, không mô tả tài nguyên hay độ trễ logic. Có ích để tách công suất FPGA và công suất phần tử khi báo cáo cho đề tài. Mức A chỉ ước lượng bằng Vivado, không có đo thực.
- **Mức đọc:** toàn văn PDF `fulltext/P11.pdf` (14 trang). Đã đọc mục I, II (đầy đủ), kết quả đo và thảo luận (mục III–IV) ở mức công thức và số liệu chính, và kết luận. Phần danh mục tham khảo không đọc.
### P12 — Gros et al. (2021) — `10.1109/ojcoms.2021.3076271`
- **Giả thiết:** metasurface phản xạ (reflectarray) 1-bit ở băng mmWave, mỗi pixel có hai trạng thái lệch pha 0 và π cho từng phân cực, điều khiển bằng diode PIN. Bo FPGA điều khiển ma trận 10×10 thanh ghi dịch, mỗi thanh quản lý 8 diode (tr. 4).
- **Công thức/ý chính:** pha cần đạt φ_nm = φ_r − φ_i (Eq. 1, tr. 5). Với 1-bit, pha được chọn 0 hoặc π theo dấu của phần thực (tr. 5). Trường xạ tính theo Eq. (2), và cấu hình tia tới được tính theo Eq. (3) cho trường gần và trường xa (tr. 5). Kết quả: directivity khoảng 27,9 dBi ở trường gần (tr. 5), và chế độ điểm truy cập mở rộng cho tăng ích khoảng 25 dB so với năng lượng thu (tr. 7–8). Băng khảo sát quanh 27,5 GHz (tr. 4, 8). Ghi chú tóm tắt ghi 28,5 GHz, cần kiểm tra lại.
- **Hạn chế:** băng thông bị giới hạn bởi metasurface (tr. 8). Tối ưu cấu hình dùng phương pháp lặp đơn giản (tr. 7). Hạn chế khác chưa xác minh.
- **Khoảng trống:** chỉ có truyền thông và beamforming mmWave. Không có OFDM-ISAC, không báo cáo độ trễ điều khiển, không báo cáo tài nguyên FPGA. Điều khiển qua LAN hoặc USB, không đo thời gian chuyển trạng thái. Xác nhận 1-bit khả thi về vật lý; mức A có thể mô hình hóa 1–2 bit.
- **Mức đọc:** toàn văn PDF `fulltext/P12.pdf` (10 trang). Đã đọc mục II, III (đầy đủ công thức), kết quả thực nghiệm ở mức tổng quan (mục IV, lướt), và kết luận. Danh mục tham khảo không đọc.
### P13 — Amri et al. (2021) — `10.1109/access.2021.3124319`
- **Giả thiết:** RIS 1-bit hỗ trợ mmWave, dùng thuật toán beamforming thích nghi dựa trên compressive sensing.
- **Công thức/ý chính (abstract):** thiết kế/chế tạo testbed 1-bit, đo BER/SNR và video streaming.
- **Hạn chế:** chỉ communication; không ISAC, không nêu độ trễ phần cứng.
- **Khoảng trống:** cần đánh đổi communication–sensing thay vì chỉ BER/SNR.

### P14 — Alamzadeh et al. (2021) — `10.1038/s41598-021-99722-x`
- **Giả thiết:** meta-atom lai ở khoảng 19 GHz, có điện dung biến thiên. Một phần sóng tới được ghép qua vòng khe vào waveguide SIW để lấy mẫu cảm biến. Kích thước phần tử khoảng λ/4. Mô phỏng HFSS và mô phỏng mảng vô hạn, nguồn là một phát đơn (tr. 2–3).
- **Công thức/ý chính:** tín hiệu cảm biến là pha sai giữa các phần tử lấy mẫu (tr. 4). Ước lượng góc tới (AoA) bằng từ điển 26 góc trong khoảng từ −57° đến 57°, với trọng số w = H g và chọn cột có khoảng cách Euclid nhỏ nhất (tr. 4). Sai số AoA dưới 2,4° (tr. 4). Giảm RF chain bằng lấy mẫu có mặt nạ ngẫu nhiên, đạt độ chính xác với 6 SIW (tr. 5–6) và thử với 24 mặt nạ waveguide (Fig. 7, tr. 7).
- **Hạn chế:** thuật toán giả định một phát, khó mở rộng sang nhiều phát (tr. 7). Kết quả chỉ mô phỏng, chưa chế tạo (tr. 7–8). Ghép nối giữa các phần tử chưa được đưa vào thiết kế mặt nạ (tr. 8).
- **Khoảng trống:** không có FPGA, không có độ trễ phần cứng, không có đo thực. Không có OFDM hay radar range-Doppler. Bài cho ý tưởng RIS tích hợp cảm biến ở mức mô phỏng. Mức A không làm phần cứng RIS.
- **Mức đọc:** toàn văn PDF `fulltext/P14.pdf` (10 trang). Đã đọc phần tóm tắt, giới thiệu, thiết kế meta-atom, phần AoA, phần giảm RF chain, thảo luận và kết luận. Danh mục tham khảo không đọc.
### P15 — Hu et al. (2020) — `10.1109/jsac.2020.3007041`
- **Giả thiết:** RIS được cấu hình chủ động để tạo đa dạng kênh cho nhận dạng tư thế người bằng RF (nằm, ngồi, cúi, đứng). RIS 2304 phần tử chia 16 nhóm, mỗi phần tử ba PIN diode cho 8 trạng thái, điều khiển bằng FPGA Altera AX310, thu phát bằng USRP. Cấu hình thay đổi theo khung (frame) (tr. 8, tr. 18–19).
- **Công thức/ý chính:** mô hình kênh gồm đường trực tiếp, đường qua RIS và đường phản xạ người (Eq. 1, 3, tr. 7–8). Bài toán tối thiểu chi phí nhận dạng sai (P1, Eq. 6–9, tr. 10) được tách thành hai bài con (tr. 11). Thuật toán FCAO giảm mutual coherence của ma trận cấu hình (Eq. 21, tr. 13; Algorithm 1, tr. 15). Thuật toán học có giám sát cho hàm quyết định softmax (Eq. 33–37, Algorithm 2, tr. 15–16). Cấu hình tối ưu tăng độ chính xác 14,6% so với ngẫu nhiên và 23,5% so với không cấu hình (tr. 27).
- **Hạn chế:** chưa xác minh. Bài không nêu rõ hạn chế, chỉ có thảo luận về số nhóm và kích thước RIS (kết luận, tr. 27).
- **Khoảng trống:** không có OFDM radar, không có CRB hay range-Doppler. Không có số liệu độ trễ hay tài nguyên của FPGA điều khiển RIS. Cấu hình theo frame chưa đo độ trễ theo chu kỳ, và không có bit-exact.
- **Mức đọc:** toàn văn PDF `fulltext/P15.pdf` (30 trang). Đã đọc phần tóm tắt, mục II (mô hình), III (bài toán), IV.A (thuật toán cấu hình), V (triển khai), kết quả chính ở VI, và kết luận. Phần IV.B, VI chi tiết và tài liệu tham khảo chỉ lược đọc.
### P16 — Tang et al. (2020) — `10.1109/jsac.2020.3007055`
- **Giả thiết:** RIS điều khiển cả biên độ và pha phản xạ, đáp ứng biên độ phụ thuộc pha (phase-dependent amplitude) và có ràng buộc đường bao hằng. Bộ phát dùng FPGA và hai DAC 16 bit tốc độ 100 MSps để điều khiển RIS (tr. 2–3, tr. 11).
- **Công thức/ý chính:** Theorem 2 (tr. 6): biên độ và pha của sóng hài bậc l điều chỉnh độc lập bằng biên độ mẫu và độ dời pha, khi đáp ứng RIS thay đổi tuyến tính theo thời gian (Eq. 15, tr. 6). QAM được tạo trên sóng hài bậc 1 (Fig. 5, tr. 6). Mô hình MIMO dạng y = Hs + n (Eq. 10, 22–23, tr. 5, 7). Tách sóng ZF (Eq. 34, tr. 11) và BER tổng (Eq. 39, tr. 11). Thực nghiệm hai luồng dữ liệu cho BER đo khớp lý thuyết (Fig. 12, tr. 13). Số bước pha rời rạc q = 40 và q = 10 cho BER gần như trùng nhau (Fig. 13, tr. 13).
- **Hạn chế:** tác giả để tốc độ ký hiệu và bậc điều chế cho nghiên cứu sau (tr. 12). Điều chế phụ thuộc phi tuyến của biên độ và pha là ràng buộc phần cứng cần phân tích (tr. 2). Hạn chế khác chưa xác minh.
- **Khoảng trống:** không có sensing hay ISAC. Không báo cáo tài nguyên hay độ trễ FPGA, chỉ mô tả việc tạo luồng bit. Mức A không làm điều chế biên độ phức tạp, ưu tiên điều chế pha rời rạc cho ISAC.
- **Mức đọc:** toàn văn PDF `fulltext/P16.pdf` (16 trang). Đã đọc phần giới thiệu, mô hình (mục II–III), thiết kế điều chế, nguyên mẫu và kết quả BER (mục IV), và kết luận. Phần chứng minh trong phụ lục chỉ lướt qua.
## 3. ISAC cơ bản

### P17 — Sturm & Wiesbeck (2011) — `10.1109/jproc.2011.2131110`
- **Giả thiết:** cùng băng tần cho radar và thông tin, dùng waveform phase-coded; xét yêu cầu radar dynamic range cao, DOA đa anten.
- **Công thức/ý chính (abstract):** thiết kế waveform, xử lý radar, mô phỏng hệ thống và kết quả đo hệ RadCom.
- **Hạn chế:** không dùng OFDM như trọng tâm và không có RIS; bài kinh điển nền tảng.
- **Khoảng trống:** kết hợp waveform ISAC với RIS rời rạc và hiện thực FPGA.

### P18 — Liu et al. (2020) — `10.1109/tcomm.2020.2973976`
- **Giả thiết:** BS massive MIMO mmWave dùng kiến trúc lai analog-số (HAD, N_RF chuỗi RF nhỏ hơn Nt), phục vụ UE đa anten và đồng thời dò K mục tiêu; một phần mục tiêu cũng là tán xạ của kênh truyền thông; TDD. Mô phỏng: Nt = 64, N_RF = 16, Nr = 10, K = 8, L = 4 (Mục VIII).
- **Công thức/ý chính:** Mô hình echo radar Eq. (1), (3) và kênh mmWave Saleh–Valenzuela Eq. (4) (tr. 10). Giai đoạn 1 (Mục V, tr. 12): pilot LFM trực giao với ma trận hiệp phương sai R_s = (P/Nt)I (Eq. 10), cho beampattern đẳng hướng Eq. (11) để dò toàn không gian và ước lượng kênh. Giai đoạn 2 (Mục VI): thiết kế F_RF, F_BB để tạo chùm hướng tới mục tiêu và cân bằng kênh, với ràng buộc modulus đơn vị trên F_RF không lồi (tr. 12). Giai đoạn 3 (Mục VII): theo dõi góc mục tiêu và giải mã UL bằng SIC.
- **Hạn chế:** Kiểm chứng chỉ bằng mô phỏng (Mục VIII; kết luận tr. 20–21). Bài không có phần cứng, không có RIS. Phần chưa xác minh: cách xử lý lượng tử hóa pha của bộ precoder analog.
- **Khoảng trống:** Không có RIS trong toàn văn đã đọc (đã tìm theo từ khóa); chưa có phân tích lượng tử hóa pha rời rạc; chưa có tài nguyên FPGA, độ trễ hay kiểm chứng bit-exact.
- **Mức đọc:** Toàn văn PDF `fulltext/P18.pdf`; đã đọc Mục I (tổng quan, đóng góp), III (mô hình), V (giai đoạn 1 đầy đủ), đầu VI (bài toán), IX (kết luận); lướt Mục II, VII, VIII.
### P19 — Liu et al. (2022) — `10.1109/jsac.2022.3156632`
- **Giả thiết:** Khung ISAC hướng 6G: radar và truyền thông dùng chung phổ và phần cứng; tradeoff giữa sensing và communication (S&C) được xét trong giới hạn thông tin, lớp vật lý, kênh và cross-layer. Đây là bài tổng quan (survey), không có mô hình hệ thống thống nhất và không có số đo thực nghiệm.
- **Công thức/ý chính:** Không rút ra mô hình hay thuật toán mới. Bài tổng hợp: tradeoff S&C (Mục III), dạng sóng ISAC (Mục IV), xử lý thu (Mục V), communication-assisted sensing (Mục VI), sensing-assisted communication (Mục VII), tương tác ISAC với edge intelligence, RIS, UAV (Mục VIII). Tổng kết tradeoff nằm ở Mục III.F (tr. 42).
- **Hạn chế:** Tác giả nêu các thách thức mở: chưa có metric hiệu quả cho sensing, chưa định lượng được integration gain, chưa rõ biên hiệu năng Pareto (Mục III.F, đã xác minh). Không có số đo cụ thể.
- **Khoảng trống:** RIS chỉ được thảo luận định tính (Mục VIII.B, tr. 76; không có mô hình hay thuật toán RIS), nên ghi chú cũ "không có RIS" cần hiểu là "không có RIS kỹ thuật". Không đề cập FPGA (0 lần xuất hiện), không có pha rời rạc, độ trễ hay đo lường thời gian thực. Phù hợp làm nền định vị đề tài, không phải tham chiếu kỹ thuật.
- **Mức đọc:** Toàn văn PDF `fulltext/P19.pdf` (84 trang); đã đọc Mục I, III.F, VIII.B, IX (kết luận); lướt tiêu đề các mục II, IV–VII và VIII còn lại; không đọc danh mục tham khảo.
### P20 — Liu et al. (2021) — `10.1109/tsp.2021.3135692`
- **Giả thiết:** BS MIMO với Nt = 16 anten phát, Nr = 20 anten thu, phục vụ K người dùng đơn anten và một mục tiêu radar; ULA nửa bước sóng; kênh truyền thông H biết tại BS; ràng buộc SINR cho mỗi người dùng và công suất P_T = 30 dBm (Mục V); góc mục tiêu θ giả định biết trước khi tối ưu.
- **Công thức/ý chính:** CRB cho mục tiêu điểm Eq. (4) (tr. 3) và cho mục tiêu mở Eq. (16) (tr. 4–5); SINR Eq. (9) và Eq. (17) khi có luồng probing (tr. 4–5). Một người dùng: nghiệm đóng Thm. 1, Eq. (26)–(28) (tr. 5). Đa người dùng: đưa về SDP bằng Prop. 1, Eq. (29) (tr. 5), SDR Eq. (32) (tr. 6), chứng minh rank-one (Thm. 2, tr. 6). Mục tiêu mở đa người dùng: Eq. (35) và Thm. 3 (tr. 6–7).
- **Hạn chế:** Tác giả giả định θ biết trước (Mục III.A, tr. 4). Với mục tiêu mở, cần luồng probing thêm vào, gây nhiễu cho người dùng (Eq. 17, tr. 5). Kết quả chỉ là mô phỏng (Mục V, tr. 7–8); không có phần cứng.
- **Khoảng trống:** Beamformer liên tục, không có ràng buộc pha rời rạc và không có RIS; không dùng OFDM; không có hiện thực FPGA, bit-width hay chi phí SDP trên phần cứng.
- **Mức đọc:** Toàn văn PDF `fulltext/P20.pdf`; đã đọc Mục I–VI (mô hình, CRB, Thm. 1–3, số liệu, kết luận); chứng minh trong phụ lục lướt.
### P21 — Baquero Barneto et al. (2019) — `10.1109/tmtt.2019.2930510`
- **Giả thiết:** Radar OFDM đơn tĩnh (monostatic) dùng tín hiệu downlink LTE/5G NR ở 3.5 GHz, anten chung TX–RX tại trạm gốc; lưới tín hiệu có subcarrier trống; self-interference (SI) từ TX mạnh hơn echo rất nhiều.
- **Công thức/ý chính:** Mô hình lưới tần số–thời gian và xử lý miền tần số (Eq. 1–3, tr. 2–3); nội suy tuyến tính qua các ký hiệu OFDM cho subcarrier trống, Eq. (4) (tr. 3); periodogram cho bản đồ range–Doppler. Triệt SI gồm canceller RF và canceller số tuyến tính/phi tuyến (Mục III, tr. 4–5). Chuỗi đo (Mục IV-B, tr. 8): TX +15 dBm, sau RF canceller −60.1 dBm, sau digital tuyến tính −78.7 dBm, sau digital phi tuyến −84.7 dBm.
- **Hạn chế:** Hiệu năng phát hiện và ước lượng được tính với giả định cách ly TX–RX lý tưởng để làm tham chiếu (kết luận, tr. 11). Đo đạc chỉ ở vài kịch bản: drone tĩnh cách 40 m (Hình 7, tr. 8) và mục tiêu chuyển động (Mục IV-D).
- **Khoảng trống:** Không có RIS. Không báo cáo tài nguyên FPGA, độ trễ theo chu kỳ hay kiểm chứng bit-exact; FPGA chỉ được nhắc khi dẫn chiếu công trình khác. Nền tảng thực thi của canceller số trong bài chưa xác minh.
- **Mức đọc:** Toàn văn PDF `fulltext/P21.pdf`; đã đọc Mục I, II (đủ các công thức), III, IV (thiết lập và kết quả đo), V (kết luận); danh mục tham khảo không đọc.
## 4. RIS + ISAC / sensing

### P22 — Wang et al. (2024) — `10.1109/tsp.2024.3498861`
- **Giả thiết:** AP đa anten (M = 16) và IRS N = 32 phần tử; mục tiêu nằm trong vùng NLOS; mô phỏng dùng kênh AP–IRS chỉ có LOS; chuỗi pulse OFDM đều với CP; fc = 60 GHz; pha IRS θ_n ∈ [0, 2π) liên tục; sensing hai pha với hai profile pha IRS (Mục II–III, tr. 4).
- **Công thức/ý chính:** Mô hình tín hiệu OFDM (Mục II.B); echo của hai pha được ghép thành tensor bậc 3 (Mục III.B, tr. 5); phân rã CP ước lượng DOA, Doppler và trễ (Mục IV, tr. 6–9); điều kiện duy nhất Kruskal, Eq. (28) (tr. 6); khử scaling ambiguity (Mục IV.A). CRB ở Mục V (tr. 9).
- **Hạn chế:** Kết quả chỉ là mô phỏng (Mục VI, tr. 10). Phương pháp thất bại khi số subcarrier L ≤ 2 (tr. 11, đã xác minh). Khi hệ số Rician tăng, kênh AP–IRS gần hạng 1 và giảm bậc tự do cho DOA (Mục VI.B).
- **Khoảng trống:** Gần nhất với OFDM + IRS sensing, nhưng pha IRS liên tục, chưa xét lượng tử hóa 1–2 bit, không có phần cứng hay đo đạc; chưa đánh giá độ phức tạp CP decomposition trên FPGA hoặc độ trễ thời gian thực.
- **Mức đọc:** Toàn văn PDF `fulltext/P22.pdf`; đã đọc Mục I, II, III, IV, VI, VII; Mục V (CRB) và chứng minh phụ lục chỉ lướt.
### P23 — Song et al. (2023) — `10.1109/tsp.2023.3280715`
- **Giả thiết:** AP đa anten (M = 8 trong mô phỏng), IRS ULA với N = 8 phần tử, mục tiêu NLOS; pha phản xạ liên tục với ràng buộc modulus đơn vị, Eq. (27d) (tr. 5–6); kênh AP–IRS Rician trong mô phỏng; công suất AP tối đa P_0 = 30 dBm; hai mô hình mục tiêu: điểm (DoA) và mở (ma trận đáp ứng).
- **Công thức/ý chính:** CRB mục tiêu điểm, Eq. (15) (tr. 4–5), biểu diễn theo vector phản xạ v là Eq. (18) (tr. 5–6). Mục tiêu mở: CRB dạng đóng (Mục III.B, tr. 5). Tối ưu: alternating optimization giữa beamforming phát và reflective beamforming, dùng SDR và SCA cho ràng buộc không lồi (Mục IV.A–IV.B, tr. 6–8); thuật toán tổng hợp ở Mục IV.C (tr. 8–9). Mục tiêu mở có nghiệm đóng cho beamforming phát (Mục V, tr. 9–10).
- **Hạn chế:** Nghiệm SDR có thể có rank(V) > 1 và cần xử lý thêm (Mục IV.B, đã xác minh). Mô hình pha liên tục, không xét lượng tử hóa. Kết quả chỉ là mô phỏng (Mục VI, tr. 9–10).
- **Khoảng trống:** Chưa có CRB với pha rời rạc 1–2 bit và chi phí phần cứng tương ứng; chưa có hiện thực FPGA hay đo độ trễ; không dùng dạng sóng OFDM cho sensing.
- **Mức đọc:** Toàn văn PDF `fulltext/P23.pdf`; đã đọc Mục I–IV, VI, VII; Mục V và phụ lục chỉ lướt.
### P24 — Shao et al. (2022) — `10.1109/jsac.2022.3155546`
- **Giả thiết:** Kiến trúc IRS tự cảm biến: bộ điều khiển IRS phát tín hiệu thăm dò, các cảm biến gắn trên IRS thu echo đi thẳng (một chặng) và echo phản xạ qua bề mặt IRS (hai chặng). Vị trí IRS đã biết, kênh far-field, LoS, băng hẹp, một mục tiêu (Mục II, tr. 3–5). Pha phản xạ là vector modulus đơn vị liên tục (ràng buộc Eq. 23), không có lượng tử hóa rời rạc.
- **Công thức/ý chính:** Tín hiệu thu trung bình theo snapshot có dạng b(θ)·f(φ[t]) + z[t] (Eq. 12–13, tr. 6). Ước lượng góc bằng MUSIC trên ma trận hiệp phương sai (Eq. 15–17, tr. 6). Tối ưu phản xạ: cực đại tr(RB) theo trường hợp xấu nhất (Eq. 20–24, tr. 7); nghiệm tối ưu là ma trận DFT, tạo beam đa hướng. Bổ đề 1–2 (tr. 7): công suất echo hai chặng tăng tuyến tính theo N và vượt echo trực tiếp khi N đủ lớn. CRB sai số góc là Thm 1, Eq. (31).
- **Hạn chế:** Tác giả nêu sai số MUSIC không có dạng đóng nên dùng công suất thu làm đại lượng thay thế (tr. 6). Mục V và Hình 14 (tr. 12) cho thấy khoảng cách lớn tới CRB ở công suất phát thấp. Chỉ xét một mục tiêu, nhiều mục tiêu cần mở rộng (chú thích 2, tr. 4). Chi tiết mô phỏng Mục V chưa xác minh đầy đủ.
- **Khoảng trống:** Không có OFDM, không có pha rời rạc (1–2 bit), không có tài nguyên hay độ trễ FPGA, không có đo thực. Cần mô hình lượng tử hóa pha và chuỗi số để kiểm chứng DOA trong thời gian thực.
- **Mức đọc:** toàn văn PDF `fulltext/P24.pdf`; các mục đã đọc: I, II, III (MUSIC và tối ưu phản xạ), IV (bổ đề và so sánh với người dùng hỗ trợ), VI (kết luận), phần đầu Phụ lục A. Mục V chỉ đọc lướt qua chú thích và Hình 14.
### P25 — Aubry et al. (2021) — `10.1109/tvt.2021.3102315`
- **Giả thiết:** Radar giám sát trong vùng N-LOS; RIS và radar, mục tiêu đều nằm trong vùng xa của nhau (Hình 4, tr. 5). Đường truyền nhân tạo do RIS tạo ra bằng cách điều chế tham số phản xạ. Sóng phẳng tới RIS, băng hẹp, phần tử RIS có hệ số phản xạ lập trình được.
- **Công thức/ý chính:** Điện trường tới RIS và điện trường phản xạ tới mục tiêu (Eq. 1–2, tr. 5–6); mật độ công suất tới mục tiêu (Eq. 3). SNR một xung (Eq. 5, tr. 6); SNR tích lũy Np xung (Eq. 6). SNR thực tế có hệ số tổn hao Ls (Eq. 7), với Ls = Lt·Latm·Lr·Lsp·Lris (tr. 6). Các mục sau dẫn xuất tỷ số clutter (SCR, Eq. 11–15) và xác suất phát hiện (Eq. 21–22). Kết luận ở Mục VIII (tr. 12).
- **Hạn chế:** Tác giả nêu Eq. (6) là dạng lý tưởng vì bỏ qua tổn hao; tổn hao Lris gồm sai lệch do lượng tử hóa hệ số phản xạ, nhưng bài không lượng hóa con số này (tr. 6). Kết quả chỉ là mô phỏng. Phần SCR và xác suất phát hiện chưa xác minh chi tiết.
- **Khoảng trống:** Không có dạng sóng OFDM cụ thể, không có pha RIS rời rạc theo bit, không có tài nguyên hay độ trễ FPGA, không có đo thực. Cần gắn mô hình SNR với chuỗi OFDM số và đo chu kỳ phần cứng.
- **Mức đọc:** toàn văn PDF `fulltext/P25.pdf`; các mục đã đọc: phần mô hình hình học và công thức SNR (Mục II–III, Eq. 1–7), Mục VIII (kết luận). Các mục SCR, xác suất phát hiện và mô phỏng chỉ tra cứu theo từ khóa, chưa đọc đầy đủ.
### P26 — Buzzi et al. (2021) — `10.1109/lsp.2021.3089085`
- **Giả thiết:** Radar 3 GHz với hai mảng phẳng 1×1 m; RIS là mảng phần tử nhỏ, mỗi phần tử có pha điều chỉnh được; băng thông W = 1 hoặc 10 MHz. Radar và RIS được xét ở hai cấu hình: gần nhau (closely-spaced) hoặc xa nhau (widely-spaced) so với mục tiêu (Mục II–III, tr. 4–5). Các trường hợp a, b, c tùy thuộc việc hai echo có phân giải được theo trễ hay không.
- **Công thức/ý chính:** Vector quan sát hai kênh x1, x2 (Eq. 2, 5, 10, tr. 4–5). GLRT (Eq. 6, 11, tr. 5). SNR hai nhánh (Eq. 7) với SNR_a = SNR0(1 + K_sr); K_sr, K_st cho bởi Eq. (8)–(9) (tr. 5). SNR tối đa theo trường hợp xấu nhất khi chọn α (Eq. 13–14, tr. 5–6). Xác suất phát hiện theo Marcum-Q hoặc phân bố Swerling (Phụ lục, tr. 7). Bảng I (tr. 6) cho độ tăng SNR khoảng 4.8–11.3 dB ở cấu hình gần nhau.
- **Hạn chế:** Tác giả nêu đây là bài toán cơ bản, cần nghiên cứu thêm với MIMO radar và nhiều RIS (tr. 6). Mục tiêu có RCS chưa biết nên tham số α phải chọn theo phân bố (tr. 5). Các xấp xỉ ở Mục V (tr. 6) làm giảm độ chính xác của biểu thức SNR gần đúng.
- **Khoảng trống:** Không có OFDM, chỉ xét pha RIS liên tục, không có tài nguyên hay độ trễ FPGA, không có đo thực. Cần đánh giá xác suất phát hiện trong chuỗi OFDM-ISAC số với pha rời rạc.
- **Mức đọc:** toàn văn PDF `fulltext/P26.pdf`; đã đọc các Mục I–V, Phụ lục (A–J) và danh mục tài liệu tham khảo.
### P27 — Sankar et al. (2021) — `10.1109/spawc51858.2021.9593143`
- **Giả thiết:** DFBS mmWave với ULA Nb, Nu phần tử; RIS là UPA Nr phần tử chia thành phần cho radar (Ls) và phần cho truyền thông (Cs). Kênh LoS, không có đường trực tiếp DFBS–mục tiêu, mục tiêu là điểm tán xạ trên lưới rời rạc D điểm (Mục II, tr. 3–4). Pha RIS phân rã Kronecker φ = φx ⊗ φy với các phần tử modulus đơn vị.
- **Công thức/ý chính:** Thiết kế beam cho mỗi tầng qua bài toán bình phương tối thiểu có ràng buộc modulus đơn vị (Eq. 5–7, tr. 6), giải lặp kiểu cập nhật gradient rồi chuẩn hóa pha. Thiết kế codebook phân cấp, mỗi tầng chia lưới thành 2^s phần. Thm 1 (Eq. 8, tr. 7): số lần phát Ts và công suất pr thỏa điều kiện xác suất lỗi tầng ≤ ε. Mục IV: cấu hình (L1, L2, L3, L4) = (4, 8, 16, 16), cần 160 lần phát so với 1024 lần của quét thô.
- **Hạn chế:** Tác giả nêu việc dành ít phần tử RIS cho radar ở các tầng đầu làm giảm độ lợi mảng, phải bù bằng nhiều lần phát; có đánh đổi giữa độ chính xác định vị và hiệu suất phổ (Mục II.A, tr. 5). Kênh LoS và mô phỏng là giả định chính. Các hạn chế khác chưa xác minh.
- **Khoảng trống:** Pha RIS là modulus đơn vị liên tục, không có số bit lượng tử; không có OFDM; không có tài nguyên, độ trễ FPGA. Cần đánh giá codebook với pha rời rạc và đo chu kỳ phần cứng.
- **Mức đọc:** toàn văn PDF `fulltext/P27.pdf`; các mục đã đọc: I, II, III (thiết kế codebook và Thm 1), V (kết luận). Mục IV (mô phỏng) chỉ đọc các câu tóm tắt và bảng tham số.
### P28 — Jiang et al. (2021) — `10.1109/jsyst.2021.3057400`
- **Giả thiết:** IRS hỗ trợ DRC trong vùng đông đúc, path loss lớn; tối ưu phase shift matrix và precoding BS.
- **Công thức/ý chính (abstract):** maximize radar SNR dưới ràng buộc sensing/comm; AO + majorization-minimization.
- **Hạn chế:** mô phỏng; không nêu pha rời rạc, không có phần cứng.
- **Khoảng trống:** cần giảm độ phức tạp và hiện thực số.

### P29 — Yan et al. (2022) — `10.1109/jcs54387.2022.9743509`
- **Giả thiết:** DFRC single-user comm + radar target có RIS; tối ưu transmit beamforming và reflection.
- **Công thức/ý chính (abstract):** maximize radar receive SNR dưới ràng buộc comm SNR; alternating maximization + successive lower bound maximization.
- **Hạn chế:** mô phỏng; không nêu pha rời rạc/FPGA.
- **Khoảng trống:** khớp bài toán đánh đổi rate/CRB nhưng thiếu bit-exact.

### P30 — Chepuri et al. (2023) — `10.1109/msp.2023.3279986`
- **Giả thiết:** Bài tổng quan (tutorial) về RIS cho ISAC, lấy mô hình MIMO ISAC cơ bản làm ví dụ. RIS là mảng thụ động điều khiển kênh sensing và kênh truyền thông; khi hai kênh được ghép (coupled), thiết kế chung có lợi (Mục II–IV).
- **Công thức/ý chính:** Mô hình điều khiển RIS có hai dạng: rời rạc (nhị phân, PIN diode) và liên tục (varactor) (Mục II.A). Ví dụ tối ưu pha RIS là Eq. (25)–(26), tr. 27: cực tiểu hàm f(θ) với |θ_i| = 1, giải bằng gradient rồi chiếu về modulus đơn vị. Eq. (27) thiết kế beamformer cực tiểu CRB với ràng buộc SNR tối thiểu cho truyền thông. Hình 8 (tr. 27) là kết quả lấy từ tài liệu [46].
- **Hạn chế:** Là bài tutorial nên không có prototype hay đo phần cứng. Tác giả nêu các vấn đề mở: mô hình chuyển động và quỹ đạo, đặc tả phần cứng RIS cho ISAC, và mô hình waveform Doppler (Mục V, tr. 33–34). Hạn chế về lượng tử hóa pha chưa xác minh.
- **Khoảng trống:** Chưa có kiến trúc phần cứng đo tài nguyên và độ trễ; pha rời rạc (1–2 bit) chỉ đề cập định tính; không có kiểm chứng bit-exact.
- **Mức đọc:** toàn văn PDF `fulltext/P30.pdf`; các mục đã đọc: II.A–B (phần đầu), IV.C–D (lời giải pha RIS và beamformer, Eq. 25–27), V (tương lai), VI (kết luận). Phần tổng quan và các mục còn lại chỉ lướt qua.
### P31 — Sankar et al. (2023) — `10.1109/twc.2023.3313938`
- **Giả thiết:** DFBS MIMO ISAC phục vụ K người dùng và Td mục tiêu; RIS thụ động dạng URA N phần tử, kênh LoS. Có thể dùng một RIS (chỉ phục vụ truyền thông) hoặc hai RIS (một cho truyền thông, một cho radar); mục tiêu có thể bị chặn đường trực tiếp (Mục I, II.B, tr. 3–4).
- **Công thức/ý chính:** Bài (P1) tối đa hóa SINR tối thiểu công bằng, kèm mismatch beampattern với hàm mục tiêu L = wb·L1 + wc·L2 (Eq. 13, tr. 6) và ràng buộc modulus (Eq. 15d). Bài (P2) cực đại worst-case target illumination power (Eq. 16, tr. 6). Lời giải xen kẽ: cập nhật beamformer bằng SDP (Eq. 17–22, tr. 7), cập nhật pha RIS bằng bài toán phân số (Eq. 23–26, tr. 7–8), sau đó chuẩn hóa modulus.
- **Hạn chế:** Mục II.B mô tả RIS là "discrete passive phase shifters", nhưng bài toán tối ưu dùng ràng buộc modulus liên tục; cách lượng tử hóa không được phân tích (chưa xác minh). Bài toán không lồi nên chỉ đảm bảo nghiệm cục bộ; độ phức tạp SDP cỡ O(N^6.5) (tr. 8). Mô phỏng dùng N = 100 và Pt = 0 dB (Mục V, tr. 11–13).
- **Khoảng trống:** Không có pha lượng tử hóa theo bit, không có OFDM, không có tài nguyên FPGA hay độ trễ thời gian thực; độ phức tạp SDP cần đánh giá lại cho bài toán thời gian thực.
- **Mức đọc:** toàn văn PDF `fulltext/P31.pdf`; các mục đã đọc: I, II.B, III, IV.A (lời giải P1 gồm cập nhật beamformer và pha), phần đầu Mục V và Mục VI (kết luận). Phần còn lại của Mục V chỉ lướt qua.
### P32 — Xing et al. (2023) — `10.1109/tcomm.2023.3244246`
- **Giả thiết:** RIS dùng pha liên tục (modulus đơn vị); BS và RIS đều có nhiều anten/phần tử (tr. 6); mục tiêu nằm sau vật cản nên echo BS–mục tiêu–BS yếu và bỏ qua, chỉ xét echo qua RIS; vị trí mục tiêu chưa biết trong vùng quét; UE tĩnh một anten; triệt nhiễu tự thân (SI) lý tưởng tại BS (tr. 6); mục tiêu xấp xỉ bằng bề mặt tán xạ mịn.
- **Công thức/ý chính:** xác suất phát hiện theo Neyman–Pearson, Pd = Q(Q⁻¹(Pf) − …·Prx) (Eq. 11, tr. 10); định nghĩa UDR là diện tích bề mặt tán xạ nhỏ nhất đạt Pd_min (Eq. 12, tr. 10). Bài toán (P1): cực đại SNR_UE với ràng buộc công suất, modulus, norm bộ kết hợp và Pd ≥ Pd_min (Eq. 13, tr. 11). Lời giải lặp: bisection cho (wc, ws) (P4–P5, tr. 12–13), Rayleigh-quotient cho wrx (P7, tr. 14), Charnes–Cooper và SCA cho pha (tr. 14–19); thuật toán tổng hợp (Alg. 3, tr. 19) có chứng minh đơn điệu (Eq. 46, tr. 20); điều kiện khả thi và UDR (Remark 3, Eq. 47–51, tr. 21).
- **Hạn chế:** chưa xác minh một mục hạn chế riêng. Từ toàn văn: chỉ có mô phỏng số (mục IV, tr. 22–28); pha liên tục, không nêu lượng tử hóa; một UE và một mục tiêu; tác giả nêu hướng mở đa người dùng, đa mục tiêu (mục V, tr. 28).
- **Khoảng trống:** chưa có pha rời rạc, lượng tử bit-exact, OFDM, tài nguyên FPGA hay độ trễ đo được. Pd cần tích phân trên bề mặt mục tiêu và vòng bisection lồng SCA, nên tải tính toán lớn khi chạy thời gian thực. Dùng UDR/Pd làm metric bổ sung; metric chính của mức A vẫn là rate và CRB.
- **Mức đọc:** toàn văn PDF `fulltext/P32.pdf` (đọc có chọn lọc): tóm tắt, giới thiệu, mô hình và bài toán (tr. 1–11), thuật toán và điều kiện khả thi (tr. 12–21), kết luận (tr. 28); phần mô phỏng và phụ lục chỉ lướt.
### P33 — Wang et al. (2021) — `10.1109/tvt.2021.3122889`
- **Giả thiết:** RIS-ISAC dùng waveform constant-modulus và **phase shift rời rạc**; ràng buộc CRB cho DOA.
- **Công thức/ý chính (abstract):** tối thiểu MUI dưới ràng buộc CRB; AO + hai sơ đồ pha rời rạc; kết quả cho thấy lượng tử hóa vừa phải gần với pha liên tục.
- **Hạn chế:** mô phỏng; abstract không nêu số bit cụ thể; không có FPGA/OFDM.
- **Khoảng trống:** đây là neo trực tiếp cho thuật toán pha rời rạc; mức A thêm OFDM, fixed-point, RTL và đo độ trễ.

### P34 — Yu et al. (2023) — `10.1109/tcomm.2023.3332856`
- **Giả thiết:** active RIS (mỗi phần tử có một bộ khuếch đại) hỗ trợ hệ DFRC; kênh BS–RIS Rician, kênh BS–mục tiêu bị chặn nên sensing đi qua bốn chặng BS–RIS–mục tiêu–RIS–BS (tr. 3); UE truyền thông có ràng buộc SINR tối thiểu; giới hạn biên độ khuếch đại và công suất phát của RIS (Eq. 10–11, tr. 4); triệt SI lý tưởng; CSI hoàn hảo trừ phần kiểm tra CSI không chắc chắn (mục VI-F).
- **Công thức/ý chính:** SINR radar = Tr(B R Bᴴ J⁻¹) (Eq. 14, tr. 6); bài toán (18) cực đại SINR radar với SINR_k ≥ γ, công suất BS và RIS (tr. 6). Dùng MM để minorize hàm SINR (Lemma 1, Eq. 19, tr. 6–7), sau đó SDR cho ma trận phát R và chứng minh khả thi bằng ZF (Lemma 2, Eq. 30, Phụ lục B). Pha RIS xử lý qua biến đổi bậc bốn thành dạng SOS với Lemma 3 (Eq. 42, tr. 9–10). Kết luận (mục VIII, tr. 15): SINR radar tăng theo bậc N với số phần tử lớn; với N vừa phải cần chọn công suất RIS cẩn thận.
- **Hạn chế:** mục VII (tr. 14) nêu các giả định lý tưởng và vấn đề xử lý tín hiệu tại BS: CSI của từng kênh BS–RIS khó ước lượng, SI và full-duplex còn mở, bám theo mục tiêu chuyển động chưa giải quyết. Từ toàn văn: chỉ mô phỏng số.
- **Khoảng trống:** không có pha rời rạc, không OFDM, không đo FPGA hay độ trễ. Vòng MM–SDR với ma trận PSD N×N nặng cho thời gian thực. Active RIS nằm ngoài phạm vi mức A, nên dùng bài này để tham chiếu về mô hình bốn chặng.
- **Mức đọc:** toàn văn PDF `fulltext/P34.pdf` (đọc có chọn lọc): tóm tắt, giới thiệu, mô hình hệ thống (tr. 1–4), bài toán và thuật toán MM–SDR (tr. 4–10), mục VI–VII (tr. 13–14), kết luận (tr. 15); chứng minh trong phụ lục và số liệu mô phỏng chỉ lướt, chưa xác minh chi tiết công thức scaling.
### P35 — Zhong et al. (2023) — `10.1109/lsp.2023.3242554`
- **Giả thiết:** MIMO ISAC downlink có RIS; chung thiết kế waveform và passive beamforming.
- **Công thức/ý chính (abstract):** maximize radar SINR + giảm MUI; block coordinate descent, element-wise closed-form, Dinkelbach-ECF.
- **Hạn chế:** mô phỏng; không nêu pha rời rạc/OFDM/FPGA.
- **Khoảng trống:** ECF từng phần tử gần với coordinate descent thân thiện FPGA; cần lượng tử hóa+bit-exact.

### P36 — Hua et al. (2023) — `10.1109/twc.2023.3280179`
- **Giả thiết:** IRS (M phần tử, pha modulus đơn vị) hỗ trợ BS lưỡng chức năng; K người dùng một anten; một mục tiêu có thể là kẻ nghe trộm (tr. 3); kênh IRS–mục tiêu LoS theo ULA/UPA (Eq. 4, tr. 3); trường hợp (A) CSI và vị trí mục tiêu biết hoàn hảo, trường hợp (B) CSI sai số bị chặn và vị trí mục tiêu thuộc một vùng (tr. 4, Eq. 9–11).
- **Công thức/ý chính:** beampattern mục tiêu P = gᴴ(Σ wc wcᴴ + Σ wr wrᴴ)g (Eq. 6, tr. 3); bài toán (8) cực đại beampattern với SINR_k ≥ γ và giới hạn rò rỉ tới mục tiêu (8b–8e, tr. 3). Trường hợp (A): phạt penalty, đối ngẫu Lagrange và MM, SDP cho các khối (Alg. 1, Eq. 13–35, tr. 4–6). Trường hợp (B): bài toán robust, chuyển thành LMI (Alg. 2, Eq. 40–80, tr. 6–9). Mô phỏng (mục V, tr. 10–11) cho thấy đường beampattern đúng hướng và mainlobe rộng hơn khi CSI lỗi.
- **Hạn chế:** chưa xác minh một mục hạn chế riêng. Từ toàn văn: chỉ mô phỏng số; pha liên tục; giả định kênh LoS; kết quả CSI lỗi phụ thuộc mức sai số giả định (error = 0.01, 0.05).
- **Khoảng trống:** bài báo tập trung bảo mật, ngoài trọng tâm mức A nên không đưa vào RQ. Chưa có lượng tử hóa pha, OFDM, FPGA hay đo độ trễ. Thuật toán SDP và LMI nặng về tính toán, không phù hợp chạy thời gian thực nếu không đơn giản hóa.
- **Mức đọc:** toàn văn PDF `fulltext/P36.pdf` (đọc có chọn lọc): tóm tắt, giới thiệu và đóng góp (tr. 1–2), mô hình và bài toán (tr. 2–4), thuật toán cho CSI hoàn hảo và CSI lỗi (tr. 4–9), mô phỏng (tr. 10–11), kết luận mục VI (tr. 12). Chứng minh chi tiết trong các phần LMI chỉ lướt.
### P37 — Zhu et al. (2024) — `10.1109/twc.2024.3384501`
- **Giả thiết:** active RIS hỗ trợ ISAC; mục tiêu bị che khuất nên sensing đi qua RIS; ước lượng DoA của mục tiêu; ràng buộc công suất khuếch đại của active RIS P(Θ) ≤ P_RIS và biên độ phản xạ tối đa a_m (Eq. 17, 28b, 28d, tr. 4–6); SINR tối thiểu cho UE; pha và biên độ liên tục.
- **Công thức/ý chính:** ma trận Fisher và CRB cho tham số DoA (Eq. 11–14, tr. 4); bài toán cực tiểu CRB (16)/(21) với ràng buộc SINR (20b, 21b), công suất BS (21d) và công suất RIS (21e) (tr. 5). Dùng AO giữa precoder BS và hệ số phản xạ RIS; ràng buộc rank-one được nới bằng SDR (Eq. 24–25, tr. 6); các nhánh con được giải bằng SDP và MM (tr. 6–8). Kết luận (mục V, tr. 11): đánh đổi giữa SINR truyền thông và CRB sensing phụ thuộc giới hạn công suất của active RIS.
- **Hạn chế:** chưa xác minh một mục hạn chế riêng. Từ toàn văn: chỉ mô phỏng số; pha không lượng tử hóa; công suất khuếch đại của active RIS giới hạn kết quả CRB (tr. 11); số UE tăng làm tài nguyên sensing giảm (Fig. 8, tr. 11).
- **Khoảng trống:** chưa có pha rời rạc, OFDM, FPGA hay độ trễ đo được. Active RIS nằm ngoài mức A, nhưng CRB DoA là metric tham chiếu hữu ích. Vòng AO với SDR rank-one không phù hợp thời gian thực mức A nếu không đơn giản hóa.
- **Mức đọc:** toàn văn PDF `fulltext/P37.pdf` (đọc có chọn lọc): tóm tắt, giới thiệu (tr. 1–2), mô hình và CRB (tr. 3–5), thuật toán AO–SDR (tr. 5–8), mô phỏng và kết luận (tr. 9–11). Các chứng minh trong phụ lục chỉ lướt.
### P38 — Xu et al. (2023) — `10.1109/twc.2023.3296519`
- **Giả thiết:** IRS hỗ trợ ISAC + computation, uplink RF-chain-free; IRS vừa mang dữ liệu vừa giúp BS quét ảnh điện từ.
- **Công thức/ý chính (abstract):** bài toán maximize weighted throughput capacity; phân rã + linear/fractional/integer programming + AO.
- **Hạn chế:** mô phỏng; không nêu ràng buộc pha rời rạc/FPGA.
- **Khoảng trống:** ứng dụng MEC/computation ngoài phạm vi mức A.

### P39 — Huang et al. (2022) — `10.1109/lwc.2022.3193706`
- **Giả thiết:** ISAC hỗ trợ MEC, IRS cải thiện radar sensing và offloading; tối thiểu tổng năng lượng dưới ràng buộc radar estimation rate và latency.
- **Công thức/ý chính (abstract):** phân bổ tài nguyên tính toán/truyền thông, mô phỏng số.
- **Hạn chế:** mô phỏng; không có FPGA/pha rời rạc; không nêu OFDM.
- **Khoảng trống:** MEC ngoài phạm vi; nhắc rằng metric năng lượng nên báo cáo riêng.

### P40 — Zhang et al. (2023) — `10.1109/twc.2023.3344021`
- **Giả thiết:** uplink định vị với BS và nhiều RIS; UE một anten gửi pilot tuần tự; pha RIS modulus đơn vị (Eq. 1, 9, tr. 3–4); BS có chuỗi RF hạn chế (tr. 4); kênh LoS cộng tán xạ mô hình hóa theo vector lái (Eq. 6–7, tr. 4); bỏ qua đa đường bậc cao khi nhận quan sát.
- **Công thức/ý chính:** mô hình quan sát y(t) (Eq. 8, tr. 4); mạng LSTM với các cổng quên, vào, ra (Eq. 13–14, tr. 5); hàm mục tiêu E‖p̂ − p‖² (Eq. 12a, tr. 5) và huấn luyện bằng Adam (Eq. 20, tr. 6); mạng DNN cuối ánh xạ trạng thái sang vector beamforming, hệ số phản xạ và ước lượng vị trí (Eq. 16, 19, tr. 6). Lựa chọn vector sensing chủ động dựa trên BCRLB có điều kiện (Eq. 24–26, tr. 7). Kết luận (mục VII, tr. 13): sensing chủ động cải thiện định vị đáng kể.
- **Hạn chế:** chưa xác minh một mục hạn chế riêng. Từ toàn văn: chỉ mô phỏng số; học sâu cần dữ liệu huấn luyện và thời gian huấn luyện, không đo chi phí suy luận.
- **Khoảng trống:** LSTM/DNN khó đưa lên FPGA mức A do bộ nhớ, nhân ma trận lớn và độ trễ chưa đo; không có pha rời rạc, không OFDM. Bài này dùng làm tham chiếu về sensing chủ động; mức A nên thay bằng thuật toán xác định nhẹ.
- **Mức đọc:** toàn văn PDF `fulltext/P40.pdf` (đọc có chọn lọc): tóm tắt, giới thiệu, mô hình tín hiệu (tr. 1–4), kiến trúc LSTM và bài toán huấn luyện (tr. 5–7), BCRLB và chọn sensing vector (tr. 7–8), kết luận (tr. 13). Phần mô phỏng và tham khảo chỉ lướt.
### P41 — Elzanaty et al. (2021) — `10.1109/tsp.2021.3101644`
- **Giả thiết:** near-field, một gNB và một RIS ở chế độ thu, UE có vị trí và hướng (roll, pitch, yaw) cần ước lượng; sóng tới dạng cầu (spherical wavefront); mô hình đa sóng mang với tần số sóng mang con f_n (Eq. 12, tr. 4); nhiễu Gauss; cấu hình đồng bộ và không đồng bộ được xét (theo notes, tr. 2–5).
- **Công thức/ý chính:** CRLB cho trạng thái UE, tách PEB và OEB (Eq. 27–28, tr. 5); chứng minh MLE tiệm cận CRLB (Eq. 35–37, tr. 5). Thiết kế pha RIS: đưa bài toán cực tiểu PEB và cực đại SNR về dạng bậc hai (Eq. 43–50, tr. 6–7), nới lỏng thành cực tiểu tổng bình phương khoảng cách pha tới trung tâm (Eq. 51, tr. 7) và nghiệm đóng dạng centroid kiểu k-means (Eq. 56, tr. 7). Kết luận (mục VI, tr. 11): so sánh TOA và RSSI cho thấy định vị bằng RSSI kém hơn nhiều bậc.
- **Hạn chế:** tác giả nêu xét sai số lượng tử hóa khi so sánh các chiến lược pha (tr. 2). Từ toàn văn: bậc tự do pha RIS không đủ để chỉnh pha hoàn hảo tại gNB, nên lời giải nới lỏng và không duy nhất (tr. 7); kết quả là lý thuyết và mô phỏng, không có phần cứng.
- **Khoảng trống:** CRLB là giới hạn lý thuyết tham chiếu tốt cho metric định vị mức A. Pha đóng dạng vẫn liên tục, chưa đưa về pha rời rạc hay bit-exact; chưa có FPGA, OFDM phần cứng, độ trễ hay tài nguyên.
- **Mức đọc:** toàn văn PDF `fulltext/P41.pdf` (đọc có chọn lọc): tóm tắt, giới thiệu và đóng góp (tr. 1–2), mô hình và CRLB (tr. 3–5), thiết kế pha và so sánh chiến lược (tr. 6–7), kết luận (tr. 11). Phụ lục và phần mô phỏng chỉ lướt.
### P42 — Tishchenko et al. (2025) — `10.1109/comst.2024.3519785`
- **Giả thiết:** khảo sát tổng quan về multi-functional RIS (MF-RIS) cho ISAC, radar–comm coexistence (RCC) và smart wireless environment; không xây dựng một mô hình hệ thống thống nhất.
- **Công thức/ý chính:** không có công thức hệ thống chung. Bài phân loại ứng dụng và thách thức của MF-RIS (hybrid active RIS, STAR-RIS, RIS thu năng lượng, định vị holographic), đánh giá các vấn đề bảo mật lớp vật lý, mô hình kênh, nhiễu và công suất (tr. 7 bảng tổng hợp hạn chế; tr. 29 hướng tương lai; tr. 32 kết luận), và liệt kê nguyên mẫu ở sub-6 GHz, cmWave, mmWave, THz.
- **Hạn chế:** là survey nên không có đánh giá số hay đo lường của chính tác giả. Đã xác minh toàn văn không có từ khóa FPGA nào; các nguyên mẫu được liệt kê là của công trình khác.
- **Khoảng trống:** không có hiện thực phần cứng thời gian thực, không có tài nguyên FPGA, độ trễ hay kiểm chứng bit-exact cho pha RIS rời rạc. Khảo sát này xác nhận thiếu nền tảng thực nghiệm mở cho RIS-ISAC.
- **Mức đọc:** toàn văn PDF `fulltext/P42.pdf`; các mục đã đọc: tóm tắt (tr. 2), bảng hạn chế (tr. 7), hướng tương lai (tr. 29), kết luận (tr. 32). Phần còn lại chỉ quét từ khóa (FPGA, prototype, real-time), không đọc chi tiết từng mục.
### P43 — Zhu et al. (2024) — `10.1109/jiot.2024.3421319`
- **Giả thiết:** hệ ISAC mmWave có IRS đa người dùng, BS có M ăng-ten radar và N ăng-ten truyền thông, IRS có L phần tử pha liên tục. Đường LoS BS–mục tiêu chiếm ưu thế nên chỉ dùng LoS để thiết kế beampattern (tr. 3–4). Mọi kênh được giả định biết trước (tr. 4).
- **Công thức/ý chính:** beampattern là bài toán bình phương tối thiểu (Eq. 7, tr. 4). Tốc độ tổng là Eq. 8a, được biến đổi bằng biến phụ Lagrange dual và quadratic transform (Eq. 9–10, tr. 5). Ma trận hiệp phương sai RSC có dạng đóng (Eq. 15–16, tr. 5), sau đó ép bán xác định dương bằng trị riêng. Pha IRS tối ưu bằng MM và CCM (Thuật toán 1–2, tr. 7). Pha rời rạc B bit được mô phỏng (Fig. 6, tr. 8–9); kết luận B = 3 bit là đủ (tr. 9).
- **Hạn chế:** tác giả chỉ có mô phỏng. Giả thiết LoS và CSI hoàn hảo làm giới hạn kết quả (tr. 4). Chưa xác minh tính hội tụ chi tiết của MM/CCM ngoài các thuật toán đã nêu.
- **Khoảng trống:** không có FPGA, không có tài nguyên hay độ trễ phần cứng, không có đo thực. Mô hình không dùng OFDM. Pha rời rạc chỉ mô phỏng bằng số bit, không bit-exact.
- **Mức đọc:** toàn văn PDF `fulltext/P43.pdf`; các mục đã đọc: tóm tắt và giới thiệu (tr. 1–3), mô hình và bài toán (tr. 3–5), kết quả mô phỏng (tr. 8–9), kết luận (tr. 9). Tr. 6–7 chỉ xem tiêu đề thuật toán.
### P44 — Yang et al. (2025) — `10.1109/lcomm.2025.3562748`
- **Giả thiết:** RIS-ISAC bảo mật, target đồng thời là eavesdropper; tối thiểu worst-case CRB 2D DoA.
- **Công thức/ý chính (abstract):** joint transmit beamforming + RIS phase dưới ràng buộc SINR user/eavesdrop; penalty dual decomposition.
- **Hạn chế:** mô phỏng; không nêu pha rời rạc/FPGA; abstract không nêu OFDM.
- **Khoảng trống:** bảo mật ngoài mức A; CRB 2D vẫn tham chiếu.

### P45 — He et al. (2022) — `10.1109/jsac.2022.3155507`
- **Giả thiết:** hệ coexistence radar–comm có hai RIS: RIS 1 gần máy phát để giảm nhiễu lên radar, RIS 2 gần máy thu để triệt nhiễu radar. Radar có M = 12 ăng-ten, truyền thông dùng ăng-ten đơn, kênh Rician. Các kênh được giả định biết đầy đủ qua bộ điều khiển trung tâm (chú thích 3, tr. 3), và liên kết TX–RIS 2–radar bị bỏ qua (chú thích 4, tr. 3).
- **Công thức/ý chính:** bài toán tối đa SINR truyền thông với ràng buộc SINR radar, công suất radar và modulus đơn vị của RIS (Eq. 10a–d, tr. 4). Thuật toán PDD (Alg. 1, tr. 4–5), vòng trong dùng CCCP và BCD. Trường hợp công suất radar thấp dùng BCD (Eq. 47, Alg. 3, tr. 9). Pha rời rạc theo Eq. 50–51 (tr. 12), kết quả Fig. 12 cho thấy từ 3 bit trở lên gần pha liên tục. Mô phỏng ở 2,4 GHz với 100 phần tử mỗi RIS (tr. 9).
- **Hạn chế:** tác giả nêu hệ mới một máy phát và một máy thu đơn ăng-ten, mở rộng đa ăng-ten là hướng tương lai (tr. 12). Giả thiết CSI đầy đủ không được kiểm chứng (tr. 3).
- **Khoảng trống:** không có FPGA, không có OFDM (chỉ nhắc, không dùng trong mô hình), không có đo thực. Pha rời rạc chỉ đánh giá bằng mô phỏng; chưa có tài nguyên, độ trễ hay bit-exact.
- **Mức đọc:** toàn văn PDF `fulltext/P45.pdf`; các mục đã đọc: tóm tắt và giới thiệu (tr. 1–2), mô hình (tr. 2–4), bài toán và PDD (tr. 4–5), low-complexity (tr. 9), pha rời rạc và kết luận (tr. 12). Phụ lục chỉ xem tiêu đề.
## 5. OFDM / testbed / FPGA

### P46 — Yang et al. (2020) — `10.1109/tcomm.2020.2981458`
- **Giả thiết:** hệ OFDM đơn người dùng, BS và user đều một ăng-ten, IRS có M phần tử thụ động, kênh quasi-static. Tín hiệu phản xạ từ IRS nhiều lần bị bỏ qua (tr. 7). Hệ số phản xạ được mô hình liên tục; toàn văn không có ràng buộc pha rời rạc (tìm bằng từ khóa discrete/quantiz không thấy trong phần mô hình).
- **Công thức/ý chính:** kênh tổng hợp theo nhóm IRS (Eq. 7, tr. 11). Tốc độ đạt được theo nhóm (Eq. 8, tr. 11). Giao thức ba pha với Tp = K + 1 ký hiệu OFDM (tr. 11–12, Hình 3). Ước lượng kênh bằng LS, MSE (Eq. 13, tr. 13) tỉ lệ thuận với số nhóm K. Tối ưu công suất và hệ số nhóm bằng SCA/AO (Alg. 1–3, tr. 17–20).
- **Hạn chế:** tác giả nêu đây là hệ đơn người dùng; tối ưu cách nhóm và thiết kế pilot là hướng tương lai (tr. 30). Kết quả là mô phỏng (tr. 22–30). Chưa xác minh chi tiết độ phức tạp của thuật toán khởi tạo.
- **Khoảng trống:** không có sensing hay ISAC, không có FPGA, không có đo thực. Không báo tài nguyên hay độ trễ phần cứng. Điều khiển bật/tắt phần tử IRS chỉ là lý thuyết, không bit-exact.
- **Mức đọc:** toàn văn PDF `fulltext/P46.pdf`; các mục đã đọc: mô hình và nhóm phần tử (tr. 7), giao thức và ước lượng kênh (tr. 11–13), kết luận (tr. 30). Tr. 17–22 chỉ xem tiêu đề thuật toán và trình bày mô phỏng, không đọc chi tiết.
### P47 — Zhou et al. (2026) — `10.1109/jiot.2026.3710751` (OpenISAC)
- **Giả thiết:** nền tảng OFDM-ISAC thời gian thực mã nguồn mở, hệ SISO với BS (phát, thu monostatic) và một UE thu downlink. Tương tác giữa cảm biến monostatic (echo tại BS) và bistatic (tại UE). Phần cứng USRP B200/X400 với OCXO, host PC; không dùng FPGA (tr. 3).
- **Công thức/ý chính:** mô hình hệ thống và các mục tiêu (tr. 3). Đồng bộ OTA và ước lượng SIO theo cửa sổ (Eq. 57–58, tr. 11). Kiến trúc C++/Python và luồng dữ liệu (Hình 6–7, tr. 11). Bảng IV (tr. 13) cho CPU và thời gian xử lý: ở 100 MHz, FFT 1024, và demodulator đạt khoảng 100% CPU ở 200 MHz, là nút thắt real-time.
- **Hạn chế:** tác giả nêu đường tham chiếu LoS có thể không ổn định trong NLoS, lúc đó cần trung bình dài hơn hoặc đồng bộ ngoài (tr. 11). MTI dùng IIR, không phải two-pulse canceller (tr. 15). Hệ host-based, phụ thuộc PC và hệ điều hành.
- **Khoảng trống:** không có RIS. Không có tài nguyên FPGA hay cycle counter, nên không đo độ trễ xác định. Đây là baseline mã nguồn mở cho OFDM-ISAC. Mã nguồn công bố tại `github.com/zhouzhiwen2000/OpenISAC` (tr. 1, 3).
- **Mức đọc:** toàn văn PDF `fulltext/P47.pdf`; các mục đã đọc: giới thiệu và mô hình (tr. 1–3), đồng bộ và kiến trúc (tr. 11), đo CPU và thời gian (tr. 13), kết luận (tr. 15). Các trang khác chỉ quét từ khóa.
### P48 — Lee & Choi (2023) — `10.7840/kics.2023.48.12.1706`
- **Giả thiết:** testbed OFDM ISAC 28 GHz, downlink comm + monostatic radar, TDM MIMO, RF front-end mmWave + IF/baseband + digital control.
- **Công thức/ý chính (abstract):** CP-OFDM, channel estimation, sync, 2D radar imaging bằng back-projection trên FPGA, thiết kế NI LabVIEW.
- **Hạn chế:** không có RIS; abstract không nêu tài nguyên FPGA/cycle counter; phần mềm LabVIEW không nêu mã nguồn mở.
- **Khoảng trống:** chứng minh khả thi FPGA cho ISAC; thiếu báo cáo tài nguyên/bit-exact/độ trễ cập nhật RIS.

### P49 — Kumar et al. (2024) — `10.1109/space63117.2024.10668277`
- **Giả thiết:** radar MIMO software-defined đa chức năng (surveillance, SAR/ISAR), FPGA Zynq/SoC.
- **Công thức/ý chính (abstract):** OFDM-MIMO transmit beamforming với single-DDS, lập lịch beam theo subcarrier.
- **Hạn chế:** chỉ radar/beamformer; không có RIS hay sensing/comm đồng thời; abstract không nêu số tài nguyên.
- **Khoảng trống:** cho thấy hướng tài nguyên FPGA cho beamformer OFDM, nhưng thiếu đo latency/bit-exact và RIS.

### P50 — Heo et al. (2021) — `10.3390/s21196443`
- **Giả thiết:** xử lý FFT cho radar FMCW với độ dài biến đổi 64–4096 bằng thuật toán mixed-radix, bốn kênh. Số biểu diễn là half-precision floating-point (HFP, 16 bit) để tránh suy giảm SQNR của fixed-point (tr. 3, mục 3.1).
- **Công thức/ý chính:** kiến trúc gồm WMU (cửa sổ), BFU (butterfly), MPU (magnitude/phase), ACU (tích lũy), có RAM cho FFT, cửa sổ và tích lũy (tr. 6). Thuật toán CFAR và tích lũy RDM theo trục range/Doppler (tr. 5–6). Đơn vị arctangent (Hình 6, tr. 11). Kết quả FPGA Zynq UltraScale+: 10.891 LUT, 6.365 FF, 20 DSP; tốn gấp 1,69 lần BFU (Bảng 3, tr. 11). Thời gian windowing, 2D FFT, magnitude và tích lũy giảm 7,32 lần so với Xilinx FFT (kết luận, tr. 14).
- **Hạn chế:** không phải OFDM và không có RIS/ISAC. Dùng floating-point nên không bit-exact theo số nguyên. Nền tảng là Zynq UltraScale+, không phải Arty A7. Chưa xác minh độ trễ tuyệt đối trong toàn văn.
- **Khoảng trống:** cho thấy FFT floating-point trên FPGA cho radar, nhưng không liên quan RIS. Đề tài cần tự chứng minh bit-width fixed-point và đo độ trễ theo chu kỳ.
- **Mức đọc:** toàn văn PDF `fulltext/P50.pdf`; các mục đã đọc: giới thiệu và mục 3 (tr. 3–7), kiến trúc và tài nguyên (tr. 6, 11), kết luận (tr. 14). Tr. 8–10 và 12–13 chỉ quét từ khóa.
