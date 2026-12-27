# Mô hình hệ thống và phát biểu bài toán (T3.1–T3.9)

> Giả định khởi điểm lấy từ `PLAN.md` mục 0.5; các giá trị có **[Giả định]** được chốt tại T3.1–T3.2 và có thể đổi khi có kết quả. Đây là mô hình mức A: mô phỏng, không RF (L1), RIS là mô hình (L2), không ADC/DAC thực (L3), độ trễ không gồm chuyển trạng thái RIS (L4). Ký hiệu thống nhất với ADR-002 (RQ1–RQ4, C1–C3).

## T3.1 — Hình học 3D và hệ tọa độ

- **Hệ tọa độ:** trục x theo hướng đông, y theo hướng bắc, z thẳng đứng lên trên. Gốc tại chân cột BS.
- **Vị trí:** BS `p_B = (0, 0, h_B)`; RIS `p_R = (x_R, y_R, h_R)` với mặt phẳng RIS vuông góc trục y (pháp tuyến `n = (0, 1, 0)`); người dùng `p_U`; mục tiêu radar `p_T`.
- **Khoảng cách:** `d_1 = ||p_R − p_B||` (BS–RIS), `d_2 = ||p_U − p_R||` (RIS–UE), `d_T = ||p_T − p_R||` (RIS–mục tiêu).
- **Góc:** phương vị φ và độ cao θ từ RIS tới điểm khác: `φ = atan2(Δy, Δx)`, `θ = asin(Δz/d)`.
- **Điểm chọn ban đầu [Giả định]:** `h_B = 10 m`, `p_R = (20, 30, 5) m`, `p_U = (40, 60, 1,5) m`, `p_T = (25, 45, 1,5) m`. Các điểm này chỉ dùng để minh họa; số liệu thật chốt khi chạy mô phỏng.

## T3.2 — Mô hình tín hiệu truyền thông

Tham số khởi điểm [Giả định, chốt tại T3.2]: tần số sóng mang `f_c = 5,8 GHz` (λ ≈ 5,17 cm), khoảng cách subcarrier `Δf = 30 kHz`, số subcarrier `K = 1024`, băng thông `B = K·Δf = 30,72 MHz` (khớp khoảng 20–40 MHz và nhất quán với lưu ý của PLAN mục 0.5), số ký hiệu OFDM mỗi khung `M = 128`, RIS `N = 64` phần tử (8×8), `b` bit pha.

Kênh hiệu dụng tại subcarrier k (theo PLAN, mục T3.2):

- `h_eff[k] = h_d[k] + g[k]^T diag(φ) h_t[k]`
- `h_t[k] ∈ C^N`: kênh BS → RIS; `g[k] ∈ C^N`: kênh RIS → UE; `h_d[k]`: kênh trực tiếp BS → UE.
- Tín hiệu thu: `y[k,m] = h_eff[k] · x[k,m] + n[k,m]`, `n[k,m] ~ CN(0, σ²)`.

Pha RIS rời rạc: `φ_n ∈ F_b = { exp(j·2πl/2^b) : l = 0, …, 2^b − 1 }`, với `b = 1` hoặc `2` là phạm vi chính (RQ1). Biên độ `a_n ∈ [0, 1]` được giữ như biến tùy chọn (mặc định `a_n = 1`); một cell có hệ số `Γ_n = a_n e^{jθ_n}`.

Mô hình kênh là băng hẹp theo từng subcarrier, và trễ đa đường được bỏ qua trong trường hợp chuẩn (giả định, ghi rõ để T5 kiểm tra).

## T3.3 — Mô hình tín hiệu cảm biến (radar)

Phản xạ từ mục tiêu p với trễ `τ_p`, Doppler `f_D,p`, biên độ `α_p` cho ma trận quan sát:

`r[k,m] = Σ_p α_p · exp(−j2π k Δf τ_p) · exp(j2π m T_s f_D,p) · x[k,m] + c[k,m] + n[k,m]`

với `T_s = (1 + ν)/Δf`, `ν = 1/4` là tỉ lệ CP [Giả định], `c[k,m]` là clutter.

Tách hai đường:

