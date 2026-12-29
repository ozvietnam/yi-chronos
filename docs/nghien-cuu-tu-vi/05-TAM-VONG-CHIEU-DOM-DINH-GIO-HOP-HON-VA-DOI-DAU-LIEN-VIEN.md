# Đợt 5 — Tam Vòng Thiên–Địa–Nhân, Chiếu Đởm Kinh 1445, Định Giờ Sinh, Hợp Hôn & Đối Đầu Mù Liên Viện (`TN16–TN19`)

> **Nguồn số liệu tái lập 100%:** [so-lieu-dot-5.json](so-lieu-dot-5.json) · Kịch bản: [kiem_chung_dot_5.py](../../scripts/tu_vi_lab/kiem_chung_dot_5.py) · Kiểm thử: [test_kiem_chung_dot_5.py](../../tests/tu_vi_lab/test_kiem_chung_dot_5.py) (`12 passed`, `EXIT=0`, `9.86s`, `SEED = 20261231`, `MC_PERMS = 20.000`).
> **Nguyên tắc tôn trọng tác giả cổ thư (`ADR-0002`):** Mọi nhận định về *Toàn Thư*, *Trung Châu*, *Cụ Thiên Lương (Nghiệm Lý)*, *Cụ Nguyễn Phát Lộc (Tử Vi Hàm Số 1972)* và *Chiếu Đởm Kinh* đều được trình bày như **kinh nghiệm cổ nhân có xác suất đúng/gần đúng**, tách bạch rõ **bất biến toán học / lỗi chép mã** với **giả thuyết thực nghiệm chưa đủ lực thống kê ở cỡ mẫu nhỏ**.

```mermaid
flowchart LR
    TN16["TN16: Tam Vòng & Hàm Số<br/>16 bất biến 0% · 112/119 khớp"] --> D5["Kết Luận Đợt 5<br/>(Chuẩn ADR-0002)"]
    TN17["TN17: Chiếu Đởm & Hỏa–Linh<br/>NMI=0.0067 · Giải mã q3:10102"] --> D5
    TN18["TN18: Định Giờ & Hợp Hôn<br/>Oracle 100% · Barnum đôi 95.92%"] --> D5
    TN19["TN19: Đối Đầu Mù N=100<br/>0/6 qua Bonferroni · Bắt bẫy Can năm"] --> D5
    D5 --> D6["Đợt 6: Cỡ mẫu N >= 530<br/>(Phát hiện AUROC >= 0.60, lực 80%)"]
```

---

## 1. `TN16` — Đại số Tam Vòng Thiên–Địa–Nhân, `5 Bậc Tuổi`, `Thân Cư` & `119` luật `Tử Vi Hàm Số`

1. **Lưới khóa Tam Vòng trên toàn không gian `518.400` lá (`17.280` lớp tương đương × `30` ngày):**
   - `60` năm Hoa Giáp đều thỏa **`Lộc Tồn` bị `Kình–Đà` giáp cung (`60/60 = 100%`)**; `4/60` năm trùng `Lộc Tồn == Thái Tuế`; `16/60` năm `Lộc Tồn` nằm trong tam phương tứ chính (`TPTC`) của `Thái Tuế`.
   - `Thân Cư` phân bố **đều tuyệt đối** qua 6 cung (*Mệnh, Phu Thê, Phúc Đức, Quan Lộc, Thiên Di, Tài Bạch*): mỗi cung **`86.400 / 518.400`** lá (`1/6`).
   - **Xác nhận bất biến `Mộc Dục` × `Lộc Tồn` theo giới tính:**
     - **Nam:** `Mệnh == Mộc Dục ∩ Lộc Tồn ∈ TPTC = 0 / 259.200` (`0.00%`).
     - **Nữ:** `Mệnh == Mộc Dục ∩ Lộc Tồn ∈ TPTC = 8.640 / 259.200` (`3.33%`).
   - Tổng cộng có **`16` bất biến `0%`** giữa `(giới tính, sao Tràng Sinh tại Mệnh, vị trí Lộc Tồn)` và **`0` bất biến `100%`** trên bộ 4 quan hệ đã quét *(ví dụ thêm: Nữ `Dưỡng ∩ Lộc Tồn ∈ TPTC = 0/21.600`; cả Nam và Nữ đều có `Dưỡng`, `Mộ`, `Mộc Dục`, `Đế Vượng` không bao giờ đồng cung `Lộc Tồn` — `0/21.600`)*.
