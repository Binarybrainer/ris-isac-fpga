# Ghi chú đọc tài liệu (T2.3)

- **Phạm vi:** 50 bài trong [`matrix.csv`](matrix.csv), xác minh DOI/tiêu đề theo [`references_verified.json`](references_verified.json).
- **Mức bằng chứng:** mọi ghi chú dưới đây được lập từ **metadata + abstract** (OpenAlex, chụp 2026-12-24) và **chưa đọc toàn văn PDF**. Vì vậy:
  - Không chép công thức không có trong abstract; mục "Công thức/ý chính" chỉ ghi mô hình toán mà abstract nêu tên.
  - "Hạn chế" chỉ nêu hạn chế được abstract thừa nhận hoặc suy ra trực tiếp từ phạm vi mô tả (ví dụ chỉ mô phỏng); các hạn chế cần đọc toàn văn được đánh dấu **chưa xác minh toàn văn**.
  - Cột "Khoảng trống" là đối chiếu của đề tài mức A này, không phải tuyên bố của tác giả bài báo.
- **Việc còn lại của T2.3:** đọc toàn văn 30–40 bài để xác nhận công thức, giả thiết và mục "hạn chế" chi tiết; hiện chưa có bản full-text trong repo.

## 1. RIS cơ bản / khảo sát

### P01 — Di Renzo et al. (2020) — `10.1109/jsac.2020.3007211`
- **Giả thiết:** RIS có thể là mảng anten giá rẻ hoặc metamaterial; phần tử không cần khuếch đại công suất; kênh truyền được điều khiển bằng phần mềm.
- **Công thức/ý chính (abstract):** bài tutorial đưa khung lý thuyết truyền thông dựa trên điện từ để phân tích/tối ưu RIS; không nêu công thức cụ thể trong abstract.
- **Hạn chế (theo phạm vi abstract):** là bài tổng quan, không có mô phỏng ISAC/FPGA hay prototype cụ thể.
- **Khoảng trống:** chưa có quy ước lượng tử hóa pha, tài nguyên FPGA và độ trễ cho RIS-ISAC.

### P02 — Huang et al. (2019) — `10.1109/twc.2019.2922609`
- **Giả thiết:** downlink đa người dùng, BS đa anten, mỗi người dùng có ràng buộc link budget; tối ưu công suất phát và hệ số pha RIS.
- **Công thức/ý chính (abstract):** bài toán non-convex; hai thuật toán dùng alternating maximization, gradient descent, sequential fractional programming; có mô hình tiêu thụ công suất thực tế.
- **Hạn chế:** kết quả ngoài trời dựa trên mô phỏng; không có prototype/đo latency; không đề cập ISAC.
- **Khoảng trống:** thay pha liên tục bằng pha rời rạc 1–2 bit và đánh giá chi phí phần cứng.

### P03 — Wu & Zhang (2019) — `10.1109/mcom.001.1900107`
- **Giả thiết:** IRS gồm phần tử thụ động điều khiển biên độ/pha, tạo passive beamforming 3D; mạng hybrid active–passive.
- **Công thức/ý chính (abstract):** tổng quan kiến trúc phần cứng, mô hình tín hiệu mới, thách thức thiết kế và kết quả số minh họa.
- **Hạn chế:** bài tạp chí overview, không có thuật toán chi tiết/prototype/FPGA.
- **Khoảng trống:** cần đánh giá hiện thực số của điều khiển pha rời rạc cho ISAC.

### P04 — Başar et al. (2019) — `10.1109/access.2019.2935192`
- **Giả thiết:** RIS điều khiển tán xạ/phản xạ/khúc xạ của sóng, không cần giải mã hay xử lý RF phức tạp.
- **Công thức/ý chính (abstract):** tổng quan lịch sử, nguyên lý, khác biệt với công nghệ hiện có, thách thức lý thuyết thông tin.
- **Hạn chế:** khảo sát, không nêu mô hình kênh/đo lường cụ thể trong abstract.
- **Khoảng trống:** khoảng trống hiện thực hóa FPGA và dữ liệu tái lập.

