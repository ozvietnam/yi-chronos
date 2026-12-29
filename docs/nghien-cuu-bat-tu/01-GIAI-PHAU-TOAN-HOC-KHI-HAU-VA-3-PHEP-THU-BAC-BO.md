# Báo Cáo Thực Chứng Đợt 1 — Giải Phẫu Toán Học, Khí Hậu & 3 Phép Thử Bác Bỏ Bát Tự / Tứ Trụ

- **Ngày thực hiện:** `2026-12-28` · **Viện:** `yi-bat-tu` (nhánh `agy/vien-bat-tu-thuc-chung`)
- **Dữ liệu số gốc (tái lập `EXIT=0`):** [so-lieu-dot-1.json](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/docs/nghien-cuu-bat-tu/so-lieu-dot-1.json)
- **Mã tái lập:** [kiem_chung_bat_tu_dot_1.py](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/scripts/bat_tu_lab/kiem_chung_bat_tu_dot_1.py) (`seed = 20261228`, `B = 20.000` lượt hoán vị, `44,23` giây)
- **Bộ kiểm chứng chéo:** [test_kiem_chung_bat_tu_dot_1.py](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_1.py)
- **Quy ước thiên văn:** Lịch thiên văn chuẩn `JPL DE440s` (`data/ephemeris/de440s.bsp`), múi giờ `UTC+7` cố định (bỏ qua đổi đồng hồ lịch sử `1943–1975` để đo thuần cơ học quỹ đạo Mặt Trời–Trái Đất).

---

## Tóm tắt điều hành (Đọc `<= 30` giây)

1. **Toán học & thiên văn (CHẮC):** Không gian hợp lệ khóa ở đúng **`518.400` bộ** (`18,9837 bit` — dung lượng thông tin tối đa). Định luật `Kepler` (quy luật quỹ đạo elip khiến Trái Đất chạy chậm mùa hạ, nhanh mùa đông) làm mùa Hạ dài hơn mùa Đông **`5,3669` ngày (`1,06054×`, `p = 3,83e-70`)**.
2. **Bẫy tỷ lệ nền (`Base Rate` — tỷ lệ xuất hiện sẵn trong toàn bộ dân số) (CHẮC):** Mỗi lá mang trung bình **`11,238`** trên `39` Thần sát; có tới **`17/39` sao (`43,6%`)** rơi vào vùng `>= 30%` dân số dễ gây ảo giác `Barnum` (ảo giác đọc lời chung chung tưởng nói riêng về mình).
3. **Đụng độ giữa 3 trường phái Dụng thần (CHẮC):** Trên `20.000` lá ngẫu nhiên theo lịch thật, `Phù ức` và `Điều hầu` chỉ trùng **`26,45%`** (`Cohen's κ = 0,0805` — mức đồng thuận ngoài ngẫu nhiên gần như bằng `0`), và **mâu thuẫn trực diện** (phái này gọi `Dụng`, phái kia gọi `Kỵ`) ở **`23,48%`** số lá. Cả `3` phái chỉ đồng thuận trọn vẹn **`17,12%`**.
4. **3 phép thử bác bỏ trên `386` lời bình *Trích Thiên Tủy* (`Monte Carlo 20.000` — mô phỏng xáo ngẫu nhiên `20.000` lần; `Bonferroni` — phạt ngưỡng chặt khi thử nhiều giả thuyết cùng lúc):**
   - `(H1)` Phù ức tuyến tính: **`BÁC BỎ`** (`201/386 = 52,07%`, `p_Bonf_4 = 1,0`).
   - `(H2)` Ngưỡng lật pha Cực vượng: **GIẢ THUYẾT MỞ** — có tín hiệu trong mẫu (`p_max_6 = 0,00095`, `p_Bonf_4 = 0,0038`), nhưng khi **kiểm chéo ngoài mẫu (`out-of-fold CV` — học mốc trên một phần lá rồi chấm mù trên phần lá chưa từng thấy)**, mốc tối ưu dồn về **`85%`** (không phải `80%` ở Vòng 8) và **`p_Bonf_4 = 0,023988`** (chưa qua ngưỡng chặt `0,01`).
   - `(H3)` Điều hầu Hàn–Noãn theo mùa: **`BÁC BỎ`** (thậm chí chạy ngược kỳ vọng: trùng `hanh_dau` chỉ khen `43,02%` vs `54,33%`, `p_Bonf_4 = 0,2688`).
   - `(H4)` Tương tác `Xung/Hợp/Hình/Hại` của Địa chi Đại vận với Nguyệt lệnh & Nhật chi: **`BÁC BỎ`** sau hiệu chỉnh (`min p_Bonf_8 = 0,114792`; gộp `Xung/Hình/Hại` bất kỳ: `52,31%` vs `53,16%`, `p = 0,9103`).

---

## Kiểm định nền: `JPL DE440s` đối chiếu `core/tiet_khi.py` (`sxtwl`)