2. **Kiểm định *Cụ Thiên Lương* (`bac_tuoi.py`, `tam_hop_loc.py`) trên `60` Hoa Giáp:**
   - **5 Bậc Tuổi:** phân phối **đều hoàn hảo `12 / 12 / 12 / 12 / 12`** (`χ² = 0.0`, `p = 1.0`) — không có hiện tượng lệch nền ở cấp độ năm sinh.
   - **Tam Hợp Lộc:** đúng **`12 / 60 = 20.0%`** tuổi thuộc nhóm *"hưởng Lộc Tồn"* theo định nghĩa sách.
3. **Kiểm toán `122` luật `data/tu_vi/ham_so_han.json` (*Cụ Nguyễn Phát Lộc 1972*, gồm `119` luật ban đầu + `3` luật `quan_phu` `30120–30122` từ `PR #183`) & `20` đính chính:**
   - Cú pháp sạch **`0` lỗi phân tích** (`43` sao; `77` câu thường, `44` gắn cờ `benh_nang`, `1` gắn cờ `loi_che`); tỷ lệ khớp trung bình **`39.50%`**.
   - Trên **`720` lá quét trải đều 60 Hoa Giáp × 12 giờ**: **`115 / 122` luật khớp**, còn **`7` luật `0` hit** (ứng viên `UNSAT` — cần soát lại bản gốc/quy ước `hoi:`): `30008`, `30009` (*Vũ Khúc hội Cự Môn*), `30046` (*Thái Âm hội Cự Môn nữ*), `30084` (*Long Trì*), `30089` (*Thai hội Mộc Dục*), `30094` (*Thiên Hỉ*), `30117` (*Thiên Sứ hội Tang Môn & Bạch Hổ*).
   - Tệp [sua_cung_ham_so.json](../../data/tu_vi/sua_cung_ham_so.json) ghi nhận **`20` đính chính thật** (`7` `dong` + `13` `y`), chủ yếu do khâu dọn chữ cũ tự nối nhầm tên cung viết tắt (*"Ở DI"* → *"Điền Trạch"* thay vì *"Thiên Di"*).

---

## 2. `TN17` — Cầu nối `Chiếu Đởm Kinh 1445` ↔ `Toàn Thư`, `3` lối `Hỏa–Linh` & `101` dị bản

1. **Đối chiếu `Chiếu Đởm Kinh` (`18` Phi Tinh, đảo Âm–Dương) với `Toàn Thư` (`17.280` lớp):**
   - `Chiếu Đởm Kinh` tạo đúng **`1.728` cấu hình độc nhất** (`10.75489 bits`).
   - Do cùng dùng giờ/tháng sinh nên địa chi Mệnh và chính tinh có **`NMI = 0.70887`**; **tuy nhiên**, điểm cát/hung thuận–nghịch cực tính tại Mệnh giữa hai hệ gần như **trực giao hoàn toàn**:
     - `NMI(điểm Chiếu Đởm, điểm Toàn Thư) = 0.0067`
     - `Spearman ρ = -0.00036`, `p_perm = 0.963102` (`20.000` hoán vị).
   - **Kết luận thẳng:** hai hệ chia sẻ khung lịch pháp (tháng/giờ) nhưng **không cùng trục chấm cát/hung**. Cần tiếp tục giữ cô lập hai hệ phái, cấm gộp chung điểm số.
2. **Giải mã dứt điểm nghi án `toan_thu_q3:10102` qua `3` lối an `Hỏa–Linh` (`1.440` tổ hợp):**

| Lối an | `Hỏa == Linh` đồng cung (`/1.440`) | Khớp tuyệt đối với *Trung Châu* | Đổi trạng thái *Tham–Hỏa / Tham–Linh* trên `518.400` lá |
|---|---:|---:|---:|
| **Trung Châu** *(đếm thuận)* | **`0`** | `100.00%` | `0.00%` *(tỷ lệ gốc `16.67%`)* |
| **Toàn Thư Q2 tr.69** *(không đếm giờ)* | **`0`** | `8.33%` | **`28.33%`** |
| **Phần lớn sách Việt / Tân Biên** *(đếm ngược chiều)* | **`120`** | `16.67%` | **`13.15%`** |

   - **Phát hiện quan trọng:** Câu `toan_thu_q3:10102` (*Hỏa–Linh đồng cung*) **không phải vô lý trong mọi phái** — nó `UNSAT` ở *Trung Châu* và *Toàn Thư Q2 tr.69*, nhưng **có thật ở `120 / 1.440` (`8.33%`) tổ hợp theo lối sách Việt (đếm ngược chiều)**.