### P09 — Liu et al. (2021) — `10.1109/comst.2021.3077737`
- **Giả thiết:** tổng quan RIS từ góc độ vật lý và truyền thông; ứng dụng beamforming, tối ưu tài nguyên, học máy.
- **Công thức/ý chính (abstract):** khảo sát nguyên lý, đánh giá hiệu năng, thiết kế beamforming, tích hợp công nghệ mới.
- **Hạn chế:** khảo sát rộng; không có đo FPGA hay bit-exact.
- **Khoảng trống:** phần lớn thiết kế dừng ở mô phỏng; thiếu hiện thực số có đo tài nguyên/độ trễ.

### P10 — Rana et al. (2023) — `10.1109/access.2023.3261547`
- **Giả thiết:** unit cell RIS có thể tune bằng PIN diode, varactor, MEMS, nhiệt, v.v.
- **Công thức/ý chính (abstract):** tổng quan kỹ thuật phần cứng, bảng tham số, thách thức và khoảng trống phần cứng.
- **Hạn chế:** chỉ khảo sát phần cứng; không mô hình ISAC hay kiểm chứng số.
- **Khoảng trống:** liên hệ phần cứng 1-bit/2-bit với kiến trúc điều khiển shift-register trên FPGA.

## 2. Prototype / đo lường RIS

### P05 — Dai et al. (2020) — `10.1109/access.2020.2977772`
- **Giả thiết:** RIS 256 phần tử ghép chức năng phase shift và bức xạ; PIN diode cho 2-bit phase; hệ thống dùng USRP.
- **Công thức/ý chính (abstract):** thiết kế anten + prototype + đo; đạt antenna gain 21,7 dBi ở 2,3 GHz (và kết quả mmWave được nêu trong bài).
- **Hạn chế:** minh họa truyền thông, không nêu cảm biến/radar; abstract không nêu độ trễ điều khiển hay mã nguồn.
- **Khoảng trống:** cần RIS mô phỏng bit-exact cho ISAC, không cần mua RIS vật lý ở mức A.

### P06 — Pei et al. (2021) — `10.1109/tcomm.2021.3116151`
- **Giả thiết:** RIS 1100 phần tử ở 5,8 GHz; cấu hình qua không khí dùng phản hồi receiver–RIS và đặc tính mảng.
- **Công thức/ý chính (abstract):** đo power gain 26 dB (trong nhà, tường 30 cm) và 27 dB (ngoài trời ngắn); truyền 32 Mbps qua 500 m; công suất RIS ~1 W.
- **Hạn chế:** chỉ truyền thông; không nêu độ trễ cập nhật phần tử hay kiểm chứng ISAC.
- **Khoảng trống:** mô hình mức A cần ghi rõ công suất chỉ ước lượng Vivado, không đồng nhất với đo prototype này.

### P07 — Tang et al. (2020) — `10.1109/twc.2020.3024887`
- **Giả thiết:** mô hình path loss free-space cho RIS, xét khoảng cách Tx/Rx–RIS, kích thước RIS, gần/xa trường, pattern anten.
- **Công thức/ý chính (abstract):** mô hình path loss lý thuyết được kiểm chứng bằng mô phỏng và đo 3 metasurface trong buồng hấp thụ.
- **Hạn chế:** chỉ mô hình kênh/path loss; không có điều khiển pha ISAC hay phần cứng số.
- **Khoảng trống:** dùng mô hình kênh lý thuyết làm tham chiếu cho mô phỏng mức A, không thay thế được đo RF.

### P08 — Arun & Balakrishnan (2019) — `10.48550/arxiv.1905.05130` (arXiv; RFocus)
- **Giả thiết:** mặt phản xạ 2D gồm RF switch 1-bit (cho qua/phản xạ), không phát công suất; trạng thái do bộ điều khiển phần mềm đặt.
- **Công thức/ý chính (abstract):** tối ưu trạng thái bằng phép đo cường độ tín hiệu thu; tăng median signal strength 10,5×, capacity 2,1×.
- **Hạn chế:** không phải OFDM/ISAC; không nêu tài nguyên FPGA hay độ trễ theo chu kỳ.
- **Khoảng trống:** cho thấy 1-bit là khả thi, nhưng thiếu chuẩn đo latency số và bit-exact control.