- So sánh **`1.812` mốc tiết** (đầu 12 tháng Can Chi) trong `1900–2050`: sai lệch tuyệt đối trung bình **`15,77` giây**, trung vị **`13,76` giây**, bách phân vị 99 **`55,24` giây**, cực đại **`58,55` giây** (năm `2050`, `so_tiet_sxtwl = 23` — tiết Kinh trập).
- Kiểm chứng mốc ngày `Giáp Tý` (`1984-01-31` = index `0`): **`6/6` ngày khớp `0` sai lệch** với `sxtwl`.

---

## Thí nghiệm 1 — Không gian `518.400` bộ, `Kepler 2` & Bẫy tỷ lệ nền (`Base Rate`)

### 1.1. Phân bố độ dài 12 tháng tiết khí (`1900–2049`, `JPL DE440s`)

Do Định luật `Kepler 2` (vận tốc góc Trái Đất trên quỹ đạo elip chậm nhất quanh viễn điểm mùa hạ, nhanh nhất quanh cận điểm mùa đông):

| Mùa | Tổng ngày trung bình | Chi tháng dài nhất / ngắn nhất | Độ dài trung bình (ngày) |
|---|---|---|---|
| **Xuân** (`Dần–Mão–Thìn`) | `90,6944` | `Dần` / `Thìn` | `29,75640` / `30,72948` |
| **Hạ** (`Tỵ–Ngọ–Mùi`) | **`94,0154`** | `Ngọ` (dài nhất năm) | **`31,42981 ± 0,00432`** |
| **Thu** (`Thân–Dậu–Tuất`) | `91,8845` | `Thân` / `Tuất` | `31,11566` / `30,12479` |
| **Đông** (`Hợi–Tý–Sửu`) | **`88,6485`** | `Tý` (ngắn nhất năm) | **`29,46526 ± 0,00395`** |

- Chênh lệch tháng dài nhất vs ngắn nhất: **`1,96455` ngày (`1,06667×`)**.
- Chênh lệch mùa Hạ vs mùa Đông: **`5,3669` ngày (`1,06054×`)**.
- Kiểm định `χ²` (đo mức lệch so với giả thuyết 12 tháng đều nhau):
  - Tính trên đơn vị **canh giờ thật** (`657.444` điểm trong `1900–2049`): **`χ² = 358,51`**, **`p = 3,83e-70`** (chắc chắn tuyệt đối do cơ học thiên thể).
  - Tính trên tổng đơn vị **ngày** (`df = 11`): `χ² = 29,93`, `p = 0,001624` (bảo thủ hơn vì đơn vị đếm thô gấp `12` lần).

### 1.2. Có bao nhiêu trong `518.400` bộ **chưa từng xuất hiện** trong `150` năm?

Quét trọn vẹn từng canh giờ (`12` canh/ngày: `00:00, 02:00, ..., 22:00 UTC+7`):

| Cửa sổ lịch | Số ngày | Số canh giờ | Bộ chưa xuất hiện (`count = 0`) | Kỳ vọng ngẫu nhiên `Poisson` | Lệch năm Can Chi (`max/min`) | Tỷ lệ `Hạ/Đông` (canh giờ) |
|---|---:|---:|---:|---:|---:|---:|
| **`1900–2019`** (`120` năm = 2 chu kỳ 60) | `43.829` | `525.948` | **`129.922` (`25,0621%`)** | `187.952,1` (`36,2562%`) | **`1,0002×`** | `1,06059×` |
| **`1900–2049`** (`150` năm tròn) | `54.787` | `657.444` | **`67.565` (`13,0334%`)** | `145.842,8` (`28,1333%`) | **`1,5002×`** | `1,06047×` |
| **`1900–2050`** (`151` năm gộp 2 đầu) | `55.152` | `661.824` | **`65.489` (`12,6329%`)** | `144.615,8` (`27,8966%`) | **`1,5002×`** | `1,06048×` |

**Bóc tách 3 nguyên nhân (không đổ lỗi nhầm cho `Kepler`):**
1. **Cơ chế lịch tất định làm số bộ thiếu *ít hơn một nửa* ngẫu nhiên `Poisson`:** Ở `1900–2049`, `67.565` thấp hơn kỳ vọng ngẫu nhiên `145.842,8` tới **`78.277,8` bộ** (`count_histogram`: `0` lần: `67.565`; `1` lần: `250.169`; `2` lần: `194.723`; `3` lần: `5.943`; `>= 4` lần: `0`).
2. **Hiệu ứng cửa sổ `2,5` chu kỳ năm (`1,5002×`):** Lệch lớn nhất trong `150` năm là do `30` năm Can Chi lặp `3` lần và `30` năm lặp `2` lần (`13.149` vs `8.765` canh giờ). Khi cắt tròn `120` năm (`1900–2019`), tỷ lệ đó rơi về **`1,0002×`**.
3. **Hiệu ứng `Kepler 2` thuần túy sau khi khử chu kỳ năm:** Trung bình số ngày cho mỗi bộ (năm, tháng) ở `1900–2049` vẫn lệch từ **`73,6833` ngày (`Tý`)** lên **`78,5764` ngày (`Ngọ`)** — tỷ số **`1,06641×`**.