- **Đường trực tiếp (direct path):** BS → mục tiêu → BS, khi có LOS. Khi mục tiêu bị vật cản chặn, đường này không tồn tại và chỉ còn đường qua RIS.
- **Đường qua RIS:** BS → RIS → mục tiêu → RIS → BS. Hệ số cascade là `α_RIS ∝ h_t^T diag(φ) g_T` với `g_T` là kênh RIS → mục tiêu.

**Giả thiết quan trọng (PLAN T3.3):** RIS được dùng để tạo thêm đường NLoS tới mục tiêu hoặc "nhìn" vật bị che. Mô hình này không xét đường bội nhiều lần giữa BS và RIS.

## T3.4 — Mô hình RIS tham số hóa

Mỗi cell có đáp ứng phức `Γ_n = a_n e^{jθ_n}` và các tham số đặt thành biến để sau này nạp số đo:

- Mô hình lý tưởng: `a_n = 1`, `θ_n ∈ F_b`.
- Sai số giả định: lệch pha ngẫu nhiên `δθ_n ~ U[−δ, δ]` với `δ` vài độ (biến `delta_deg`); suy hao biên độ `a_n = a_0` (biến `a0`).
- Mọi tham số đặt trong một file cấu hình, không viết cứng trong mã.

Tham khảo nguồn: mô hình cell có trở kháng điều khiển được và hệ số phản xạ như [P10] (Eq. 1–3, tr. 4); pha lượng tử 1–2 bit là đối tượng của RQ1.

## T3.5 — Metric và đơn vị

**Truyền thông**

- SNR hiệu dụng trên subcarrier k: `γ_k = |h_eff[k]|² P / σ²` (đơn vị: lần, hoặc dB = 10 log10 γ_k).
- Rate: `R = (1/K) Σ_k log2(1 + γ_k)` (đơn vị bit/s/Hz).
- BER (theo điều chế đã chọn) hoặc EVM (%) từ ký hiệu ước lượng.

**Cảm biến**

- RMSE của range, velocity, góc (đơn vị m, m/s, độ).
- Xác suất phát hiện `P_d` tại `P_fa` cố định (ví dụ `P_fa = 10^-6`, đơn vị không thứ nguyên).
- CRB lý thuyết cho trễ (đơn vị s²): `CRB_τ = 1 / (8π² β² γ_tot)`, với `β² = (1/K) Σ_k (f_k − f̄)²` (đơn vị Hz²) và `γ_tot` là tổng SNR trên khung.

**Phần cứng (Arty A7-100, `xc7a100t`)**

- Độ trễ: chu kỳ (số xung) và µs = chu kỳ / f_clk (đơn vị µs khi f_clk đơn vị MHz).
- Tần số xung nhịp: MHz (từ báo cáo timing của Vivado).
- Tài nguyên: LUT, FF, DSP, BRAM (số lượng).
- Công suất: W, **chỉ ước lượng từ Vivado** (L4).
- Thông lượng: khung/s.

## T3.6 — Phát biểu bài toán tối ưu

Biến: vector cấu hình `φ = (φ_1, …, φ_N)` với `φ_n ∈ F_b`.

**Bài toán**

`max_φ R(φ)` **s.t.** `CRB_τ(φ) ≤ η`, `φ_n ∈ F_b`, `n = 1…N`.

- `R(φ)` và `CRB_τ(φ)` được định nghĩa ở T3.5.
- `η` là ngưỡng CRB (đơn vị s²), chọn theo độ phân giải mục tiêu.

**Độ khó.** Miền tìm kiếm có `(2^b)^N` phần tử. Với `N = 64`, `b = 1` là `2^64 ≈ 10^19,27` cấu hình (`sim/t3_checks.py`); bài toán rời rạc này không lồi và được xếp vào loại NP-khó theo tổ hợp (ràng buộc `φ_n` rời rạc). Vì vậy cần thuật toán heuristic thân thiện với FPGA (codebook hoặc coordinate descent từng phần tử, theo C1 trong ADR-002), không dùng nghiệm chính xác.

## T3.7 — Tham chiếu lý thuyết để kiểm chứng mô phỏng