### P11 — Wang et al. (2024) — `10.1109/tcomm.2024.3382332`
- **Giả thiết:** chia phần cứng RIS thành FPGA control board, drive circuits và unit cells; mô hình công suất tĩnh `Pstatic` và phần tử `Punits`.
- **Công thức/ý chính (abstract):** đề xuất mô hình công suất thực tế, đo 5 RIS loại PIN/varactor/RF switch để kiểm chứng.
- **Hạn chế:** không nghiên cứu thông lượng/độ trễ ISAC; mức A không mua các RIS này.
- **Khoảng trống:** chỉ ra công suất FPGA/control là thành phần có thể báo cáo tách khỏi phần tử RIS; mức A chỉ ước lượng Vivado (L4).

### P12 — Gros et al. (2021) — `10.1109/ojcoms.2021.3076271`
- **Giả thiết:** metasurface mmWave 28,5 GHz, phase nhị phân 1-bit dùng PIN diode.
- **Công thức/ý chính (abstract):** thiết kế unit cell, chế tạo RIS 10×10 cm, mô tả gần trường (reflectarray) và xa trường (AP extender), thí nghiệm beamforming.
- **Hạn chế:** chỉ truyền thông/beamforming mmWave; không có OFDM-ISAC hay FPGA latency.
- **Khoảng trống:** xác nhận 1-bit là hướng thực tế; mức A mô hình hóa 1–2 bit trong Python/RTL.

### P13 — Amri et al. (2021) — `10.1109/access.2021.3124319`
- **Giả thiết:** RIS 1-bit hỗ trợ mmWave, dùng thuật toán beamforming thích nghi dựa trên compressive sensing.
- **Công thức/ý chính (abstract):** thiết kế/chế tạo testbed 1-bit, đo BER/SNR và video streaming.
- **Hạn chế:** chỉ communication; không ISAC, không nêu độ trễ phần cứng.
- **Khoảng trống:** cần đánh đổi communication–sensing thay vì chỉ BER/SNR.

### P14 — Alamzadeh et al. (2021) — `10.1038/s41598-021-99722-x`
- **Giả thiết:** meta-atom tunable có thể trích một phần sóng tới vào waveguide để cảm biến; giảm số RF chain nhờ multiplexing.
- **Công thức/ý chính (abstract):** mô phỏng khả năng phát hiện AoA và giảm RF chain; abstract không nêu công thức.
- **Hạn chế:** chưa thấy prototype đo trong abstract; không phải OFDM-ISAC mạng.
- **Khoảng trống:** ý tưởng RIS tích hợp sensing; mức A chỉ mô phỏng, không làm phần cứng RIS.

### P15 — Hu et al. (2020) — `10.1109/jsac.2020.3007041`
- **Giả thiết:** RIS chủ động tạo kênh đa dạng cho nhận dạng tư thế người bằng RF sensing; tối ưu cấu hình RIS.
- **Công thức/ý chính (abstract):** phân rã bài toán tối ưu thành hai bài toán con, đề xuất thuật toán, thực nghiệm so với cấu hình ngẫu nhiên/không cấu hình.
- **Hạn chế:** ứng dụng nhận dạng tư thế, không phải OFDM radar sensing; abstract không nêu FPGA/latency.
- **Khoảng trống:** chưa có chuỗi OFDM-ISAC với CRB/range-Doppler trên FPGA.

### P16 — Tang et al. (2020) — `10.1109/jsac.2020.3007055`
- **Giả thiết:** RIS điều khiển cả biên độ và pha để truyền MIMO-QAM; thảo luận ràng buộc phần cứng.
- **Công thức/ý chính (abstract):** kiến trúc RIS modulation + prototype MIMO-QAM thời gian thực qua không khí.
- **Hạn chế:** chỉ truyền thông; không có sensing; không nêu số bit lượng tử hóa/chi tiết điều khiển.
- **Khoảng trống:** mức A không làm modulation biên độ phức tạp; ưu tiên chọn pha rời rạc cho ISAC.

## 3. ISAC cơ bản

### P17 — Sturm & Wiesbeck (2011) — `10.1109/jproc.2011.2131110`
- **Giả thiết:** cùng băng tần cho radar và thông tin, dùng waveform phase-coded; xét yêu cầu radar dynamic range cao, DOA đa anten.
- **Công thức/ý chính (abstract):** thiết kế waveform, xử lý radar, mô phỏng hệ thống và kết quả đo hệ RadCom.
- **Hạn chế:** không dùng OFDM như trọng tâm và không có RIS; bài kinh điển nền tảng.
- **Khoảng trống:** kết hợp waveform ISAC với RIS rời rạc và hiện thực FPGA.