3. **Phân loại định lượng `101` dị bản *Toàn Thư* ([di_ban_toan_thu.json](../../data/tu_vi/di_ban_toan_thu.json): `28` Q1 + `73` Q2):**
   - Chính tả / dấu câu / chữ gần hình: **`48`** (`47.5%`, vd. `眼有高低` → `限有高低`).
   - Thêm/bớt điều kiện sao chế hóa: **`17`** (`16.8%`, vd. `流年最忌` → `遇杀无制,乃流年最忌`).
   - Sai Can-Chi / cung vị: **`14`** (`13.9%`, vd. `甲子辰` → `申子辰`, `丙戌人` → `丙戊生人`).
   - Sai/lệch tên sao: **`14`** (`13.9%`, vd. `天府、天梁` → `天府天相`).
   - **Sai Ngũ hành sao: `7`** (`6.9%`, vd. `廉贞水` → `廉贞火`, `贪狼火` → `贪狼木`).
   - Khuyết chữ mộc bản: **`1`** (`1.0%`, `戌□` → `戊己`).

---

## 3. `TN18` — Toán học `Định Giờ Sinh` (`tim_gio.py`) & `10.000` cặp `Hợp Hôn` (`hop_hon.py`)

1. **Phép phối kiểm giờ sinh (`tim_gio.py`, `N = 200` hồ sơ giả lập `1965–1985`, entropy nền `12` giờ = `3.58496 bits`):**

| Kịch bản | Chế độ trả lời | Câu hỏi TB | Entropy còn lại (bits) | `Top-1` đúng | `Top-2` đúng | Tự tin (`nghiêng/rõ`) | Tự tin nhưng **sai** |
|---|---|---:|---:|---:|---:|---:|---:|
| Chưa biết giờ (`12` giờ) | `Oracle` *(khớp 100% sách)* | `11.97` | `3.03163` | **`100.0%`** | `100.0%` | `0.0%` | `0.0%` |
| Chưa biết giờ (`12` giờ) | `Nhiễu 20%` | `11.97` | `3.20159` | **`94.5%`** | `99.0%` | `0.0%` | `0.0%` |
| Chưa biết giờ (`12` giờ) | `Ngẫu nhiên` | `11.97` | `3.55208` | `9.5%` | `16.5%` | `0.0%` | `0.0%` |
| Sát ranh (`2` giờ) | `Oracle` | `11.46` | `0.48543` | **`100.0%`** | `100.0%` | `100.0%` | `0.0%` |
| Sát ranh (`2` giờ) | `Nhiễu 20%` | `11.46` | `0.67951` | **`100.0%`** | `100.0%` | `91.5%` | `0.0%` |
| Sát ranh (`2` giờ) | `Ngẫu nhiên` | `11.46` | `1.16558` | `54.5%` | `83.0%` | `30.0%` | **`10.5%`** |

   - **Điểm mạnh thật của mã hiện tại:** dưới chính mô hình chấm của sách, `12` câu hỏi tách được gần như song ánh cả `12` giờ sinh và giữ rào chắn thận trọng rất tốt (`0%` tự tin sai dưới nhiễu `20%` ở cả 2 kịch bản; chỉ xuất hiện `10.5%` khi trả lời hoàn toàn ngẫu nhiên ở bài 2 giờ).
   - **Giới hạn cần nhắc người dùng:** con số `94.5%–100%` ở trên đo **độ tách nội tại của mô hình**, **chưa** chứng minh các câu hỏi tính cách/vai anh em tương ứng với xác suất thực tế ngoài đời (`false_positive` nếu người dùng chịu hiệu ứng *Barnum* tự gật đầu theo câu hỏi). Ngoài ra, **phương pháp 2 (đỉnh đầu trẻ nhỏ, 3 nhóm)** về lý thuyết thông tin chỉ giảm tối đa `log2(3) = 1.58496 bits`, còn **`2.000 bits` (`4` giờ/nhóm)** không thể phân biệt.