### 1.3. Tỷ lệ nền (`Base Rate`) Cách cục & `39` Thần sát (quét đủ `657.444` canh giờ)

- **Cách cục phổ thông:** `10` cách chia khá đều từ `8,376%` (`Kiến Lộc`) đến `11,199%` (`Chính Quan`); `59,304%` lá có tàng can chi tháng thấu lên can. Đáng chú ý có lệch mùa do quy tắc bảng tra: **`Kình Dương` và `Kiến Lộc` tăng gấp đôi từ mùa Đông (`~6,67%`) lên mùa Hạ (`~13,31%`, `+6,65` điểm %)**; ngược lại `Chính Ấn`/`Thiên Ấn` giảm `-4,762`/`-4,368` điểm %.
- **Phân bố độ vượng & Cách cục đặc biệt (`30.000` lá phân tầng lịch thật `1900–2049`):**
  - `phe_minh` trung bình **`49,013% ± 22,139%`** (trung vị **`49,1%`**, `p90 = 78,7%`, `p95 = 85,4%`). Vì mốc `40%` của Thiệu Vĩ Hoa thấp hơn trung vị gần `9` điểm %, có tới **`64,09%` lá bị gọi là "Vượng"**, **`23,95%` rơi vào khoảng xám `40%–55%`**, **`8,987%` đạt `>= 80%`**, chỉ **`0,463%` là "độc vượng" tuyệt đối**.
  - Cách cục đặc biệt chỉ chiếm **`7,967%`** (`92,033%` phổ thông): đứng đầu là `Cách tòng tài` (`1,733%`), `Cách hoá thổ` (`1,013%`), `Cách tòng nhi` (`0,873%`), `Cách tòng sát` (`0,723%`).
- **`39` Thần sát — cảnh báo vùng ảo giác `Barnum`:**
  - Trung bình mỗi lá mang **`11,238` sao khác nhau**. `36/39` sao bất biến tuyệt đối theo giới tính (kiểm chéo `500` lá); `3` sao (`Cấu`, `Giảo`, `Nguyên Thần`) chỉ đổi chéo nhẹ (`22,966%–22,975%`).
  - **`2` sao siêu đại trà (`> 70%`):** **`Thái Cực Quý Nhân` (`79,832%`)**, **`Thiên Ất Quý Nhân` (`70,026%`)**.
  - **`15` sao vùng `Barnum 30%–70%`:** `Phúc Tinh` (`69,569%`), `Đức Quý Nhân` (`66,066%`), `Tú Quý Nhân` (`64,936%`, lệch mùa **`-16,668` điểm %**: `53,095%` Hạ vs `69,763%` Đông), `Văn Xương` (`50,694%`), `Quốc Ấn` (`46,5%`), `Học Đường` (`45,359%`), `Không Vong` (`42,122%`), `Tướng Tinh` (`38,581%`), `Hoa Cái` (`38,551%`), `Đào Hoa` (`38,488%`), `Kiếp Sát` (`38,483%`), `Dịch Mã` (`36,549%`), `Nguyệt Đức` (`34,503%`), `Thiên Đức` (`31,079%`), `Kình Dương` (`30,721%`).
  - Một số sao thật sự hiếm (`< 5%`): `Vong Thần` (`0,461%`), `Tam Kỳ` (`0,577%`), `Củng Lộc` (`0,694%`), `Thiên Xá` (`1,666%`), `Cô Loan` (`2,916%`), `Tứ Phế` (`3,337%`).

---

## Thí nghiệm 2 — Giải phẫu `Tàng Can`, `Vượng–Suy 360°`, `Điều hầu` & Xung đột 3 Trường phái

### 2.1. Khớp sóng điều hòa (`R²` — tỷ lệ phương sai được giải thích bởi hàm sin/cos kinh độ Mặt Trời)

| Đối tượng đo | Hành | `R²` bậc 1 | `R²` bậc 2 | Đỉnh sóng bậc 1 (kinh độ) | Độ nhảy quy ước lớn nhất |
|---|---|---:|---:|---:|---|
| **`Tàng Can 12 Chi`** (`TANG_CAN_DO`) | Mộc | `0,3905` | `0,6265` | `348,43°` | `21/30` (`Mão→Thìn`) |
| **`Tàng Can 12 Chi`** | Hỏa | `0,4107` | `0,6253` | `75,82°` | `18/30` (`Thìn→Tỵ`) |
| **`Tàng Can 12 Chi`** | **Thổ** | **`0,0534`** | **`0,0724`** | `104,21°` | `18/30` (`Mão→Thìn`) |
| **`Tàng Can 12 Chi`** | Kim | `0,3905` | `0,6265` | `168,43°` | `21/30` (`Dậu→Tuất`) |
| **`Tàng Can 12 Chi`** | Thủy | `0,4400` | `0,7296` | `263,54°` | `21/30` (`Tuất→Hợi`) |
| **Bảng `Điều hầu`** (`120` ô) | **Thủy** (mát) | **`0,7186`** | **`0,8838`** | **`91,55°`** (Hạ chí `+1,55°`) | — |
| **Bảng `Điều hầu`** (`120` ô) | **Hỏa** (ấm) | **`0,4460`** | **`0,7216`** | **`281,44°`** (Đông chí `+11,44°`) | — |