### P18 — Liu et al. (2020) — `10.1109/tcomm.2020.2973976`
- **Giả thiết:** DFRC BS mmWave dùng hybrid analog-digital beamforming, phục vụ UE đa anten đồng thời phát hiện mục tiêu (mục tiêu cũng tán xạ tín hiệu comm).
- **Công thức/ý chính (abstract):** tổng quan coexistence/DFRC; đề xuất frame structure, pilot omni-directional cho target search + channel estimation.
- **Hạn chế:** không có RIS; kết quả chủ yếu phân tích/kiến trúc, abstract không nêu prototype.
- **Khoảng trống:** thêm RIS mô phỏng và lượng tử hóa pha vào bài toán DFRC.

### P19 — Liu et al. (2022) — `10.1109/jsac.2022.3156632`
- **Giả thiết:** ISAC cho 6G; xét tradeoff thông tin–cảm biến, waveform và xử lý thu.
- **Công thức/ý chính (abstract):** tổng quan lý thuyết thông tin, tradeoff vật lý, tích hợp comm-assisted sensing và sensing-assisted comm.
- **Hạn chế:** bài survey; không có RIS/FPGA hay số đo cụ thể.
- **Khoảng trống:** định vị đề tài trong hướng hardware-aware RIS-ISAC.

### P20 — Liu et al. (2021) — `10.1109/tsp.2021.3135692`
- **Giả thiết:** MIMO beamforming cho radar point/extended target và multi-user comm; ràng buộc SINR người dùng.
- **Công thức/ý chính (abstract):** tối thiểu CRB; closed-form cho single-user; SDR cho multi-user và chứng minh global optimum (theo abstract).
- **Hạn chế:** không có RIS, không nêu OFDM, không có hiện thực FPGA.
- **Khoảng trống:** thay beamforming MIMO bằng RIS pha rời rạc và kiểm chứng fixed-point/RTL.

### P21 — Baquero Barneto et al. (2019) — `10.1109/tmtt.2019.2930510`
- **Giả thiết:** OFDM radar full-duplex dùng LTE/5G NR; có subcarrier trống và self-interference TX–RX.
- **Công thức/ý chính (abstract):** nội suy miền tần số cho subcarrier trống; khảo sát TX–RX isolation; mô phỏng và đo target detection/range/velocity.
- **Hạn chế:** không có RIS; xử lý full-duplex và thử nghiệm đo, không báo tài nguyên FPGA/độ trễ chu kỳ.
- **Khoảng trống:** chuỗi OFDM-ISAC trên FPGA với RIS mô phỏng và đo cycle counter.

## 4. RIS + ISAC / sensing

### P22 — Wang et al. (2024) — `10.1109/tsp.2024.3498861`
- **Giả thiết:** AP-IRS-target-IRS-AP NLOS, phát chuỗi pulse OFDM đều; IRS có hai illumination pattern.
- **Công thức/ý chính (abstract):** biểu diễn echo hai pha thành tensor bậc 3, CP decomposition ước lượng DOA, Doppler, delay; giải scaling ambiguity.
- **Hạn chế:** mô phỏng; không nêu pha rời rạc 1–2 bit; chưa có phần cứng.
- **Khoảng trống:** gần nhất với OFDM + IRS sensing; thiếu thiết kế pha rời rạc thân thiện FPGA và đo trễ.

### P23 — Song et al. (2023) — `10.1109/tsp.2023.3280715`
- **Giả thiết:** IRS hỗ trợ NLoS sensing, AP đa anten, IRS ULA; point target (DoA) và extended target (response matrix).
- **Công thức/ý chính (abstract):** dẫn xuất CRB; tối ưu transmit beamforming + reflective beamforming bằng AO/SDR/SCA; extended target có closed-form.
- **Hạn chế:** mô phỏng; pha liên tục (không nêu lượng tử hóa); không có FPGA/OFDM.
- **Khoảng trống:** cần so sánh CRB với pha 1–2 bit và chi phí phần cứng.