2. **Kiểm định `10.000` cặp Nam × Nữ ngẫu nhiên trên `hop_hon.py`:**
   - Điểm tổng tập trung hẹp: **TB = `58.51`**, độ lệch chuẩn **`7.97`** (`p10 = 48.0`, `p50 = 58.0`, `p90 = 69.0`).
   - Phân bố 4 mức: *"Tương ứng cao"* chỉ **`0.30%`**, *"Khá"* `37.02%`, *"Vừa"* **`54.44%`**, *"Cần dụng công nhiều"* `8.24%`.
   - **Cảnh báo `Dual Barnum` cực mạnh:** **`95.92%` (`9.592 / 10.000`) cặp ngẫu nhiên nhận ĐỒNG THỜI cả lời khen (`khoa_duyen`) lẫn lời nhắc (`cho_phai_giu`).**
   - **Thành phần chi phối phương sai điểm tổng (`r` Pearson):** `truc_cuong_nhu` chiếm áp đảo **`0.85802`**, `tu_vi` `0.33431`, `bat_tu` `0.33375`, `con_cai` `0.23859`, còn **`ha_lac = 0.0` (điểm hằng số `50`, chưa tác động thật vào công thức điểm)**.
   - **Độ mong manh theo giờ sinh (`1.000` cặp):** lệch `+1` canh giờ ở một người làm **`45.8%`** cặp **nhảy bậc hợp** và **`25.6%`** cặp **lật cờ `ung_nhau`**.

---

## 4. `TN19` — Đối đầu mù Liên Viện (`Tử Vi` vs `Bát Tự` vs `Song Phái 50D`) trên `N = 100`

Sử dụng đúng tập `100` nhân vật lịch sử công cộng của `yi-bat-tu` (`50 van_nghe` / `50 quan_chinh_khoa`, `91` có giờ ghi chép, `max_death_year = 2014`, `20.000` hoán vị, `Bonferroni × 6`, **`α_Bonf = 0.001667`**):

| Mã phép thử | Nội dung đo mù | Thống kê chính | `p_raw` | `p_Bonf (×6)` | Kết luận |
|---|---|---:|---:|---:|---|
| `L1` (`Tử Vi`) | Chỉ số cổ điển Văn tinh vs Võ–Quý (`N=100`) | `AUROC = 0.5166` | `0.39153` | `1.0` | **BÁC BỎ** |
| `L2` (`Tử Vi`) | Giờ ghi chép thật vs TB `11` giờ sai (`N=91`) | `Δ = -0.49201` (`39+ / 52-`) | `0.300335` | `1.0` | **BÁC BỎ** |
| `L3` (`Tử Vi`) | Vận hạn *Trung Châu* `peak` vs `adverse` (`N=91`) | `Δ = -0.07692` (`20+ / 23- / 48=`) | `0.515574` | `1.0` | **BÁC BỎ** |
| `L4` (`Tử Vi`) | `119` luật *Tử Vi Hàm Số* `peak` vs `adverse` (`N=91`) | `Δ = +0.23077` (`45+ / 36- / 10=`) | `0.622019` | `1.0` | **BÁC BỎ** |
| `L5` (`Tử Vi`) | `Ridge LOOCV 25D` phân loại lĩnh vực (`N=100`) | `AUROC = 0.412` (`acc=0.43`) | `0.79876` | `1.0` | **BÁC BỎ** |
| `L6` (`Song Phái`) | `Ridge LOOCV 50D` (`TV 25D + BT 25D`, `N=100`) | `AUROC = 0.712` (`acc=0.66`) | `0.00205` | `0.012299` | **BÁC BỎ** |
| *Đối chiếu `yi-bat-tu`* | `M1` (đỉnh vs biến cố) / `M6 Ridge 25D` | `Δ = -0.12292` / `AUROC = 0.6212` | `0.1076` / `0.0228` | `0.64587` / `0.136793` | **BÁC BỎ** |