- **`Tàng Can 12 Chi`** khớp tập hợp `12/12` với quy tắc sinh lại theo *Tam Mệnh Thông Hội*, nhưng **về trọng số độ (`30°`) nó là hàm bậc thang quy ước** (bước nhảy tới `70%` tổng trọng số giữa 2 tháng kề nhau; riêng `Thổ` không tuân sóng mùa, `R² = 0,0534`).
- **Bảng `Điều hầu`** phản ánh rõ khí hậu mùa trên trục **Nóng–Lạnh (`Thủy`/`Hỏa`)**, nhưng đỉnh sóng chỉ trễ **`+1,55°`** (Thủy sau Hạ chí) và **`+11,44°`** (Hỏa sau Đông chí) — ngắn hơn độ trễ nhiệt khí quyển Đông Á thực tế (`~25°–35°`). Điều đó cho thấy bảng được neo sát tiết lệnh thiên văn (bức xạ) hơn là nhiệt độ cực đại ngoài thực địa.
- **Phả hệ `Điều hầu` vs *Cùng Thông Bảo Giám* (`101` ô so được):** **`96/101 = 95,05%`** khớp (20.000 hoán vị ngẫu nhiên trung bình **`38,22`**, max **`57`**, **`p = 0,00005`**).
- **Giải phẫu hàm `Vượng–Suy 360°` (`20.000` lá):**
  - Chỉ dùng sóng điều hòa kinh độ Mặt Trời: **`R² = 0,0541`**.
  - Chỉ dùng **1 biến đếm chữ thô** `(can_phe_minh + 1 + chi_phe_minh + chi_thang_phe_minh) / 9`: **`R² = 0,6344`** (`4` biến đếm thô: **`R² = 0,6536`**). Gần **`2/3`** kết quả chấm `360°` thực chất đến từ phép đếm chữ đơn giản.
  - **Nhảy bậc quy ước tại mốc `18` ngày cuối tháng Thổ** (`1.000` lá tháng Thổ): biên độ nhảy trung bình **`4,685` điểm %**, `p95 = 10,8` điểm %, **`66,5%` lá nhảy `> 2` điểm %**, **`43,1%` nhảy `> 5` điểm %**, cá biệt **nhảy `80,0` điểm %** khi đổi lệnh kéo theo cục ngũ hợp lật pha.

### 2.2. Ma trận đồng thuận vs mâu thuẫn trực diện giữa 3 trường phái Dụng thần

| Tập dữ liệu | Cỡ mẫu | `Phù ức` vs `Điều hầu` đồng thuận | **Mâu thuẫn trực diện** (`Dụng` phái A = `Kỵ` phái B) | `Cohen's κ` | Ghi chú `Tòng / Đặc biệt` & `Thông quan` |
|---|---:|---:|---:|---:|---|
| **Mẫu lịch thật `1900–2049`** | `20.000` | **`26,45%`** | **`23,48%`** | **`0,0805`** | Cách đặc biệt (`8,08%`): mâu thuẫn `Phù ức` **`58,48%`** (`945/1.616`), mâu thuẫn `Điều hầu` **`43,38%`**; Thông quan (`36,39%`): mâu thuẫn `Phù ức` **`34,25%`**; cả `3` phái cùng trùng chỉ **`17,12%`**, cả `3` khác nhau **`22,29%`** |
| **Lá *Trích Thiên Tủy*** (bộ 219) | `219` | `28,77%` (`63/219`) | `17,81%` (`39/219`) | `0,1061` | `32` lá đặc biệt, `17` lá đối nghịch `Phù ức` |
| **SVH `40` lá tự luận** (so với nhãn sách) | `40` | `27,5%` (`11/40`) | `12` lá máy gọi `Kỵ` trúng `Dụng` sách | `0,0786` | `Phù ức` trùng `47,5%` (`κ=0,170`); `Điều hầu` trùng `55,0%` (`κ=0,358`); hợp `3` cách phủ `77,5%` |
| **SVH `61` lá** (`40 + ch23 + ch13`) | `61` | `24,59%` (`15/61`) | `15` lá máy gọi `Kỵ` trúng `Dụng` sách | `0,0678` | `Phù ức` `45,9%` (`κ=0,213`); `Điều hầu` `50,82%` (`κ=0,336`); hợp `3` cách phủ `77,05%` |
| **TTT `86` lá Dụng thần** (so với nhãn sách) | `86` | `30,23%` (`26/86`) | `18` lá máy gọi `Kỵ` trúng `Dụng` sách | `0,1071` | `Phù ức` `38,37%` (`κ=0,222`); `Điều hầu` `34,88%` (`κ=0,166`); riêng **Vượng nhược `34` lá** khớp **`32/34 = 94,12%`** |