### P24 — Shao et al. (2022) — `10.1109/jsac.2022.3155546`
- **Giả thiết:** IRS self-sensing: controller phát probing signal, thu direct echo và IRS-reflected echo tại sensor gắn IRS; target gần IRS.
- **Công thức/ý chính (abstract):** dùng MUSIC ước lượng góc; tối ưu reflection để tối đa công suất echo; dẫn xuất CRB MSE góc.
- **Hạn chế:** mô phỏng/kiến trúc; không nêu OFDM, pha rời rạc hay FPGA.
- **Khoảng trống:** kiến trúc RIS tự cảm biến cần mô hình hóa phần cứng điều khiển pha.

### P25 — Aubry et al. (2021) — `10.1109/tvt.2021.3102315`
- **Giả thiết:** RIS cho radar surveillance N-LOS, xét clutter noise/pulse-limited/beamwidth-limited/volume.
- **Công thức/ý chính (abstract):** radar equation có hiệu ứng RIS, radar timeline, data acquisition, phân giải range/azimuth/Doppler; đánh giá bằng mô phỏng số.
- **Hạn chế:** không có OFDM/waveform cụ thể, không có RIS rời rạc/FPGA; chỉ mô phỏng.
- **Khoảng trống:** mô hình mức A cần gắn với chuỗi OFDM số và tài nguyên FPGA.

### P26 — Buzzi et al. (2021) — `10.1109/lsp.2021.3089085`
- **Giả thiết:** radar được RIS hỗ trợ tạo echo phụ; RIS gồm phần tử phản xạ nhỏ điều chỉnh pha; xét radar/RIS gần và xa nhau.
- **Công thức/ý chính (abstract):** phân tích lý thuyết detection và beampattern, minh họa độ lợi detection.
- **Hạn chế:** không nêu OFDM, không có pha rời rạc/FPGA, không có đo thực.
- **Khoảng trống:** cần đánh giá detection trong chuỗi OFDM-ISAC số.

### P27 — Sankar et al. (2021) — `10.1109/spawc51858.2021.9593143`
- **Giả thiết:** RIS hỗ trợ DFRC mmWave, phân hoạch phần tử RIS cho sensing và comm; mục tiêu + người dùng.
- **Công thức/ý chính (abstract):** codebook phân cấp đa tầng định vị mục tiêu, chọn số lần phát mỗi beam theo xác suất lỗi; đánh giá spectral efficiency.
- **Hạn chế:** mô phỏng; không nêu pha rời rạc/FPGA; không có OFDM.
- **Khoảng trống:** codebook phần tử rời rạc có thể là hướng thuật toán thân thiện FPGA.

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
- **Giả thiết:** tutorial RIS-ISAC ở mmWave/THz; nhấn mạnh lợi ích khi kênh sensing và comm coupled, RIS điều khiển coupling.
- **Công thức/ý chính (abstract):** tổng quan mô hình tín hiệu và xử lý; không nêu công thức chi tiết trong abstract.
- **Hạn chế:** tutorial; không có prototype/hardware.
- **Khoảng trống:** chưa có kiến trúc phần cứng đo tài nguyên/độ trễ.

### P31 — Sankar et al. (2023) — `10.1109/twc.2023.3313938`
- **Giả thiết:** RIS hỗ trợ ISAC; một RIS hoặc hai RIS; precode comm symbols và radar waveform; user + target.
- **Công thức/ý chính (abstract):** thiết kế beamforming/reflection pattern bằng alternating optimization; ràng buộc SINR, tối đa worst-case target illumination.
- **Hạn chế:** mô phỏng; pha liên tục (không nêu lượng tử hóa); không có FPGA.
- **Khoảng trống:** cần đánh đổi với pha rời rạc và tài nguyên số.

### P32 — Xing et al. (2023) — `10.1109/tcomm.2023.3244246`
- **Giả thiết:** RIS-ISAC có target kích thước hữu hạn; xác suất phát hiện dẫn xuất theo illumination power; đề xuất UDR.
- **Công thức/ý chính (abstract):** maximize SNR UE dưới ràng buộc detection probability; AO, bisection, Rayleigh quotient, Charnes–Cooper, SCA; phân tích complexity.
- **Hạn chế:** mô phỏng; pha liên tục; không có FPGA/OFDM.
- **Khoảng trống:** UDR/detection probability có thể là metric bổ sung, nhưng mức A ưu tiên rate–CRB.