1. **Mất mát lượng tử hóa pha so với pha liên tục.** Với pha phân bố đều trên `2^b` mức, hệ số là `sinc²(π/2^b)`:

   | b (bit) | sinc²(π/2^b) (dB) |
   | --- | --- |
   | 1 | −3,92 |
   | 2 | −0,91 |
   | 3 | −0,22 |
   | 4 | −0,056 |

   Khớp báo cáo mục 1.4 (`chapters/ch01.tex`, ghi trong `PLAN.md`), làm giá trị đối chiếu cho T4.8. Số liệu này được kiểm tự động trong `tests/test_T3_model.py`.

2. **Phân giải và không mơ hồ.**
   - Phân giải khoảng cách: `c/(2B) = 4,88 m` (với `B = 30,72 MHz`).
   - Phân giải vận tốc: `λ/(2 M T_s) = 4,85 m/s` (với `M = 128`, `T_s = 41,67 µs`).
   - Giới hạn không mơ hồ: `R_max = c/(2Δf) ≈ 5,0 km`; `v_max = λ/(4 T_s) ≈ 310 m/s`.

3. **Ranh giới trường gần.** Với khẩu độ RIS `D = N_x · d_x = 8 · λ/2 = 0,207 m`, ranh giới `2D²/λ ≈ 1,65 m`. Mô hình trường xa chỉ dùng khi khoảng cách lớn hơn ranh giới này (công thức và điều kiện theo [P07], tr. 5).

4. **Suy hao cascade.** Suy hao tỉ lệ `(d_1 d_2)²` trong điều kiện trường xa, và với RIS lớn về điện có dạng tương tự với `(d_1 + d_2)²` ở vùng trường gần [P07], Eq. (4)–(6) và Eq. (14)–(15).

5. **CRB trễ** theo T3.5 là tham chiếu đối chiếu cho RMSE mô phỏng ở T4.

## T3.8 — Sơ đồ hệ thống và thang thời gian

- Sơ đồ BS–RIS–UE–mục tiêu: `paper/model/fig_system.tex` → `fig_system.pdf` (biên dịch bằng `pdflatex`).
- Thang thời gian (khung, ký hiệu OFDM, chuyển trạng thái RIS, coherence time): `paper/model/fig_timing.tex` → `fig_timing.pdf`.
- **Nhãn trong hình dùng tiếng Anh.** Môi trường biên dịch trên lab không có bộ mã T5 nên chữ tiếng Việt không hiển thị trong TikZ. Chú thích tiếng Việt sẽ đặt trong caption của bài báo khi có LaTeX template của dự án (`IEEEtran` chưa có trong repo).

## T3.9 — Danh sách hình lý thuyết và gán RQ

Tài liệu này là danh sách và bảng gán RQ theo `PLAN.md`; các hình F1–F7 vẽ sau, khi có số liệu mô phỏng ở T4.

| Hình | Nội dung | RQ | Nguồn lý thuyết |
| --- | --- | --- | --- |
| F1 | Suy hao cascade theo vị trí RIS, `∝ (d_1 d_2)^-2` | RQ1 | T3.7 mục 4 |
| F2 | Ranh giới trường gần `2D²/λ` theo kích thước RIS | RQ1 (phạm vi) | T3.7 mục 3 |
| F3 | Hàm mơ hồ delay–Doppler của chuỗi OFDM | RQ1 | T3.3 |
| F4 | Đáp ứng cell và mất mát `sinc²` theo số bit | RQ1, RQ2 | T3.4, T3.7 mục 1 |
| F5 | ICI khi RIS đổi trạng thái giữa các ký hiệu | RQ1, RQ3 | T3.2, T3.4 |
| F6 | Phân giải và không mơ hồ theo `B`, `Δf`, `M` | RQ1 | T3.7 mục 2 |
| F7 | CRB trễ theo SNR và băng thông | RQ1 | T3.5 |

Lưu ý: mất mát lượng tử hóa pha (F4) là **khác** với bit-width fixed-point (RQ2). Không dùng số của F4 để kết luận về RQ2.

## Giới hạn đã nêu

- Không đo RF (L1), RIS là mô hình (L2), không ADC/DAC thực (L3), độ trễ không gồm chuyển trạng thái RIS (L4).
- Chưa kiểm chứng bằng số liệu phần cứng; các tham số ở mục T3.1–T3.2 chưa qua mô phỏng.