*(Ghi chú phả hệ 4 nguồn: `Tam Mệnh Thông Hội` đóng góp công thức `Ngũ Hổ Độn`/`Ngũ Thử Độn`/`Tàng Can 12/12`; `Cùng Thông Bảo Giám` là gốc `96/101` của bảng `Điều hầu`; `Trích Thiên Tủy` viết độc lập với `Thiệu Vĩ Hoa` nhưng vẫn chỉ đồng thuận Dụng thần `38,37%`. Kho dữ liệu cục bộ chưa có bộ lá dán nhãn riêng của `Tử Bình Chân Thuyên` nên không dựng số giả cho nguồn này.)*

---

## Thí nghiệm 3 — Kiểm định bác bỏ `Monte Carlo 20.000` & `Out-of-Fold CV` trên `386` lời bình vận *Trích Thiên Tủy Xiển Vi*

- **Bộ dữ liệu:** `386` lời bình vận (`200` tốt = **`51,81%`** tỷ lệ nền đoán đại, `186` xấu) trên **`219` lá duy nhất** (`353` dòng có Địa chi trong mốc vận; `283` dòng chỉ có đúng `1` chi vận).
- **Ngưỡng phạt `Bonferroni` khai báo trước khi đo:**
  - Họ `4` giả thuyết chính (`α_family = 0,01 / 4 = 0,0025`).
  - Bảo thủ toàn bộ `16` phép kiểm con (`α_strict = 0,01 / 16 = 0,000625`).

### 3.1. `(H1)` Phù ức tuyến tính (mạnh ghìm, yếu đỡ) — **`BÁC BỎ`**

- Ngưỡng `50%` (Vòng 8): **`201/386 = 52,07%`** (`CI 95%: 47,09%–57,01%`), `p_label_perm = 0,273486`, `p_chart_phe_perm = 0,338233`, **`p_Bonf_4 = 1,0`**.
- Ngưỡng `40%` (Thiệu Vĩ Hoa): **`200/386 = 51,81%`** (`CI 95%: 46,84%–56,76%`), `p = 0,319634`, **`p_Bonf_16 = 1,0`**.
- Tương quan `Spearman` (tương quan thứ hạng) của độ vượng với tỷ lệ vận tốt: khi vận phe mình `ρ = +0,1021` (`p = 0,349452`, `n = 86`); khi vận phe kia `ρ = -0,0871` (`p = 0,214141`, `n = 205`) — đều không có ý nghĩa thống kê.

| Khoảng phe mình | Vận phe mình tốt | Vận phe kia tốt | Hiệu (mình − kia) | `Fisher p` |
|---|---:|---:|---:|---:|
| **`0–20%`** | `5/10` (`50,0%`) | `15/23` (`65,22%`) | `-15,22%` | `0,461068` |
| **`20–40%`** | `12/26` (`46,15%`) | `17/37` (`45,95%`) | `+0,21%` | `1,000000` |
| **`40–60%`** | `9/20` (`45,0%`) | `28/45` (`62,22%`) | `-17,22%` | `0,278313` |
| **`60–80%`** | `4/13` (`30,77%`) | `41/61` (`67,21%`) | `-36,44%` | `0,025991` |
| **`80–100%`** | **`13/17` (`76,47%`)** | **`14/39` (`35,90%`)** | **`+40,57%`** | **`0,008297`** |

**Vì sao vùng lá yếu (`< 40%`, `n = 96`) nhiễu ngang `50/50` (`17/36 = 47,22%` vs `32/60 = 53,33%`, `p = 0,673936`)?**
1. **Trộn lẫn `Tòng yếu` với `Nhược thường`:** Trong `24` dòng bị engine gắn cách đặc biệt (`Tòng`), vận phe mình chỉ tốt **`2/8` (`25,0%`)** vs phe kia **`9/16` (`56,25%`)**, `diff = -31,25%` (`p = 0,2108`); còn `72` dòng nhược thường là **`15/28` (`53,57%`)** vs **`23/44` (`52,27%`)**, `diff = +1,30%` (`p = 1,0`).
2. **Thiếu lực thống kê (`Statistical Power`):** Với `n = 36` và `n = 60`, hiệu ứng tối thiểu (`MDE`, công suất `80%`, `α = 0,05`) có thể phát hiện đáng tin là **`29,51` điểm %**. Cỡ mẫu hiện tại không đủ phát hiện các hiệu ứng `10%–20%`.