### P33 — Wang et al. (2021) — `10.1109/tvt.2021.3122889`
- **Giả thiết:** RIS-ISAC dùng waveform constant-modulus và **phase shift rời rạc**; ràng buộc CRB cho DOA.
- **Công thức/ý chính (abstract):** tối thiểu MUI dưới ràng buộc CRB; AO + hai sơ đồ pha rời rạc; kết quả cho thấy lượng tử hóa vừa phải gần với pha liên tục.
- **Hạn chế:** mô phỏng; abstract không nêu số bit cụ thể; không có FPGA/OFDM.
- **Khoảng trống:** đây là neo trực tiếp cho thuật toán pha rời rạc; mức A thêm OFDM, fixed-point, RTL và đo độ trễ.

### P34 — Yu et al. (2023) — `10.1109/tcomm.2023.3332856`
- **Giả thiết:** active RIS (khuếch đại) hỗ trợ ISAC; DFRC BS; QoS comm và công suất phát BS/RIS.
- **Công thức/ý chính (abstract):** maximize radar SINR; MM + SDR; phân tích scaling theo số phần tử và deployment active RIS.
- **Hạn chế:** mô phỏng; không có ràng buộc pha rời rạc/FPGA.
- **Khoảng trống:** mức A dùng passive RIS mô phỏng; active RIS ngoài phạm vi để giữ tài nguyên.

### P35 — Zhong et al. (2023) — `10.1109/lsp.2023.3242554`
- **Giả thiết:** MIMO ISAC downlink có RIS; chung thiết kế waveform và passive beamforming.
- **Công thức/ý chính (abstract):** maximize radar SINR + giảm MUI; block coordinate descent, element-wise closed-form, Dinkelbach-ECF.
- **Hạn chế:** mô phỏng; không nêu pha rời rạc/OFDM/FPGA.
- **Khoảng trống:** ECF từng phần tử gần với coordinate descent thân thiện FPGA; cần lượng tử hóa+bit-exact.

### P36 — Hua et al. (2023) — `10.1109/twc.2023.3280179`
- **Giả thiết:** IRS bảo mật ISAC, target có thể là eavesdropper; CSI hoàn hảo hoặc không hoàn hảo/vị trí target bất định.
- **Công thức/ý chính (abstract):** tối đa sensing beampattern gain dưới ràng buộc leakage/SINR; penalty-based, Lagrange duality, MM; robust cho CSI lỗi.
- **Hạn chế:** mô phỏng; pha liên tục; không có FPGA.
- **Khoảng trống:** bảo mật ngoài trọng tâm mức A; không đưa vào RQ.

### P37 — Zhu et al. (2024) — `10.1109/twc.2024.3384501`
- **Giả thiết:** active RIS-empowered ISAC, target bị che chắn, ước lượng DoA.
- **Công thức/ý chính (abstract):** tối ưu precoding BS + active RIS reflection để tối thiểu CRB dưới ràng buộc SINR comm; AO, SDR, MM.
- **Hạn chế:** mô phỏng; pha không lượng tử hóa; không có FPGA/OFDM.
- **Khoảng trống:** mức A giữ passive RIS; CRB DoA vẫn là metric tham chiếu.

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
- **Giả thiết:** uplink localization với BS + nhiều RIS, pilot tuần tự; active sensing chọn sensing vector theo quan sát.
- **Công thức/ý chính (abstract):** LSTM + DNN nối state vector tới beamforming/reflection và ước lượng vị trí.
- **Hạn chế:** mô phỏng; học sâu khó đưa lên FPGA mức A; không nêu OFDM.
- **Khoảng trống:** mức A tránh ML; dùng thuật toán xác định nhẹ.

### P41 — Elzanaty et al. (2021) — `10.1109/tsp.2021.3101644`
- **Giả thiết:** near-field, một gNB + RIS, localization/orientation của UE; synchronous/asynchronous.
- **Công thức/ý chính (abstract):** dẫn xuất CRLB và đề xuất phase profile closed-form theo SNR.
- **Hạn chế:** lý thuyết/giới hạn; không có FPGA, không nêu OFDM.
- **Khoảng trống:** CRLB là tham chiếu cho metric định vị mức A.

### P42 — Tishchenko et al. (2025) — `10.1109/comst.2024.3519785`
- **Giả thiết:** khảo sát multi-functional/hybrid RIS (MF-RIS) cho ISAC và radar–comm coexistence.
- **Công thức/ý chính (abstract):** tổng quan ứng dụng, thách thức triển khai MF-RIS.
- **Hạn chế:** survey; không có prototype/đo FPGA.
- **Khoảng trống:** khảo sát mới nhất xác nhận thiếu nền tảng thực nghiệm mở.