### Bài học phương pháp luận lớn nhất Đợt 5 — Phanh phui "Ảo ảnh `AUROC = 0.712–0.756`"
Ngay khi thấy `L6 (Song Phái 50D)` vọt lên `AUROC = 0.712`, em chạy **phân rã theo từng trụ (`pillar ablation`)** và bắt được **bẫy nhiễu chọn mẫu theo Can năm** trong tập `N = 100`:
- `BT_25D_local` (bản proxy đơn giản): **`0.7556`** → `Song Phái 50D`: **`0.712`** *(bị `Tử Vi 25D = 0.412` làm **giảm** chứ không bổ trợ)*.
- Chỉ **`YEAR_10` (Can–Chi năm sinh)**: **`0.6908`** (`Kim/Thủy` vs `Mộc/Hỏa`: `van_nghe 29 vs 7`, `quan_chinh 19 vs 20`, **`p_Fisher = 0.007521`**).
- Chỉ **`MONTH_10`**: **`0.4588`** · Chỉ **`DAY_10`**: **`0.5060`** · Chỉ `birth_year` tuyến tính: `0.5308`.
- **Kết luận thẳng thắn:** đây là **bằng chứng kinh điển** cho thấy trên cỡ mẫu `N = 100`, chỉ cần một độ lệch ngẫu nhiên của chữ số cuối năm sinh (`mod 10`) cũng tạo ra ảo ảnh `AUROC > 0.70` nếu không chạy phân rã từng trụ!

### Giới hạn lực thống kê theo `ADR-0002` *(không đánh đồng "chưa đủ lực" với "chứng minh cổ nhân sai")*
Ở ngưỡng `α_Bonf = 0.01/6 = 0.001667` và lực `80%`:
- **`N = 40` (Đợt 3):** chỉ phát hiện được hiệu ứng rất mạnh **`AUROC >= 0.8684`**.
- **`N = 91` / `100` (Đợt 5):** chỉ phát hiện được **`AUROC >= 0.7425` / `0.7313`**.
- Nếu kinh nghiệm cổ nhân mang tín hiệu xác suất thật nhưng vừa phải (`AUROC = 0.65 / 0.60 / 0.55`), cần tối thiểu **`N = 236 / 530 / 2.119`** hồ sơ lịch sử sạch độc lập để kiểm định dứt điểm ở **Đợt 6**.

---

## 5. Bảng Tổng Kết 3 Cột cho CEO Anh Thắng

| [1] Đã chứng minh chắc chắn (Toán / Mã) | [2] Kinh nghiệm cổ nhân / Giả thuyết mở (Cần Đợt 6 `N >= 530`) | [3] Lỗi chép sách / Bão hòa Barnum / Cảnh báo sản phẩm |
|---|---|---|
| • **Nam `Mộc Dục ∩ Lộc Tồn TPTC = 0/259.200`** (Nữ `8.640/259.200`); tổng **`16` bất biến `0%`** trên lưới Tam Vòng.<br/>• `Thân Cư` đều tuyệt đối `86.400`/cung; `5 Bậc Tuổi` đều `12/12/12/12/12` (`p=1.0`).<br/>• Giải mã `toan_thu_q3:10102`: *Hỏa–Linh đồng cung* = `0` (Trung Châu/Toàn Thư) nhưng = **`120/1.440`** (sách Việt).<br/>• `Chiếu Đởm Kinh` trực giao điểm cát/hung với `Toàn Thư` (`ρ=-0.00036, NMI=0.0067`).<br/>• `tim_gio` tách tốt nội tại (`Oracle 100%`, `Nhiễu 20% = 94.5%`, `0%` tự tin sai). | • `115/122` luật *Tử Vi Hàm Số (1972)* khớp được trên lá thật (`L4 Δ = +0.23077`, còn mở do `MDE = 0.7425` ở `N=91`).<br/>• `101` dị bản *Toàn Thư* (trong đó `17` đổi điều kiện chế hóa, `7` sai Ngũ hành sao, `14` sai Can-Chi).<br/>• Đợt 6 cần mở rộng bộ lịch sử độc lập cân bằng Can năm (`>= 530` người) và **bắt buộc chạy `pillar ablation`**. | • **`hop_hon.py`**: `95.92%` cặp ngẫu nhiên dính cả khen lẫn nhắc (`Dual Barnum`), `ha_lac` hằng số `50` (`r=0.0`), lệch `+1` giờ làm **`45.8%`** cặp nhảy bậc hợp.<br/>• **`ham_so_han.json`**: `7/122` luật `0` hit (`30008, 30009, 30046, 30084, 30089, 30094, 30117`) cần rà lại nguyên văn.<br/>• **`TN19` bẫy Can năm**: `BT_25D_local = 0.7556` và `L6 = 0.712` là ảo ảnh chọn mẫu `mod 10` (`p_Fisher = 0.0075`), không phải sức dự báo thật. |