### 3.2. `(H2)` Ngưỡng lật pha Cực vượng & `Out-of-Fold Group CV` — **`GIẢ THUYẾT MỞ`**

- Hiệu ứng đảo chiều trong mẫu theo từng mốc: `55%: -0,1258` · `60%: +0,2833` · `65%: +0,2873` · `70%: +0,5224` · `75%: +0,6627` · **`80%: +0,7341`** · **`85%: +0,7890`** · **`90%: +0,9091`**.
- `max-statistic permutation` (`20.000` lần xáo cấp lá):
  - Lưới `6` mốc (như Vòng 8): `max = 0,7890`, **`mc_p = 0,00095`** (`p_Bonf_4 = 0,0038`, `p_Bonf_16 = 0,0152`).
  - Lưới rộng `8` mốc (`55–90`): `max = 0,9091`, **`mc_p = 0,0047`** (`p_Bonf_16 = 0,0752`).
- **Kiểm chéo ngoài mẫu theo cụm `219` lá (`GroupKFold` — cấm rò rỉ cùng 1 lá sang cả tập học lẫn tập chấm):**

| Kiểu kiểm chéo | Mốc tối ưu được chọn | Hiệu ứng đảo chiều ngoài mẫu | Độ chính xác ngoài mẫu (`2` chế độ vs tuyến tính) | Chênh vs tuyến tính |
|---|---|---:|---:|---:|
| **`5-fold` × `40` lần** (`200` fold) | **`85%`: `158`**, `80%`: `38`, `75%`: `4` | `0,6948` (`p05–p95: 0,6152–0,7890`) | **`56,39% ± 0,42%`** vs `52,07%` | **`+4,32` điểm %** |
| **`10-fold` × `20` lần** (`200` fold) | **`85%`: `171`**, `80%`: `29` | `0,6687` (`p05–p95: 0,6207–0,7161`) | **`56,26% ± 0,40%`** vs `52,07%` | **`+4,18` điểm %** |
| **`LOCO`** (`219` fold, bỏ từng lá) | **`85%`: `217`**, `80%`: `2` | `0,6207` | **`56,22%`** vs `52,07%` | **`+4,15` điểm %** |

- **Phép thử hoán vị `5-fold` cố định (`2.000` lượt xáo độ vượng cấp lá):** độ chính xác ngoài mẫu `56,22%` có `11/2.000` lượt ngẫu nhiên đạt bằng hoặc vượt → **`mc_p = 0,005997`**, **`p_Bonf_4 = 0,023988`**, **`p_Bonf_16 = 0,095952`**.
- **Kết luận trung thực:** Mốc cứng `80%` ở Vòng 8 là **nghiên cứu hậu nghiệm chưa tối ưu** (trong kiểm chéo ngoài mẫu, thuật toán tự đẩy sang **`85%`** ở **`79%–99%`** số fold!). Hiệu ứng lật pha là có dấu hiệu thật (`+4,15%` đến `+4,32%` ngoài mẫu), **chưa đủ ngưỡng phạt `Bonferroni < 0,01`**. Đáng chú ý, trên tập con engine gọi là cách đặc biệt, vận trùng đúng hành `Dụng thần` đạt **`7/7 (100%)`** vs ngược **`23/57 (40,35%)`** — cỡ mẫu `n = 7` còn quá nhỏ, chỉ ghi làm giả thuyết Đợt 2.

### 3.3. `(H3)` Điều hầu Hàn–Noãn theo mùa sinh — **`BÁC BỎ`**

| Phép thử | Nhóm khớp | Nhóm không khớp | Hiệu | `mc_p` (2 phía) | `p_Bonf` |
|---|---:|---:|---:|---:|---:|
| Trùng `hanh_dau` bảng SVH | `37/86` (`43,02%`) | `163/300` (`54,33%`) | `-11,31%` | `0,067197` | `0,268788` (`m=4`) |
| Trùng `top-3` *Cùng Thông Bảo Giám* | `91/205` (`44,39%`) | `90/148` (`60,81%`) | **`-16,42%`** | `0,002950` | `0,047200` (`m=16`) |
| Hạ+Thủy vs Hạ+Hỏa | `11/36` (`30,56%`) | `7/13` (`53,85%`) | `-23,29%` | `0,181791` | `1,000000` (`m=16`) |
| Đông+Hỏa vs Đông+Thủy | `8/26` (`30,77%`) | `4/10` (`40,00%`) | `-9,23%` | `0,695565` | `1,000000` (`m=16`) |
| Gộp hợp mùa nhiệt vs ngược mùa | `19/62` (`30,65%`) | `11/23` (`47,83%`) | `-17,18%` | `0,197340` | `0,789360` (`m=4`) |