### P43 — Zhu et al. (2024) — `10.1109/jiot.2024.3421319`
- **Giả thiết:** IRS hỗ trợ ISAC mmWave: radar subsystem + comm subsystem, nhiều target, nhiều user.
- **Công thức/ý chính (abstract):** radar covariance closed-form; tối ưu comm beamforming + IRS phase bằng AO, quadratic transform, MM, complex circle manifold.
- **Hạn chế:** mô phỏng; không nêu pha rời rạc/FPGA/OFDM.
- **Khoảng trống:** cần mô hình kênh OFDM và hiện thực số.

### P44 — Yang et al. (2025) — `10.1109/lcomm.2025.3562748`
- **Giả thiết:** RIS-ISAC bảo mật, target đồng thời là eavesdropper; tối thiểu worst-case CRB 2D DoA.
- **Công thức/ý chính (abstract):** joint transmit beamforming + RIS phase dưới ràng buộc SINR user/eavesdrop; penalty dual decomposition.
- **Hạn chế:** mô phỏng; không nêu pha rời rạc/FPGA; abstract không nêu OFDM.
- **Khoảng trống:** bảo mật ngoài mức A; CRB 2D vẫn tham chiếu.

### P45 — He et al. (2022) — `10.1109/jsac.2022.3155507`
- **Giả thiết:** hai RIS hỗ trợ communication–radar coexistence, giảm mutual interference.
- **Công thức/ý chính (abstract):** tối ưu beamforming RIS/radar; PDD, BCD, closed-form cho trường hợp công suất radar lớn/nhỏ.
- **Hạn chế:** mô phỏng; không nêu pha rời rạc/FPGA/OFDM.
- **Khoảng trống:** đối tượng hai RIS ngoài phạm vi mức A (một RIS mô phỏng).

## 5. OFDM / testbed / FPGA

### P46 — Yang et al. (2020) — `10.1109/tcomm.2020.2981458`
- **Giả thiết:** hệ thống OFDM frequency-selective có IRS; CSI ước lượng qua pilot; nhóm phần tử IRS dùng chung hệ số phản xạ.
- **Công thức/ý chính (abstract):** giao thức channel estimation giảm overhead; tối ưu power allocation + hệ số phản xạ theo nhóm xen kẽ; maximize rate.
- **Hạn chế:** chỉ communication, không sensing; mô phỏng; chưa nêu ràng buộc pha rời rạc/FPGA.
- **Khoảng trống:** giao thức/nhóm phần tử hữu ích cho thiết kế điều khiển shift-register, nhưng cần thêm ISAC và đo độ trễ.

### P47 — Zhou et al. (2026) — `10.1109/jiot.2026.3710751` (OpenISAC)
- **Giả thiết:** nền tảng OFDM-ISAC thời gian thực mã nguồn mở; monostatic và bistatic delay–Doppler; dùng USRP (B200/X400), OTA sync tùy chọn.
- **Công thức/ý chính (abstract):** baseband C++ + Python interface + UHD; stream dữ liệu sensing sang Python; hỗ trợ continuous-wave, tham số OFDM linh hoạt.
- **Hạn chế:** không có RIS; chạy host PC/SDR, không phải FPGA với cycle counter; abstract không nêu URL repo.
- **Khoảng trống:** là baseline open-source cho OFDM-ISAC; đề tài mức A khác ở RIS mô phỏng + RTL/FPGA bit-exact đo trễ.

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
- **Giả thiết:** xử lý FFT cho radar FMCW, memory-based FFT hỗ trợ chiều dài 64–4096; dùng floating-point để tránh suy giảm fixed-point (theo abstract).
- **Công thức/ý chính (abstract):** tích hợp windowing, accumulation, magnitude/phase; tốn 1,69× tài nguyên nhưng thời gian ngắn hơn 7,32× so với chỉ FFT.
- **Hạn chế:** FMCW không phải OFDM; không có RIS/ISAC; dùng floating-point nên không phải bit-exact integer.
- **Khoảng trống:** nhắc rằng mức A cần tự chứng minh bit-width fixed-point thay vì dùng floating-point.