Tương quan `Spearman` trọng số `hanh_dau` với vận tốt: **`ρ = -0,0762`, `p = 0,134848`**. Trên tập lời bình của Nhậm Thiết Tiều, Điều hầu **không những không tăng tỷ lệ khen mà còn đi ngược chiều giả thuyết** (có thể do thiên lệch chọn lá đặc biệt/cực vượng trong sách ví dụ — cần kiểm tra lại trên bộ dữ liệu đời thật).

### 3.4. `(H4)` Tương tác `Xung / Hợp / Hình / Hại` giữa Địa chi Đại vận với Nguyệt lệnh & Nhật chi — **`BÁC BỎ`**

Trên `353` dòng có Địa chi trong mốc vận (và kiểm phụ `283` dòng chỉ có `1` chi vận):

| Cặp quan hệ | Có chạm (`all_353`) | Không chạm (`all_353`) | `mc_p` (2 phía) | `p_Bonf_8` | Riêng `1` chi vận (`n=283`) |
|---|---:|---:|---:|---:|---|
| **Nguyệt lệnh × Xung** | `18/48` (`37,50%`) | `168/305` (`55,08%`) | `0,030248` | `0,241984` | **`6/33` (`18,18%`) vs `128/250` (`51,20%`), `p=0,0003`** |
| **Nguyệt lệnh × Hợp** | `31/44` (`70,45%`) | `155/309` (`50,16%`) | `0,014949` | `0,119592` | `21/31` (`67,74%`) vs `113/252` (`44,84%`), `p=0,0214` |
| Nguyệt lệnh × Hình | `31/56` (`55,36%`) | `155/297` (`52,19%`) | `0,769812` | `1,000000` | `23/47` (`48,94%`) vs `111/236` (`47,03%`), `p=0,8732` |
| Nguyệt lệnh × Hại | `22/46` (`47,83%`) | `164/307` (`53,42%`) | `0,529374` | `1,000000` | `17/36` (`47,22%`) vs `117/247` (`47,37%`), `p=1,0000` |
| Nhật chi × Xung | `19/44` (`43,18%`) | `167/309` (`54,05%`) | `0,199440` | `1,000000` | `11/32` (`34,38%`) vs `123/251` (`49,00%`), `p=0,1375` |
| Nhật chi × Hợp | `24/41` (`58,54%`) | `162/312` (`51,92%`) | `0,506425` | `1,000000` | `15/27` (`55,56%`) vs `119/256` (`46,48%`), `p=0,4162` |
| Nhật chi × Hình | `33/50` (`66,00%`) | `153/303` (`50,50%`) | `0,050397` | `0,403176` | `20/35` (`57,14%`) vs `114/248` (`45,97%`), `p=0,2763` |
| Nhật chi × Hại | **`23/31` (`74,19%`)** | `163/322` (`50,62%`) | **`0,014349`** | **`0,114792`** | `15/22` (`68,18%`) vs `119/261` (`45,59%`), `p=0,0470` |

- Gộp **bất kỳ `Xung/Hình/Hại`**: `102/195` (`52,31%`) vs `84/158` (`53,16%`), **`p = 0,910304`, `p_Bonf_4 = 1,0`**.
- Gộp **bất kỳ `Lục hợp`**: `47/76` (`61,84%`) vs `139/277` (`50,18%`), `p_Bonf_4 = 0,357184`.
- Kiểm biến nhiễu (`confounder`): tỷ lệ `Xung Nguyệt lệnh` hơi lệch giữa vận phe mình (`15,07%`) và vận phe kia (`11,89%`).
- Đáng chú ý: `Nhật chi × Hại` (`74,19%` tốt!) và `Nhật chi × Hình` (`66,00%` tốt!) đi **ngược hẳn** lời răn cổ truyền "Hình/Hại là xấu", còn riêng `Nguyệt lệnh × Xung` trên nhóm `1` chi vận (`6/33 = 18,18%`, `p = 0,0003`) lại là tín hiệu đáng theo dõi ở Đợt 2 (phải kiểm soát phe vận và biến cụm lá trước khi tin!).

---

## Giới hạn phương pháp (Nói thẳng)

- Bộ `386` lời bình đến từ **một tác giả** (*Trích Thiên Tủy Xiển Vi*) viết hồi cứu khi đã biết trước kết quả đời người. Ngay cả tín hiệu vượt ngưỡng ở bộ này cũng chỉ chứng minh **quy luật đọc văn của tác giả**, **không chứng minh** Bát Tự dự đoán được đời người thật.
- Do đó, mọi kết luận dương tính về khí/vận đều giữ ranh giới học thuật rõ ràng, không dùng ngôn ngữ tiên đoán.

---

## Bảng Phân Loại 3 Cột cho CEO Anh Thắng

| [1. Đã chứng minh chắc chắn] | [2. Giả thuyết mở Đợt 2 (kèm điều kiện bác bỏ `H0`)] | [3. Mê lầm / lỗi ngưỡng hậu nghiệm / ngụy khoa học cần bỏ] |
|---|---|---|
| **Không gian `518.400` bộ** (`18,9837 bit`), khóa bởi `Ngũ Hổ Độn` & `Ngũ Thử Độn` (`4%` của `12.960.000`). | **Đảo chiều cực vượng (`>= 85%`) & `Tòng cách`:** `H0`: độ chính xác ngoài mẫu trên tập lời bình mới (khác *Trích Thiên Tủy*) hoặc dữ liệu độc lập không vượt tỷ lệ nền đoán đại với `p_Bonf < 0,01`. | Lời đồn **`12.960.000` lá Bát Tự** khác nhau (sai `25×`). |
| **`JPL DE440s` khớp `sxtwl`** (`1.812` tiết, lệch max `58,55` giây); **`Kepler 2`** làm mùa Hạ dài hơn Đông **`5,3669` ngày (`1,06054×`, `p = 3,83e-70`)** và gây lệch `1,06641×` giữa tháng `Ngọ` và `Tý`. | **`Nguyệt lệnh × Xung` & `Lục hợp` (riêng vận đơn chi):** `H0`: sau khi kiểm soát phe vận, cụm lá và kiểm ngoài mẫu `N >= 150` vận `Xung`, tỷ lệ khen không khác vận không chạm (`p_Bonf < 0,01`). | **Lấy mốc cứng `80%` làm chân lý** từ Vòng 8 (hậu nghiệm; `Group CV` dồn `79%–99%` sang **`85%`** và `p_Bonf_4 = 0,024`). |
| **`67.565` bộ (`13,03%`) vắng mặt** trong `1900–2049` (nhỏ hơn một nửa `Poisson = 145.842,8`); lệch `1,5002×` do cửa sổ `2,5` chu kỳ `60` năm (`120` năm còn `1,0002×`). | **Phân tách `Tòng yếu` vs `Nhược thường` vùng `< 40%`:** `H0`: với cỡ mẫu đủ phát hiện hiệu ứng `>= 15` điểm % (power `80%`), nhóm `nhược thường` vẫn không khác `50/50`. | **Phù ức tuyến tính đơn lẻ** (`201/386 = 52,07%`, `p_Bonf_4 = 1,0`) và **chọn Dụng thần bằng 1 phái duy nhất như sự thật tuyệt đối** (`Phù ức` vs `Điều hầu` `κ = 0,0805`, mâu thuẫn `23,48%`; `Tòng` mâu thuẫn `58,48%`). |
| **Tỷ lệ nền & `Barnum`:** `17/39` Thần sát `>= 30%` (`Thái Cực` `79,832%`, `Thiên Ất` `70,026%`); trung bình `11,238` sao/lá; `Kiến Lộc`/`Kình Dương` gấp đôi mùa Hạ vs Đông. | **Điều hầu trên nguồn độc lập với *Trích Thiên Tủy*:** `H0`: trên các lá không rơi vào cực vượng/phản cục, vận trùng `hanh_dau` không có tỷ lệ khen cao hơn (`p_Bonf < 0,01`). | **Thuyết đại trà "Quý nhân hiếm gặp"** (`70%–80%` người đều có), **phủ sóng `18` ngày cuối tháng Thổ như đường cong vật lý trơn** (thực chất bước nhảy quy ước tới `80` điểm %), **xem `Tàng Can Thổ` như sóng mùa** (`R² = 0,0534`), và **ẩn dụ lượng tử/năng lượng bí ẩn**. |
| **Phả hệ `Điều hầu`:** **`96/101` (`95,05%`)** khớp *Cùng Thông Bảo Giám* (`p = 0,00005`); `Thủy` (`R²_1 = 0,7186`, đỉnh `91,55°`) & `Hỏa` (`R²_1 = 0,4460`, đỉnh `281,44°`) bám sát trục mùa thiên văn. | **Kiểm chứng đời thật mù (cỡ mẫu lớn có kết cục khách quan):** `H0`: hai lá giống nhau/khác nhau theo `Bát Tự` không khác phân phối thống kê về biến đời sống độc lập sau khi kiểm soát mùa sinh & năm sinh. | **Áp quy tắc `Hình/Hại` tự động là xấu** (`any_xung_hinh_hai`: `52,31%` vs `53,16%`, `p = 0,9103`; `Nhật chi × Hại` thậm chí tốt `74,19%`) và **Điều hầu tự đoán vận khen chê** (`43,02%` vs `54,33%`, bác bỏ). |
| **Giải phẫu `Vượng–Suy 360°`:** gần `2/3` phương sai (`R² = 0,6344`) chỉ là đếm thô số chữ Can/Chi; `Tàng Can` khớp tập chữ `12/12` *Tam Mệnh Thông Hội*. | — | Coi **lệch `1,5` tháng `Điều hầu` là độ trễ nhiệt đầy đủ Đông Á** (thực tế chỉ trễ `+1,55°` / `+11,44°`, ngắn hơn độ trễ `25°–35°` của khí quyển). |
