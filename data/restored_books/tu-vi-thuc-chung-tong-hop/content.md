# Tử Vi Thực Chứng — Tổng Tập 8 Chuyên Khảo (v1.0)

> **Ghi chú nhận thức & bản quyền:** Tổng tập nghiên cứu thực chứng tự chủ của YI-Chronos (thuộc phạm vi công cộng `PUBLIC-DOMAIN`, 0 dữ liệu cá nhân, 0 trích dẫn sách có bản quyền). Mọi nhận định phân tách rõ phần toán học tổ hợp / lịch pháp kiểm chứng được khỏi ẩn dụ cổ thư và lỗi chép sách — xem cổ thư như di sản văn hóa và kinh nghiệm xác suất tham khảo, không phải phán định số phận tuyệt đối.

## Chương 1. Giải phẫu toán học và ba phép thử bác bỏ

> **Ngày đo:** `2026-12-28` · **Nhánh:** · **Kịch bản tái lập:** kiem_chung_dot_1.py · **Số liệu gốc:** bộ số liệu thực chứng · **Kiểm thử:** test_kiem_chung_dot_1.py (`13/13` xanh, thành công) · **Hạt giống ngẫu nhiên (`seed` — số khởi tạo giúp chạy lại ra y hệt):** `20261228`.

### Tóm tắt điều hành (đọc trong 30 giây)

1. **Cái tính được chắc chắn:** Công thức đóng `Tử Vi(ngày, cục)` khớp `150/150` cặp; `144` khuôn lá số **không hề đều nhau** (chênh lệch tối đa **`2,43×`** từ `2.016` tới `4.896` lá trên `518.400` lá) khiến **`21/134` cách cục bị méo `≥ 20%`** chỉ do phép chia Cục.
2. **Độ sáng 3 sách — tam sao thất bản nặng & chỉ còn 1 quy luật sống sót:** `Toàn Thư Hán` (`161` ô) chỉ khớp **`54/161` (`33,54%`)** với `Tân Biên` (`14` ô đảo hẳn sáng↔tối) nhưng khớp **`102/161` (`63,35%`, `ρ = 0,8454`)** với `Trung Châu` (`3` ô đảo). Sau hiệu chỉnh đa giả thuyết (`Bonferroni` — siết ngưỡng phạt khi thử nhiều giả thuyết cùng lúc), **Ngũ hành sinh-khắc (`H1a`), Trường Sinh (`H1b`), góc chiếu toàn bộ 14 sao (`H2a/H2c`), gương Dần–Thân (`H3a`), gương Tý–Ngọ (`H3b`), và vị trí vòng Tử Vi/Phủ (`H4a/b/c`) đều bị `BÁC BỎ`**. Duy nhất **đối xứng đối cung `+6` trên 12 sao trừ Nhật/Nguyệt (`H3d`)** thắng tuyệt đối trên cả 3 sách (`p_Bonf = 0,00180`; riêng `Tân Biên` đạt `r = 0,7898`, nghi bị biên tập làm phẳng).
3. **Tứ Hóa — `Lộc–Quyền` có trật tự thật, `Hóa Khoa` chưa có gốc:** Bỏ phép gập nửa vòng (`mod 6`) của Đằng Sơn, chuỗi `Lộc–Quyền` vẫn sát nhau trên vòng `12` cung thật (`8/10` cặp, `p = 0,00006` tại Hợi). Bất đồng 5 phái tập trung đúng **`4/40` ô** (`Mậu/Canh/Nhâm Khoa` và `Canh Kỵ`). Mọi giải thích "cân bằng `1/3`" hay "vòng đều" cho `Hóa Khoa` đều bị **`BÁC BỎ`**.

---

### Thí nghiệm 1 — Đại số phép an `Tử Vi` & bẫy xác suất trong `518.400` lá số

### 1.1. Công thức đóng & bất biến hai vòng (`CHẮC`)
- Đặt chỉ số địa chi `Tý = 0, Sửu = 1, Dần = 2,..., Hợi = 11`. Với ngày âm `d ∈ {1..30}` và Cục `c ∈ {2, 3, 4, 5, 6}`:
 $$x = (-d) \bmod c, \qquad q = \left\lceil \frac{d}{c} \right\rceil = \frac{d + x}{c}, \qquad \text{Tử Vi}(d, c) = \bigl(1 + q + (-1)^x \cdot x\bigr) \bmod 12$$
- **Kiểm chứng vét cạn:** Khớp **`150/150` cặp** `(c, d)` với hệ thống đối soát (`0` sai lệch).
- **Bất biến hai vòng 14 chính tinh (đúng `12/12` thế):**
 - `Thiên Phủ = (4 - Tử Vi) mod 12` (soi gương qua trục Dần–Thân; chỉ trùng cung tại **Dần, Thân**).
 - Tam hợp `{Thiên Phủ, Thiên Tướng}` luôn đối diện tam hợp `{Thất Sát, Phá Quân, Tham Lang}` (`12/12`).
 - Toàn bộ **`6/6` cách cục `khong_the_co`** trong cach_cuc_toan_thu.dữ liệu đều bằng **`0` tuyệt đối** (ví dụ: *Tài Ấm giáp ấn*, *Hình tù giáp ấn*, *Kim dư phù giá*, *Ấm Ấn củng Thân* vì cung Thân chỉ rơi vào 6 cung Mệnh/Phu/Tài/Di/Quan/Phúc).

### 1.2. Vì sao `144` khuôn lệch `2,43×`?
- Trong bảng `30` ô `(5 cặp Can năm × 6 cặp Chi Mệnh)`: mỗi Cục `{2,3,4,5,6}` xuất hiện đều **`6/30` (`20%`)** toàn cục và đều **`1/5`** theo từng cặp Chi Mệnh — nhưng **lệch theo từng cặp Can năm** (mỗi cặp Can có 1 Cục lặp đôi: Giáp–Kỷ lặp Hỏa `6`, Ất–Canh lặp Thổ `5`, Bính–Tân lặp Mộc `3`, Đinh–Nhâm lặp Kim `4`, Mậu–Quý lặp Thủy `2`).
- Vì thế xác suất phân rã đúng tuyệt đối: `P(Mệnh, Tử Vi) = (1/12) × P(Tử Vi)` (`exact_factorization = True`). **100% độ lệch của `144` khuôn đến từ phép chia `Tử Vi(d, c)`**:

| Chi | Số lần (`150` cặp) | Số lá (`518.400`) | Tỉ lệ (%) | Chi | Số lần (`150` cặp) | Số lá (`518.400`) | Tỉ lệ (%) |
|---|---:|---:|---:|---|---:|---:|---:|
| **Tý** (ít nhất) | **7** | **24.192** | `4,67%` | **Ngọ** | 16 | 55.296 | `10,67%` |
| Sửu | 12 | 41.472 | `8,00%` | Mùi | 13 | 44.928 | `8,67%` |
| Dần | 15 | 51.840 | `10,00%` | Thân | 11 | 38.016 | `7,33%` |
| Mão | 15 | 51.840 | `10,00%` | Dậu | 10 | 34.560 | `6,67%` |
| **Thìn** (nhiều nhất) | **17** | **58.752** | `11,33%` | Tuất | 9 | 31.104 | `6,00%` |
| Tỵ | 15 | 51.840 | `10,00%` | Hợi | 10 | 34.560 | `6,67%` |

- Kiểm định `chi-square` (`χ²` — phép đo độ lệch so với phân phối đều kỳ vọng `3.600` lá/khuôn): **`χ² = 30.136,32`** (`df = 11` cho 12 cung, `df = 143` cho 144 khuôn, `p ≈ 0`). Tỷ lệ `max/min = 17/7 = 2,4286×` (`min = 2.016`, `max = 4.896` lá/khuôn). `Entropy Shannon` (độ trải đều tính bằng bit) đạt `7,12648 / 7,16993 bit` cho `144` khuôn.

### 1.3. Đối chứng `134` cách cục: đâu là hiếm thật, đâu là bẫy phép chia Cục?
Quét chính xác toàn bộ **`518.400` lá số** (`max |Δ| = 3,33e-5` so với `tan_suat` lưu sẵn trong kho — khớp tới chữ số làm tròn cuối; không có cách nào dùng sao theo ngày nên phép đối chứng **Tử Vi đều `1/12`** trên `207.360` trạng thái là chính xác tuyệt đối). Trung bình mỗi lá có **`2,9522` cách trọn** (`6,51%` không dính cách nào; nhiều nhất **`15` cách** cùng lúc trên 1 lá!).
- **`34/134` cách cục** hoàn toàn bất biến trước độ lệch `Tử Vi` (`ratio = 1,000×`, vì chỉ dùng phụ/sát tinh hoặc can/chi — ví dụ *Lộc Tồn giữ Điền, Tài* `16,67%`, *Tả Hữu triều viên* `12,50%`, *Tọa quý hướng quý* `8,33%`).
- **`49/134` cách cục lệch `> 5%`**, **`33/134` lệch `> 10%`**, và **`21/134` lệch `≥ 20%`** thuần túy vì phép chia Cục `Tử Vi(d, c)`:

| Nhóm | Cách cục tiêu biểu | Tỉ lệ thật (`518.400`) | Nếu `Tử Vi` đều (`1/12`) | Hệ số méo |
|---|---|---:|---:|---:|
| Bị **thổi phồng** mạnh nhất | Cự Môn Thìn, Tuất, người năm Tân | `0,0926%` (`480`) | `0,0579%` | **`1,600×`** |
| Bị **thổi phồng** | Phong lưu thái trượng | `0,1898%` (`984`) | `0,1273%` | **`1,491×`** |
| Bị **thổi phồng** | Khôi tinh lâm Mệnh | `0,2407%` (`1.248`) | `0,1736%` | **`1,387×`** |
| Bị **thổi phồng** | Cơ Cự cư Mão | `0,9444%` (`4.896`) | `0,6944%` | **`1,360×`** |
| Bị **nén hiếm giả** mạnh nhất | Thiên Cơ, Thiên Lương ở Dậu | `0,8889%` (`4.608`) | `1,3889%` | **`0,640×`** |
| Bị **nén hiếm giả** | Chúng thủy triều đông | `0,3148%` (`1.632`) | `0,4630%` | **`0,680×`** |
| Bị **nén hiếm giả** | Mã đầu đới tiễn | `0,1944%` (`1.008`) | `0,2778%` | **`0,700×`** |
| Bị **nén hiếm giả** | Đế ngộ hung đồ | `0,2176%` (`1.128`) | `0,3009%` | **`0,723×`** |
| **Hiếm thật** (do ràng buộc chặt) | Văn Xương, Tham Lang ở Tỵ, Hợi (nữ + sát) | `0,02431%` (`126`) | `0,02315%` | `1,050×` |
| **Hiếm do bị phá `98,7%`** | Liêm Trinh hãm ở Tỵ, Hợi (`13.032` bị phá / `168` trọn) | `0,03241%` (`168`) | `0,02894%` | `1,120×` |
| **Phổ biến nhất** (cách "lớn" nhưng đại trà) | Lộc Tồn giữ Điền, Tài | `16,6667%` (`86.400`) | `16,6667%` | `1,000×` |

> **Cảnh báo bẫy đọc cho người xem:** Một cách như *Cự Môn Thìn Tuất năm Tân* vẫn hiếm thật (`0,09%`), nhưng độ hiếm của *Thiên Cơ, Thiên Lương ở Dậu* bị phép chia Cục kéo xuống còn `0,64×`, trong khi *Cơ Cự cư Mão* lại nhiều hơn `1,36×` so với tưởng tượng `1/144`. Ngoài ra, `5/134` cách cục bị điều kiện phá hủy `> 55%` số lá đủ hình (*Liêm Trinh hãm* `98,7%`, *Tham Hỏa chiếu Mệnh* `82,5%`, *Nhật Nguyệt phản bối* `77,5%`, *Nữ mệnh có Lộc Tồn* `60,0%`, *Nhật Nguyệt giáp Mệnh* `55,9%`).

---

### Thí nghiệm 2 — Kiểm định `Monte Carlo` (`20.000` phép hoán vị) trên Độ Sáng 3 sách

> Giải thích nhanh: **`Monte Carlo permutation`** (mô phỏng hoán vị ngẫu nhiên) xáo trộn `12` cung **trong từng hàng sao** `20.000` lần (giữ nguyên trung bình sáng riêng của từng sao) để đo xác suất trùng hợp ngẫu nhiên **`p-value`** (xác suất đạt kết quả mạnh ít nhất bằng thực tế nếu chẳng có quy luật gì). Hiệu chỉnh đa giả thuyết **`Bonferroni`** trên `12 × 3 = 36` phép kiểm định: ngưỡng đạt **`α_adj = 0,01 / 36 = 0,000278`**, kèm **`q_BH`** (`Benjamini-Hochberg FDR` — tỉ lệ phát hiện sai kỳ vọng).

### 2.1. Ma trận trùng khớp 3 sách (lộ rõ tam sao thất bản)
Hình `Toàn Thư Hán` (`do_sang_toan_thu_zh.dữ liệu`) có **`161` ô in rõ** (`7` ô trống/trùng in được ghi chú riêng; đối chiếu nhạy cảm với bản bù lời Q2 đủ `168` ô giữ nguyên kết luận).

| Cặp sách | Số ô chung | Khớp nguyên văn | Khớp 3 nhóm (sáng/giữa/tối) | `Cohen's κ` (đồng thuận trừ ngẫu nhiên) | Đảo hẳn sáng↔tối | `Spearman ρ` (tương quan thứ bậc) |
|---|---:|---:|---:|---:|---:|---:|
| **`TT_161` ↔ `TB_168`** *(Tân Biên — đang mặc định trên web)* | 161 | **`54/161` (`33,54%`)** | `105/161` (`65,22%`) | `0,3518` | **`14` (`8,70%`)** | `0,5901` |
| **`TT_161` ↔ `TC_168`** *(Trung Châu)* | 161 | **`102/161` (`63,35%`)** | `122/161` (`75,78%`) | `0,5731` | **`3` (`1,86%`)** | **`0,8454`** |
| **`TB_168` ↔ `TC_168`** | 168 | `61/168` (`36,31%`) | `112/168` (`66,67%`) | `0,4167` | `11` (`6,55%`) | `0,6256` |
| *(Kiểm nhạy)* `TT_168` ↔ `TB_168` | 168 | `55/168` (`32,74%`) | `109/168` (`64,88%`) | `0,3369` | `17` | `0,5740` |
| *(Kiểm nhạy)* `TT_168` ↔ `TC_168` | 168 | `105/168` (`62,50%`) | `127/168` (`75,60%`) | `0,5679` | `4` | `0,8386` |

- **Đồng thuận cả 3 sách trên `161` ô chung:** chỉ **`41/161` (`25,47%`)** khớp nguyên văn, **`89/161` (`55,28%`)** khớp 3 nhóm sáng/giữa/tối, và **`5` ô** cả 3 sách rơi vào 3 nhóm khác hẳn nhau!
- Ví dụ đảo cực sáng↔tối giữa `TT_161` và `TB_168`: *Tham Lang* tại Tý/Ngọ (`vượng` ↔ `hãm`), tại Mão (`đắc` ↔ `hãm`); *Thiên Cơ* tại Sửu (`hãm` ↔ `đắc`), tại Dần (`đắc` ↔ `hãm`); *Thái Dương* tại Thân (`đắc` ↔ `hãm`); *Thiên Lương* tại Thân (`hãm` ↔ `vượng`).
- Ngược lại, `TT_161` và `TC_168` chỉ đảo `3` ô: *Thất Sát* Mão (`vượng` ↔ `hãm`), *Phá Quân* Dần (`đắc` ↔ `hãm`), *Phá Quân* Mão (`hãm` ↔ `vượng`).

### 2.2. Kết quả `36` phép thử bác bỏ cho 4 giả thuyết (`H1–H4`)

| Giả thuyết | `TT_161` (`r`, `p`, `p_Bonf`, `q_BH`) | `TB_168` (`r`, `p`, `p_Bonf`, `q_BH`) | `TC_168` (`r`, `p`, `p_Bonf`, `q_BH`) | Phán quyết |
|---|---|---|---|---|
| **H1a:** Ngũ hành sinh-khắc | `+0,2729`, `0,00170`, `0,06120`, `0,00680` | `+0,1400`, `0,08245`, `1,00000`, `0,18550` | `+0,2430`, `0,00320`, `0,11520`, `0,01047` | **`BÁC BỎ`** *(Tân Biên mất hẳn tín hiệu)* |
| **H1b:** Trường Sinh 12 bước | `+0,1811`, `0,01055`, `0,37976`, `0,02532` | `+0,2169`, `0,00225`, `0,08100`, `0,00810` | `+0,1881`, `0,00765`, `0,27540`, `0,02295` | **`BÁC BỎ`** *(`R² ≤ 4,7%`)* |
| **H2a:** Góc chiếu Mặt Trời (14 sao) | `-0,0175`, `0,62037`, `1,00000`, `0,85068` | `+0,0300`, `0,35263`, `1,00000`, `0,66814` | `-0,0633`, `0,78296`, `1,00000`, `0,85414` | **`BÁC BỎ`** |
| **H2b:** Riêng Nhật (−cos) / Nguyệt (+cos) | `+0,6550`, `0,00110`, `0,03960`, `0,00495` | `+0,5013`, `0,00830`, `0,29880`, `0,02298` | `+0,6887`, `0,00035`, `0,01260`, `0,00180` | **Tín hiệu mở mạnh** *(chưa qua `Bonf` 36 do chỉ có `23–24` ô; `q_BH < 0,01` ở TT & TC)* |
| **H2c:** Góc chiếu 12 sao (trừ Nhật/Nguyệt) | `-0,0164`, `0,60562`, `1,00000`, `0,85068` | `+0,0335`, `0,34778`, `1,00000`, `0,66814` | `-0,0600`, `0,75616`, `1,00000`, `0,85068` | **`BÁC BỎ`** |
| **H3a:** Gương trục Dần–Thân | `+0,0952`, `0,43398`, `1,00000`, `0,71841` | `-0,0667`, `0,72591`, `1,00000`, `0,85068` | `-0,0858`, `0,68157`, `1,00000`, `0,85068` | **`BÁC BỎ`** |
| **H3b:** Gương trục Tý–Ngọ | `+0,0257`, `0,67487`, `1,00000`, `0,85068` | `-0,0502`, `0,68077`, `1,00000`, `0,85068` | `-0,1939`, `0,91285`, `1,00000`, `0,96655` | **`BÁC BỎ`** |
| **H3c:** Đối cung `+6` (14 sao) | `+0,4540`, `0,00030`, `0,01080`, `0,00180` | **`+0,5103`, `0,00005`, `0,00180`, `0,00045`** | **`+0,4176`, `0,00010`, `0,00360`, `0,00072`** | **ĐẠT ở TB & TC** *(bị Nhật/Nguyệt kéo xuống)* |
| **H3d:** Đối cung `+6` (12 sao trừ Nhật/Nguyệt) | **`+0,6926`, `0,00005`, `0,00180`, `0,00045`** | **`+0,7898`, `0,00005`, `0,00180`, `0,00045`** | **`+0,6343`, `0,00005`, `0,00180`, `0,00045`** | **`ĐẠT_TÍN_HIỆU` cả 3 sách** |
| **H4a:** Tự tương quan vòng `lag-1` | `+0,0800`, `0,43903`, `1,00000`, `0,71841` | `-0,0485`, `0,75221`, `1,00000`, `0,85068` | `-0,0590`, `0,62557`, `1,00000`, `0,85068` | **`BÁC BỎ`** |
| **H4b:** Đồng bộ vòng Tử Vi / Thiên Phủ | `+0,0059`, `0,42553`, `1,00000`, `0,71841` | `+0,1249`, `0,00940`, `0,33840`, `0,02417` | `-0,0294`, `0,72066`, `1,00000`, `0,85068` | **`BÁC BỎ`** |
| **H4c:** Khoảng cách tròn tới gốc Dần | `-0,0039`, `0,94850`, `1,00000`, `0,97560` | `+0,0028`, `0,98630`, `1,00000`, `0,98630` | `-0,1084`, `0,17639`, `1,00000`, `0,37353` | **`BÁC BỎ`** |

> **Kết luận thẳng cho câu hỏi "Còn quy luật hay tam sao thất bản?":** **Cả hai!**
> - **Đã bác bỏ** việc có một công thức ngũ hành/thiên văn/vòng sao tổng quát tạo ra toàn bộ bảng độ sáng (`R²` của H1 chỉ `2%–7%`; kiểm phụ hoán vị theo khối sao cũng cho `TT_161 H1a p = 0,0008`, `TB_168 H1a p = 0,0699`). Bảng `Tân Biên` đang dùng trên web có mức bất đồng cực cao với `Toàn Thư Hán` (`33,54%` khớp, `14` đảo cực).
> - **Quy luật cấu trúc duy nhất sống sót chắc chắn** là **đối xứng đối cung `+6`** cho 12 sao trừ Nhật/Nguyệt (`H3d`): `TT_161` khớp cặp `46/66` (`69,70%`), `TC_168` khớp `44/72` (`61,11%`), còn **`TB_168` vọt lên `61/72` (`84,72%`)** — tới **`6/12` sao đối xứng tuyệt đối `6/6`** (*Vũ Khúc, Liêm Trinh, Tham Lang, Thiên Tướng, Thất Sát, Phá Quân*). Cộng với việc `TB_168` lại làm mất tín hiệu Nhật/Nguyệt (`H2b: r = 0,50` vs `0,66/0,69`) và Ngũ hành (`H1a: r = 0,14` vs `0,27/0,24`), đây là dấu hiệu rất đáng kiểm tra ở Đợt 2 về **khả năng biên tập làm đẹp bảng đối xứng trong `Tân Biên`**.

---

### Thí nghiệm 3 — Cấu trúc đồ thị đại số `Tứ Hóa` & Kiểm toán phái `Đằng Sơn`

### 3.1. Chuỗi `Lộc–Quyền` (`50.000` phép hoán vị không tự lặp)
- Nối `Lộc → Quyền` của 10 can tạo đúng 1 **đường đi `Hamilton`** (đi qua mỗi đỉnh đúng 1 lần) gồm `11` đỉnh: `Liêm → Phá → Cự → Nhật → Vũ → Tham → Âm → Đồng → Cơ → Lương → Tử`.
- **Xác suất đóng chính xác** của riêng tính chất "tạo thành 1 chuỗi liền": **`9!/10! = 10,00%`** (không cấm tự lặp) và **`9!/1.468.457 = 24,71%`** (cấm tự lặp; đo `MC = 24,19%`).
- **Điểm mới vượt Đằng Sơn (kiểm không gập `mod 6`):** Trước đây Tạ Phồn Trị/Đằng Sơn gập đối cung (`mod 6`) ở thế Tử Vi tại Hợi (`9/10` cặp sát/trùng cung). Nay bỏ phép gập `mod 6`, dùng thẳng **vòng `12` cung thật (`mod 12`)**, bảng vẫn giữ **`8/10` cặp sát/trùng cung**!

| Thước đo (`50.000` bảng không tự lặp) | Số cặp đạt (bảng thật) | `P(chuỗi ∧ sát cung)` | Ghi chú kiểm soát nhìn-khắp-nơi |
|---|---:|---:|---|
| `mod 6`, cố định thế Hợi | `9/10` | `0,00072` | Gập đối cung (giả định Tạ Phồn Trị) |
| `mod 6`, lấy `max` cả `6` thế | `9/10` | `0,00256` | Hiệu chỉnh chọn thế đẹp nhất |
| **`mod 12`, cố định thế Hợi** | **`8/10`** | **`0,00006`** | **Không cần gập đối cung!** |
| **`mod 12`, lấy `max` cả `12` thế** | **`8/10`** | **`0,00018`** | **Bền vững nhất trước nghi ngờ chọn thế** |

### 3.2. Nhóm `Hóa Kỵ` & ma trận bất đồng `5` phái
- Trong `5` phái (`40` ô/phái), **`36/40` ô giống hệt nhau**; bất đồng gom đúng **`4/40` ô**: **`Mậu Khoa`** (`Hữu Bật` / `Thái Dương`), **`Canh Khoa`** (`Thái Âm` / `Thiên Đồng` / `Thiên Phủ`), **`Canh Kỵ`** (`Thiên Đồng` / `Thái Âm`), **`Nhâm Khoa`** (`Tả Phù` / `Thiên Phủ`).
- **Phát hiện quan trọng về `Hóa Kỵ`:** Định lý *"5 can Dương hóa Kỵ = đúng vòng Tử Vi bỏ Tử Vi"* (`p_hypergeom = 1/C(11,5) = 0,002165`, hoặc `1/C(14,5) = 0,000500`) **CHỈ ĐÚNG** ở 3 bảng (`mac_dinh`, `toan_thu_ban_dich`, `trung_chau`). Ở **`toan_thu_gian_the` và `thien_luong`**, `Canh Kỵ = Thái Âm` (sao vòng Thiên Phủ) khiến **`Thái Âm` bị hóa Kỵ tới `2` lần** (cả Ất lẫn Canh), còn `Thiên Đồng` không bao giờ hóa Kỵ — **phá vỡ sự phân hoạch sạch của Đằng Sơn**!

### 3.3. Bí ẩn `Hóa Khoa` (`20.000` phép hoán vị) — mọi giả thuyết thứ tự đều `BÁC BỎ`
- **Cân bằng `Kỵ / (Lộc + Quyền + Khoa) ≈ 1/3` (Hứa Hưng Trí / Đằng Sơn):** Đo lại trên 12 thế Tử Vi, bảng Khoa bốc ngẫu nhiên cân bằng hoặc tốt hơn bảng thật **`21,58%`** (mọi sao) và **`56,13%`** (giữ 4 sao văn/phò) → **`BÁC BỎ`**.
- **Thứ tự vòng đều theo can (cả 5 phái):** tối đa `5/10` can thẳng hàng, **`p = 0,6547.. 0,7396`** → **`BÁC BỎ`**.
- **Khoảng cách `Khoa` tới `Lộc / Quyền / Kỵ` cùng can:** `p = 0,5833 / 0,7227 / 0,3840` → **`BÁC BỎ`**.
- **Phân biệt theo cực tính Âm/Dương của can:** `Fisher exact p = 1,0000` → **`BÁC BỎ`**.
- **Loại trừ 4 sao chữ xấu (`Liêm, Tham, Cự, Phá`):** `1/495` (`p = 0,00202`), **NHƯNG cảnh báo `post-hoc`** (nhìn bảng xong mới gom 4 chữ xấu; có tới `C(12,4) = 495` cách chọn 4 sao bất kỳ!). Chưa giải được ánh xạ `can → sao`.

### 3.4. Kiểm toán `dang_son_verify.py` & gắn cờ `metaphor_not_proof`
- **Phát hiện bẫy xác suất cơ bản ở "tam hợp tương sinh":** Ba hành ngẫu nhiên chọn từ 5 hành có **`5/10 = 50%`** xác suất xếp thành chuỗi tương sinh (`2` bộ độc lập cùng đạt là **`25%`**; thực tế trên `364` bộ 3 sao của 14 chính tinh có `94/364 = 25,82%`). Do đó hai bộ *Tử–Vũ–Liêm* và *Sát–Phá–Tham* tương sinh **không phải bằng chứng thiết kế hiếm**.
- Các cụm **"hai sóng hấp dẫn"**, **"bẻ cong không-thời-gian"**, **"sửa chữa di truyền"**, **"lượng tử / vòng xoáy thiên hà ≈ Dịch"** tiếp tục bị khóa nhãn **`metaphor_not_proof`** (ẩn dụ mượn uy tín khoa học, không có phương trình hay đo đạc).

---

### Bảng Phân Loại 3 Cột cho độc giả Anh Thắng

| [1] ĐÃ CHỨNG MINH CHẮC CHẮN (`CHẮC`) | [2] GIẢ THUYẾT MỞ (cần phép thử Đợt 2) | [3] MÊ LẦM / NGỤY KHOA HỌC / LỖI CHÉP SÁCH (`LOẠI`) |
|---|---|---|
| Công thức đóng `Tử Vi(d, c)` khớp `150/150`; hai vòng 14 sao, `144` khuôn, `{Phủ, Tướng}` đối tam hợp `{Sát, Phá, Tham}` (`12/12`). | **bài kiểm định lịch sử Thiên văn JPL (`de440s.bsp`):** Tác động thực của chuyển giờ `UTC+7/1943–1975 → True Solar Time` (giờ Mặt Trời thật) và độ không tương quan với Bắc Đẩu. | Mọi ẩn dụ vật lý/sinh học giả (`metaphor_not_proof`): *sóng hấp dẫn, bẻ cong không-thời-gian, lượng tử, sửa gen* trong phái Đằng Sơn. |
| `6/6` cách cục `khong_the_co` trong Toàn Thư Q1 bằng `0` tuyệt đối trên `518.400` lá số. | **bài kiểm định lịch sử Giả thuyết biên tập `Tân Biên`:** Độ đối xứng đối cung `84,72%` (`H3d: r = 0,79`) có phải do làm đẹp thế kỷ 20? | Giả thuyết "cân bằng `Kỵ/(L+Q+K) ≈ 1/3`" của Hứa Hưng Trí / Đằng Sơn để giải thích `Hóa Khoa` (`p = 0,22–0,56`). |
| Độ lệch `Tử Vi`: **`χ² = 30.136,32`**, `max/min = 2,43×` (`2.016`–`4.896` lá/khuôn); **`21/134` cách cục méo `≥ 20%`** do phép chia Cục. | **bài kiểm định lịch sử Dị bản khắc bản `Toàn Thư`:** Kiểm đếm đảo cực cát↔hung trong `28` dị bản Q1 + `73` dị bản Q2 (di_ban_toan_thu.dữ liệu). | Giả thuyết mọi bảng độ sáng suy ra sạch từ Ngũ hành (`H1a`), Trường Sinh (`H1b`), gương Dần–Thân/Tý–Ngọ (`H3a/b`), hay vòng sao (`H4a/b/c`). |
| Tam sao thất bản 3 bảng độ sáng: `TT↔TB` khớp `54/161` (`33,54%`, `14` đảo cực), `TT↔TC` khớp `102/161` (`63,35%`, `3` đảo cực), `3` sách chỉ khớp `41/161` (`25,47%`). | **bài kiểm định lịch sử Phú & lá mẫu `Q4`:** Kiểm `786` dòng q4_phu_thi_corpus.dữ liệu & lá mẫu cổ (ví dụ Hỏa/Linh theo chi năm). | Lập luận "2 tam hợp *Tử–Vũ–Liêm* & *Sát–Phá–Tham* tương sinh là chứng cứ thiết kế tinh vi" (ngẫu nhiên đã là `50%` mỗi bộ / `25%` cả hai!). |
| `H3d` (đối cung `+6`, 12 sao trừ Nhật/Nguyệt) đạt Bonferroni cả 3 sách (`p_Bonf = 0,00180`); `Lộc–Quyền` bền vững cả khi bỏ gập `mod 6` (`mod 12 max: p = 0,00018`). | **bài kiểm định lịch sử Hiệu ứng Barnum trong `72.364 atomic_questions`** (mở `wiki.dữ liệu?mode=ro`) & **bài kiểm định lịch sử Lịch thật `1900–2100` (tháng thiếu/nhuận)**. | Coi 1 bảng độ sáng duy nhất (nhất là `Tân Biên` khi chưa ghi chú bất đồng) hay 1 bảng Tứ Hóa `Mậu/Canh/Nhâm` là "bản gốc chân truyền duy nhất". |
| Tứ Hóa 5 phái bất đồng đúng `4/40` ô; `toan_thu_gian_the` và `thien_luong` đặt `Canh Kỵ = Thái Âm` làm phá vỡ phân hoạch vòng Tử Vi. | **bài kiểm định lịch sử Kiểm mù `pre-registered`** (đăng ký trước giả thuyết) trên dữ kiện đời thật ẩn danh — cấm dùng dữ liệu khách riêng. | Dùng diễn giải `post-hoc` (`1/495` cho 4 chữ xấu của `Hóa Khoa`) như bằng chứng nhân quả khi chưa khóa trước giả thuyết. |

---

### Bản đồ 7 giả thuyết thực chứng Đợt 2 (kèm điều kiện bác bỏ `H0`)

Dữ liệu sẵn có đã kiểm kê ở chế độ chỉ-đọc (`?mode=ro`): `wiki.dữ liệu` (`16` works, `7.198` passages, `72.364` atomic_questions, `2.611` sao_noi_dung, `535` case_studies, `702` tu_hoa_nguon, `55` van_han_nguon); `di_ban_toan_thu.dữ liệu` (`28` Q1 + `73` Q2); `q4_phu_thi_corpus.dữ liệu` (`786` dòng); hệ thống đối soát (`de421.bsp`, `de440s.bsp`).

| Mã | Giả thuyết `H` | Dữ liệu | Điều kiện bác bỏ `H0` trước khi đo |
|---|---|---|---|
| bài kiểm định lịch sử | Chuyển `UTC+7/1943–1975` → giờ Mặt Trời thật đổi cung Mệnh đáng kể; góc hành tinh/Bắc Đẩu không khớp `tu_vi(d, c)`. | `de440s.bsp` + lưới 1940–2000 | Đổi giờ/cung `< 5%` hoặc tương quan vị trí thiên văn `p ≥ 0,01` ⇒ bác bỏ liên hệ vật lý trực tiếp. |
| bài kiểm định lịch sử | `Tân Biên` có tỉ lệ đối xứng đối cung `+6` cao bất thường do biên tập làm phẳng so với `TT` & `TC`. | 3 dữ liệu độ sáng | `Fisher exact` / hoán vị so sánh 3 sách cho `p ≥ 0,01` ⇒ chưa đủ bằng chứng biên tập. |
| bài kiểm định lịch sử | Dị bản `Toàn Thư` chứa tỉ lệ đảo cực cát↔hung đủ lớn để làm lệch thống kê lời luận. | `di_ban_toan_thu.dữ liệu` (`101` mục) | Tỉ lệ đảo cực tính `≤ 5%` ⇒ tác động nhỏ. |
| bài kiểm định lịch sử | Lá mẫu cổ `Q4` khớp công thức Hỏa/Linh của `TT Q2` (theo chi năm) hơn phái VN hiện hành. | `q4_phu_thi_corpus.dữ liệu` + `wiki.dữ liệu?mode=ro` | Không khác biệt ý nghĩa (`p ≥ 0,01`) ⇒ Q4 thiếu chuẩn hóa. |
| bài kiểm định lịch sử | `72.364 atomic_questions` bị trùng lặp kiểu Barnum giữa 14 chính tinh. | `wiki.dữ liệu?mode=ro` | TF-IDF/cosine hoán vị `≥ 10.000` lần cho các sao tách biệt rõ (`p < 0,01`, chênh `≥ 20%`). |
| bài kiểm định lịch sử | Tháng thiếu (`29` ngày) & tháng nhuận chu kỳ `Metonic 19` năm làm lệch thêm `144` khuôn so với lưới đều `518.400`. | Lịch 1900–2100 (`73.414` ngày) | Độ lệch `χ²` tối đa `< 2%` ⇒ lưới `518.400` đủ đại diện. |
| bài kiểm định lịch sử | Kiểm mù `double-blind` (đăng ký trước) trên biến khách quan đời thật ẩn danh (chưa có dữ liệu sạch). | Chưa mở | Độ chính xác `≤` cơ hội ngẫu nhiên (`p ≥ 0,01` sau `Bonferroni`) ⇒ bác bỏ tiên tri thực nghiệm. |

---

### Lệnh tái lập (đã chạy thành công)

- Thời gian chạy toàn bộ Đợt 1: **`32,35` giây** (`TN1: 6,25s`, `TN2` 20.000 hoán vị, `TN3` 50.000 + 20.000 hoán vị).
- `bộ kiểm thử`: **`13/13 passed in 0,76s`** (thành công).

## Chương 2. Thiên văn, đại số an sao và độ đặc hiệu ngữ nghĩa

> **Ngày đo:** `2026-12-28` · **Nhánh:** · **Kịch bản tái lập:** kiem_chung_dot_2.py (`24,78s`, thành công, `seed = 20261229`) · **Số liệu gốc:** bộ số liệu thực chứng · **Kiểm thử:** `test_kiem_chung_dot_1.py` + `test_kiem_chung_dot_2.py` (**`26/26 passed` trong `0,52s`**, thành công).
> **Nối tiếp:** 01-GIAI-PHAU-TOAN-HOC-VA-3-PHEP-THU-BAC-BO.md.

### Tóm tắt điều hành (đọc trong 30 giây)

Trả lời trực diện câu hỏi của anh Thắng (*"chắc chắn ẩn sâu trong Tử Vi là toán học đo được — tại sao lại có cảm giác chính xác rất cao?"*):

1. **Có toán học cấu trúc thật rất đẹp:**
 - **Nạp Âm Cục** rút gọn về 1 công thức mô-đun đóng (`0/120` lỗi, xóa bỏ bảng tra 30 ô). Năm tầng sao tách biệt tới **`456.192 / 518.400` khe sinh** (`18,7286 / 18,9837 bit`, hiệu suất **`98,66%`**).
 - **Độ sáng 12 sao (trừ Nhật/Nguyệt)** ẩn một **không gian con `SVD` hạng 2** (phân rã giá trị kỳ dị — kỹ thuật tìm trục ẩn chung mạnh nhất của ma trận) xuyên cả 3 sách: riêng trục `v1` trùng nhau **`|cos| = 0,9082–0,9708`**, tách cực rõ **`Tứ Mộ` (Thìn, Tuất, Sửu, Mùi) DƯƠNG** đối lập **`Tỵ, Hợi, Mão, Dậu` ÂM**.
 - **14 chính tinh có hồ sơ tâm lý tách bạch rõ rệt** (`TF-IDF LOOCV = 81,56%` so với ngẫu nhiên `7,14%`, `p = 0,0001`), truyền thừa xuyên 3 sách (`p_trace ≤ 0,0019`).
2. **Nhưng không phải lực hành tinh hay phép tiên tri miễn nhiễm với nhiễu:**
 - Sau `10.000` phép hoán vị khối tháng âm trên lịch thiên văn **`NASA JPL de440s.bsp`** (`55.152` ngày `1900–2050`), **cả `7/7` thiên thể đều bị `BÁC BỎ`** (`R² ≤ 0,00022`, `p_Bonf = 1,00`). Duy nhất góc pha Trăng–Trời (`R² = 0,0796`) có tín hiệu — chỉ là tiếng vọng cơ học của việc đếm ngày âm `d`.
 - **Cảm giác "nghe rất đúng"** đến từ cơ chế kép: **`48,70%` lá số** (gần nửa dân số; `54,63%` nếu tính cả cách bị phá) ôm **cùng lúc cả cách `cát` lẫn `hung/hai mặt`**. Khi **lệch chỉ `1` giờ sinh**, `94,12%` lá đổi sạch chính tinh Mệnh và độ trùng cách cục sụp còn **`2,33%`** — nhưng lá *sai* vẫn kích hoạt **`2,962` cách trọn** nghe rất hợp lý!
 - **3 cú sốc đầu vào nghiêm trọng trong thực tế VN:** (i) Người sinh **TP.HCM `1943–1975`** lệch giờ pháp định / Mặt Trời thật **`31,53%`** (Đà Nẵng `29,65%`), (ii) **Lịch VN `UTC+7` vs Trung Quốc `sxtwl UTC+8`** lệch **`3,632%` ngày** (nhảy khuôn `3,049%`, lệch Tết **`8` năm**), (iii) **`101` dị bản Toàn Thư** có tới **`12` (`11,88%`) đảo cực cát↔hung** và **`47` (`46,53%`) nhầm sao/can/chi/hành**; riêng `Hỏa/Linh` lệch **`83,33%–91,67%`** giữa các phái!

---

### Thí nghiệm 4 — Đại số đóng Nạp Âm & Lý thuyết Thông tin `Shannon` 5 tầng (`CHẮC`)

### 4.1. Công thức đóng Nạp Âm Ngũ Hành Cục (xóa bảng tra `30` ô)
Với chỉ số Can năm `ys ∈ {0..9}` và chi cung Mệnh `b ∈ {0..11}`:
$$y = ys \bmod 5, \quad \text{pal\_can} = (2y + 2 + (b - 2) \bmod 12) \bmod 10, \quad k = \left(\lfloor \text{pal\_can}/2 \rfloor + (\lfloor b/2 \rfloor \bmod 3)\right) \bmod 5$$
Ánh xạ `Cục = (4, 2, 6, 5, 3)[k]` (Kim `4`, Thủy `2`, Hỏa `6`, Thổ `5`, Mộc `3`) khớp **`120/120` cặp** với hệ thống đối soát (`0` sai lệch).
- **Giải mã đại số sự lặp đôi Cục ở Đợt 1:** Đặt cặp cung $q = \lfloor b/2 \rfloor$. Với `Dần–Mão` ($q=1$), $k = (y + 1 + 1) \bmod 5 = (y + 2) \bmod 5$; với `Tuất–Hợi` ($q=5$), $k = (y + 5 + 2) \bmod 5 = (y + 2) \bmod 5$. Hai cặp cung này **luôn cho cùng một Cục với mọi Can năm**.

### 4.2. Độ phân giải mã băm 5 tầng sao trên `518.400` khe sinh
*(**`Shannon entropy`** — lượng thông tin trung bình tính bằng bit; tối đa lý thuyết là $\log_2(518.400) = 18,98371\text{ bit}$.)*

| Tầng tổ hợp sao | Số trạng thái phân biệt | Hệ số nén (khe/trạng thái) | `Entropy` (bit) | Hiệu suất (%) | Số khe/ô (`min–max`) |
|---|---:|---:|---:|---:|---:|
| 1. Mệnh + 14 chính tinh (`144` khuôn) | `144` | `3.600,00×` | `7,1265` | `37,54%` | `2.016 – 4.896` |
| 2. + Thân + Cục + Chiều Đại Vận | `8.640` | `60,00×` | `12,9947` | `68,45%` | `24 – 96` |
| 3. + Lục Cát/Sát + Lộc Tồn + Tứ Hóa | `69.120` | `7,50×` | `15,9947` | `84,25%` | `3 – 12` |
| 4. + Thái Tuế/Bác Sĩ/Tuần/Triệt/Đẩu Quân/Diêu | `207.360` | `2,50×` | `17,5797` | `92,60%` | `1 – 4` |
| **5. + Tam Thai/Bát Tọa/Quang/Quý (theo ngày)** | **`456.192`** | **`1,14×`** | **`18,7286`** | **`98,66%`** | **`1 – 3`** |

- **Thông tin tương hỗ (`Mutual Information` — lượng bit chung khi biết 1 cung suy ra cung kia):** Cung Mệnh chỉ có `39` tập chính tinh khác nhau (`H(Mệnh) = 4,8459 bit`). Biết chính tinh tại Mệnh khóa cứng **`72,70%` (`Thiên Di`, `3,5231 bit`) đến `80,87%` (`Tài Bạch` và `Quan Lộc`, `3,9190 bit`)** thông tin chính tinh của mọi cung khác!

---

### Thí nghiệm 5 — Thiên văn `NASA JPL de440s.bsp` & 3 cú sốc lịch pháp (bài kiểm định lịch sử + bài kiểm định lịch sử)

Quét toàn bộ **`55.152` ngày (`1900-01-01` → `2050-12-31`)** bằng lịch thiên văn ngoại tuyến `de440s.bsp` tại `12:00 UTC+7`.

### 5.1. Cái khớp vật lý thật vs cái bị `BÁC BỎ`
- **Chu kỳ thiên văn thật đo trực tiếp trên `151` năm:**
 - Pha Mặt Trăng (**`syzygy`** — vị trí thẳng hàng Trăng–Trời định ngày âm): `r_cos = 0,98815`, `r_sin = 0,98897`, sai số góc trung bình **`MAE = 7,127°`** (`SD = 6,583°`).
 - **Mộc Tinh:** `30,3500°/năm` (chu kỳ **`11,8616 năm`**); **Thổ Tinh:** chu kỳ **`29,4161 năm`**.
 - **Chu kỳ giao hội Mộc–Thổ:** `19,8765 năm` ⇒ **`3` chu kỳ = `59,6296 năm`** (khớp rất sát chu kỳ `60` năm Lục Thập Hoa Giáp!).
 - **Tốc độ trôi pha *"siêu thần"* của Mộc Tinh so với Thái Tuế đều `30°/năm`:** **`+0,3500°/năm`** — cứ **`85,71 năm` trôi `1` cung** (`151` năm đã lệch **`1,76` cung**!).
- **Phép thử `Tử Vi(d, c)` vs 7 thiên thể (`10.000` hoán vị khối tháng âm, `Bonferroni 8`, `α_adj = 0,00125`):**

| Thiên thể | `R²` mức ngày | `R²` kiểm định | Trung bình mô hình rỗng | `p_perm` | `p_Bonf (8)` | Phán quyết |
|---|---:|---:|---:|---:|---:|---|
| Sun (Mặt Trời) | `0,000002` | `0,000062` | `0,001076` | `0,99310` | `1,00000` | **`BÁC BỎ`** |
| Moon (Mặt Trăng) | `0,000010` | `0,000039` | `0,001072` | `0,99690` | `1,00000` | **`BÁC BỎ`** |
| Mercury (Thủy Tinh) | `0,000001` | `0,000043` | `0,001073` | `0,99760` | `1,00000` | **`BÁC BỎ`** |
| Venus (Kim Tinh) | `0,000001` | `0,000064` | `0,001074` | `0,99270` | `1,00000` | **`BÁC BỎ`** |
| Mars (Hỏa Tinh) | `0,000002` | `0,000153` | `0,001078` | `0,97130` | `1,00000` | **`BÁC BỎ`** |
| Jupiter (Mộc Tinh) | `0,000002` | `0,000097` | `0,001071` | `0,98480` | `1,00000` | **`BÁC BỎ`** |
| Saturn (Thổ Tinh) | `0,000005` | `0,000219` | `0,001086` | `0,94041` | `1,00000` | **`BÁC BỎ`** |
| `Moon − Sun` (góc pha) | **`0,079592`** | **`0,079592`** | `0,000036` | `0,00010` | `0,00080` | *Tiếng vọng cơ học của ngày âm `d`* |

### 5.2. Ba cú sốc lịch pháp thực tế ở Việt Nam
1. **Lịch Âm Việt Nam (`UTC+7`) vs Trung Quốc (`sxtwl UTC+8`):** Lệch **`2.003 / 55.152` ngày (`3,632%`)** (`1.560` ngày lệch `lunar_day`, `495` ngày lệch tháng/nhuận, `37` ngày lệch năm âm); **làm nhảy khuôn `(Mệnh, Tử Vi)` trên `20.178 / 661.824` khe ngày-giờ (`3,049%`)**. Lệch ngày mùng 1 Tết đúng **`8` năm**: `1903, 1935, 1965, 1968, 1969, 1985, 2007, 2030`.
2. **Lưới lịch sử thật `1900–2050` vs lưới đều `518.400` (bài kiểm định lịch sử):** `Ngày 30` âm chỉ xuất hiện **`991` lần** so với `ngày 29` (`1.867` lần, tỉ lệ **`0,5308`**). Trong **`56` tháng nhuận**, định luật `Kepler` (Trái Đất đi nhanh hơn ở cận điểm mùa đông) ép phân bố tháng nhuận về `[0, 7, 6, 9, 12, 9, 6, 4, 1, 1, 1, 0]` — **tháng Giêng và tháng Chạp đều `0` lần nhuận**. Tuy vậy, khoảng cách tổng biến thiên **`TVD(144 khuôn) = 0,00991`** (mức lệch tổng thể nhỏ ~`1%`, nhưng khuôn lệch mạnh nhất lệch tương đối **`8,127%`**).
3. **Giờ đồng hồ giấy khai sinh vs Giờ Mặt Trời thật (`Equation of Time` — phương trình thời gian `±16` phút + kinh độ + đổi giờ `1943–1975`):** Lấy mẫu `96` mốc/ngày (`15` phút/mốc, đã kiểm parity khớp tuyệt đối `200/200` mẫu với `core.true_solar_time.gio_mat_troi`; lưu ý trong `1947–1954` hàm giữ `tru=0` khi chưa hỏi vùng Pháp/kháng chiến):

| Thành phố | `1943–1975` lệch TB (phút) | `1943–1975` **đổi giờ/ngày** | `1976–2025` lệch TB (phút) | `1976–2025` **đổi giờ/ngày** |
|---|---:|---:|---:|---:|
| **TP. Hồ Chí Minh** (`106,70°E`, Nam) | `35,31` | **`31,53%`** *(đổi ngày âm `2,63%`)* | `8,85` | `5,10%` |
| **Đà Nẵng** (`108,22°E`, Nam) | `33,71` | **`29,65%`** *(đổi ngày âm `2,47%`)* | `13,09` | `6,13%` |
| **Điện Biên** (`103,02°E`, Bắc) | `15,77` | `16,76%` | `10,21` | **`12,19%`** |
| **Hà Nội** (`105,85°E`, Bắc) | `12,50` | `11,03%` | `7,52` | `6,58%` |

---

### Thí nghiệm 6 — Không gian con `SVD` hạng 2 của Độ Sáng (bài kiểm định lịch sử) & Kiểm tra cuối `Tứ Hóa`

### 6.1. Phát hiện trục ẩn chung `v1` bất biến xuyên cả `3` sách (`12` sao trừ Nhật/Nguyệt)
*(**`SVD`** — phân rã giá trị kỳ dị giúp lộ ra trục dao động chung ẩn dưới bảng `12 × 12` sao-cung; `20.000` phép hoán vị trong từng hàng sao.)*

| Sách | `s1` (% phương sai) | `p(s1)` | `s1 + s2` (%) | `p(s1+s2)` | `s1 + s2 + s3` (%) |
|---|---:|---:|---:|---:|---:|
| **`TT_161`** *(Toàn Thư Hán)* | **`44,71%`** *(null `28,59%`)* | `0,00015` | **`66,29%`** *(null `49,69%`)* | `0,00010` | `78,75%` |
| **`TB_168`** *(Tân Biên)* | **`40,42%`** *(null `27,31%`)* | `0,00055` | **`65,80%`** *(null `47,84%`)* | `0,00005` | `78,60%` |
| **`TC_168`** *(Trung Châu)* | **`44,50%`** *(null `26,67%`)* | `0,00005` | **`61,42%`** *(null `46,88%`)* | `0,00015` | `76,25%` |

- *(Kiểm nhạy `TT_168`: `s1 = 45,23%`, `s1+s2 = 66,92%`, `|cos(v1 vs TT_161)| = 0,9942`.)*
- **Độ trùng trục ẩn giữa 3 sách (`|cos(v1_A, v1_B)|` / trung bình cos không gian con hạng 2):**
 - `TT_161 ↔ TC_168`: **`abs(cos v1) = 0,9708`** · hạng 2 = **`0,8711`** (`[0,9913, 0,7508]`)
 - `TB_168 ↔ TC_168`: **`abs(cos v1) = 0,9302`** · hạng 2 = `0,7516`
 - `TT_161 ↔ TB_168`: **`abs(cos v1) = 0,9082`** · hạng 2 = `0,7541`
- **Tọa độ trục `v1` (`TT_161`):** **`Tứ Mộ` toàn DƯƠNG** (`Thìn +0,2843`, `Tuất +0,3267`, `Sửu +0,2550`, `Mùi +0,2689`) cùng `Ngọ +0,2630`, `Tý +0,1412`; **`Tỵ -0,4431`, `Hợi -0,5190`, `Mão -0,2126`, `Thân -0,2148`, `Dậu -0,1691` toàn ÂM** (`Dần ≈ 0`). Đây là **bằng chứng đại số mạnh nhất** cho thấy 3 bảng cổ dùng chung **một quy ước "đất tĩnh/Tứ Mộ vs đất động/Tứ Sinh-Bại"** ẩn dưới lớp chữ Hán bị chép lệch!

### 6.2. `LOOCV` vs `LOPO-CV` vuông góc & Kiểm định `Fisher` biên tập `Tân Biên` (bài kiểm định lịch sử)
*(**`LOOCV`** — giữ lại 1 ô để dự đoán từ các ô còn lại; **`LOPO-CV ±3`** — đoán chỉ từ 2 cung vuông góc `b±3`, cắt đứt hoàn toàn rò rỉ từ đối cung `+6`.)*

| Phép kiểm (`Bonferroni 15`) | `TT_161` (`r`, `p_Bonf`) | `TB_168` (`r`, `p_Bonf`) | `TC_168` (`r`, `p_Bonf`) | Phán quyết |
|---|---|---|---|---|
| `doi_cung_mod6` | `+0,6904`, `0,00075` | **`+0,7886`, `0,00075`** | `+0,6256`, `0,00075` | **`ĐẠT_TÍN_HIỆU`** |
| `sinh_vuong_mo_mod3` *(còn dính đối cung)* | `+0,5244`, `0,00075` | `+0,4640`, `0,00075` | `+0,3985`, `0,00075` | `ĐẠT` *(nhưng ăn ké `+6`!)* |
| **`LOPO_ortho_plus_minus_3`** *(cắt `+6`)* | `+0,2944`, `0,38323` | `+0,1368`, `1,00000` | `+0,1339`, `0,52722` | **`BÁC BỎ`** |
| `tam_hop_mod4` | `+0,0252`, `1,00000` | `-0,0106`, `1,00000` | `-0,1482`, `1,00000` | **`BÁC BỎ`** |
| `am_duong_mod2` | `+0,2644`, `0,56547` | `+0,2677`, `0,03300` | `+0,0629`, `0,56772` | **`BÁC BỎ`** |

- **`Fisher exact` (bài kiểm định lịch sử):** `TB_168` có **`61/72` (`84,72%`)** cặp đối cung khớp tuyệt đối (**`6/12` sao** đối xứng `6/6`) cao vượt trội so với `TC_168` (`44/72 = 61,11%`, `1/12` sao; **`p_greater = 0,00122`, `p_two = 0,00244`**) và nhỉnh hơn `TT_161` (`46/66 = 69,70%`, `1/12` sao; `p_greater = 0,02791`).

### 6.3. Hai phép thử đại số cuối cùng cho `Tứ Hóa` (`20.000` hoán vị, cả 5 phái)
- **Ngũ hành `Can năm × Sao Hóa` (`Thập Thần Thiên Can`):** **0/20** cặp `(phái, hóa)` đạt kể cả `p < 0,05` (`mac_dinh`: `p_chi2 = 0,0663..1,0000`, `p_directed = 0,0785..0,8084`) → **`BÁC BỎ`**.
- **Bước nhảy `mod 11` trên chuỗi `LOC_QUYEN_WALK` (`Khoa` & `Kỵ`):** Toàn bộ 5 phái cho `p = 0,35463..0,83361` → **`BÁC BỎ`**.

---

### Thí nghiệm 7 — Dị bản `Toàn Thư`, Độ lệch đa phái, Ngữ nghĩa `TF-IDF` & Cơ chế "nghe rất đúng"

### 7.1. Giải phẫu `101` dị bản `Toàn Thư` (bài kiểm định lịch sử) & lệch công thức đa phái (bài kiểm định lịch sử)
- **`101` dị bản chữ Hán** (di_ban_toan_thu.dữ liệu):
 - **`12` (`11,88%`) đảo cực cát↔hung** *(ví dụ: `诸吉合照` vs `诸凶合照`, `福非轻` vs `祸非轻`, `作祸无深` vs `作祸忧深`, `无祸危` vs `有祸危`)* — vượt xa ngưỡng cảnh báo `5%`!
 - **`47` (`46,53%`) nhầm tên sao / thiên can / địa chi / ngũ hành** *(ví dụ: `廉贞水` vs `廉贞火`, `贪狼火` vs `贪狼木`, `武曲之全` vs `武曲之金`, `甲子辰` vs `申子辰`, `化气为阴` vs `化气为荫`)*!
 - **`42` (`41,58%`) khác biệt cú pháp / từ vựng**.
- **Phú cổ `Q4` (`786` dòng) & độ lệch trên `518.400` lá giữa các phái:** Riêng cặp **`Hỏa Tinh / Linh Tinh`** đổi vị trí trên **`91,67%`** lá (`Toàn Thư` cố định giờ Tý vs `engine`), **`83,33%`** lá (`Tân Biên` vs `engine`), **`25,00%`** lá (`Đằng Sơn` vs `engine`); **`Thiên Khôi / Thiên Việt`** đổi vị trí trên **`10,00%`** lá (`Toàn Thư` vs `Tân Biên`, năm Canh).

### 7.2. Độ đặc hiệu ngữ nghĩa `TF-IDF` — Không phải toàn lời `Barnum`! (bài kiểm định lịch sử)
*(**`TF-IDF`** — trọng số từ ngữ đặc trưng; **`cosine`** — độ giống nhau góc giữa 2 văn bản.)*
- Trên **`640` đoạn `sao_noi_dung`** (chỉ-đọc `wiki.dữ liệu?mode=ro`, từ điển `1.115` từ):
 - `cosine` nội cùng sao = **`0,1007`** vs liên sao khác nhau = **`0,0463`** (chênh `+0,0544`, null `0,000016`, **`p = 0,0001`**).
 - Độ chính xác **`LOOCV` đoán đúng 1 trong 14 chính tinh: `81,56%`** (gấp **`11,4×`** mức đoán mò `7,14%`!).
- **Đồng dạng ngữ nghĩa xuyên 3 sách độc lập (`10.000` hoán vị):**
 - `Toàn Thư ↔ Trung Châu`: `top-1 = 4/14` (`28,6%`), `top-3 = 8/14` (`57,1%`), **`p_trace = 0,0001`**.
 - `Toàn Thư ↔ Tân Biên`: `top-1 = 3/14` (`21,4%`), `top-3 = 7/14` (`50,0%`), **`p_trace = 0,0006`**.
 - `Trung Châu ↔ Tân Biên`: `top-1 = 1/14` (`7,1%`), `top-3 = 6/14` (`42,9%`), **`p_trace = 0,0019`**.

### 7.3. Vì sao lá số sai vẫn "nghe rất đúng"? (Phủ mâu thuẫn & Sụp đổ `Jaccard`)
- **Phủ đồng thời `Cát` & `Hung/Trung` trên toàn bộ `518.400` lá:**
 - Chỉ tính cách **trọn**: `81,62%` có `≥ 1` cách `cát`, `60,57%` có `≥ 1` cách `hung/hai mặt`, **`48,70%`** có **CẢ HAI cùng lúc**.
 - Tính cả cách **`bi_pha`**: `85,56% cát`, `64,47% hung/hai mặt`, **`54,63%`** có **CẢ HAI cùng lúc**.
- **Độ phân biệt (`Jaccard distance`, `20.000` cặp ngẫu nhiên):** `0,9391` trên vector `372 bit` và `0,9686` trên tập cách cục (tạo cảm giác "mỗi lá số rất riêng biệt").
- **Phép thử sụp đổ đầu vào (`4.000` lá mẫu phân tầng):**

| Nhiễu đầu vào | Đổi chính tinh cung Mệnh | Độ trùng cách cục (`Jaccard`) | Số cách trọn còn lại trên **lá SAI** |
|---|---:|---:|---:|
| **Lệch `1` giờ sinh (`+1 chi`)** | **`94,12%`** | **`0,0233` (`2,33%`)** | **`2,962` cách** |
| **Lệch `1` ngày âm** *(VN vs TQ)* | **`88,17%`** | **`0,3040` (`30,40%`)** | **`2,943` cách** |

> **Chìa khóa hiểu trọn câu hỏi của anh Thắng:** Lá số Tử Vi có khả năng tạo ra bộ khung mô tả **rất sắc nét, rất phân biệt (`LOOCV 81,56%`, `Jaccard 0,94–0,97`)**, nên người đọc dễ tin rằng "phải có toán học chính xác đứng sau". Thực tế, **toán học đứng sau là đại số tổ hợp/hệ ký hiệu rất chặt (`98,66%` entropy, `SVD |cos|=0,91–0,97`)** — *nhưng* nó **không gắn với lực hành tinh (`7/7 BÁC BỎ`)**, bị nhiễu bởi `31,53%` lệch giờ `1943–1975`, `3,63%` lệch lịch VN/TQ, `83%–92%` lệch Hỏa/Linh và `11,88%` dị bản đảo cực. Nếu không có **kiểm mù `pre-registered` (bài kiểm định lịch sử)** ngoài đời thật, ngay cả một lá số **sai hoàn toàn giờ sinh (`Jaccard = 2,33%`)** vẫn in ra gần `3` cách cục mạch lạc y như thật!

---

### Bảng Tổng Hợp Sự Thật 3 Cột (Hợp nhất Đợt 1 + Đợt 2 cho độc giả Anh Thắng)

| [1] TOÁN HỌC & VĂN BẢN ĐÃ CHỨNG MINH (`CHẮC`) | [2] GIẢ THUYẾT MỞ (cần dữ liệu đời thật) | [3] MÊ LẦM / NGỤY KHOA HỌC / LỖI (`LOẠI`) |
|---|---|---|
| Công thức đóng `Tử Vi(d, c)` (`150/150`) & Nạp Âm Cục (`120/120`, `Dần=Tuất`, `Mão=Hợi`); `144` khuôn lệch `2,43×` (`21/134` cách méo `≥ 20%`). | **bài kiểm định lịch sử Kiểm mù `double-blind` (`pre-registered`):** Chưa có tập dữ kiện đời thật ẩn danh khách quan để đo độ đúng dự báo ngoài đời (đây là chốt chặn cuối cùng không thể thay bằng toán nội tại). | **`7/7` thiên thể `NASA JPL`** (`Sun..Saturn`) có liên hệ với vị trí `Tử Vi(d, c)` (`R² ≤ 0,00022`, `p_Bonf = 1,00`). |
| Độ phân giải `5` tầng đạt **`456.192 / 518.400`** (`98,66%` entropy); cung Mệnh khóa cứng `72,7%–80,9%` bit của 11 cung còn lại. | Gốc lịch sử của **ánh xạ `can → sao` trong `Hóa Khoa`** và lý do 3 sách độ sáng cùng chia trục `SVD v1` (`Tứ Mộ` dương vs `Tỵ/Hợi/Mão/Dậu` âm). | Ẩn dụ vật lý giả (`metaphor_not_proof`) của Đằng Sơn (*sóng hấp dẫn, bẻ cong không-thời-gian, lượng tử, sửa gen*) & "cân bằng `1/3` Hóa Khoa". |
| **Không gian con `SVD` hạng 2** xuyên cả 3 sách (`61,4%–66,3%` phương sai, **`abs(cos v1) = 0,908–0,971`**) + `Tân Biên` đối xứng hóa vượt `Trung Châu` (`Fisher p = 0,00122`). | Giải mã **`H2b` (Nhật/Nguyệt ngày–đêm `r = 0,50–0,69`)** trên bản cổ Đạo Tạng chưa bị chỉnh sửa. | Thuyết Ngũ hành sinh-khắc, Trường Sinh, Thập Thần Can×Sao (`p = 0,07–1,00`), bước nhảy `mod 11` (`p = 0,35–0,83`), và `LOPO ±3` vuông góc (`p_Bonf ≥ 0,38`). |
| Chuỗi `Lộc–Quyền` sát cung ở `mod 12` thật (`p = 0,00018`); **14 chính tinh tách bạch ngữ nghĩa (`LOOCV 81,56%`, `p = 0,0001`)**. | Đối chiếu từng lá mẫu cụ thể trong ảnh gốc `Toàn Thư Q4` (`Hỏa/Linh` theo chi năm vs giờ sinh). | "2 tam hợp tương sinh là thiết kế hiếm" (`50%`/bộ ngẫu nhiên); tin lá số đơn lẻ khi chưa xử lý lệch giờ `1943–1975` (`31,53%`), lịch VN/TQ (`3,63%`) & dị bản đảo cực (`11,88%`). |
| `48,70%` lá ôm cả `cát` & `hung/hai mặt` (`54,63%` gồm `bi_pha`); sai `+1 giờ` làm `Jaccard` cách cục sụp còn **`2,33%`** nhưng vẫn sinh **`2,96` cách trọn**. | Quy trình chuẩn hóa đa phái khi hiển thị (`kept_all` + cảnh báo biên giờ `±15` phút + chọn lịch VN/TQ). | Coi 1 bảng độ sáng duy nhất hay 1 bảng `Hỏa/Linh`, `Tứ Hóa` là "chân truyền tuyệt đối không có lỗi chép". |

---

### Lệnh tái lập (đã chạy thành công)

- `kiem_chung_dot_2.py`: **`24,78` giây**, **thành công**.
- `bộ kiểm thử`: **`26/26 passed in 0,52s`**, **thành công**.

## Chương 3. Đối chiếu 114 lá mẫu Toàn Thư, phả hệ Đạo Tạng và kiểm mù

> **Pháp y `114` lá số cổ *Toàn Thư* Quyển 4 · Phả hệ văn bản 600 năm (*Đạo Tạng* `1445` → Cuối Minh `1568+` → Hiện đại) · Động lực học `Vận Hạn` (`120.000` nhân-năm) · Kiểm định mù đôi ngoài tập mẫu bài kiểm định lịch sử**
> - **Mã nguồn tái lập:** hệ thống đối soát (`SEED = 20261230`, `8.82s`, thành công)
> - **Dữ liệu số gốc:** hệ thống đối soát
> - **Kiểm thử tự động Đợt 1–3:** `32/32 passed in 6.23s` (thành công) — `test_kiem_chung_dot_1.py`, `test_kiem_chung_dot_2.py`, `test_kiem_chung_dot_3.py`
> - **Ranh giới dữ liệu:** `0` dữ liệu khách hàng đời tư OZ, `0` khóa bí mật, `0` tệp ngoài 3 thư mục nghiên cứu được chạm.

---

### 0. Tóm Tắt Điều Hành (`<= 30 giây` cho độc giả Anh Thắng)

**Câu trả lời cuối cùng của sứ mệnh `/goal` — sự thật về "vì sao Tử Vi trông như toán học chặt chẽ và đoán rất trúng":**

Tử Vi **CÓ** một lõi toán học đồng hồ lịch pháp và đại số tổ hợp cực kỳ tinh xảo (`456.192` khuôn lá, hiệu suất mã hóa `98.66%` Shannon, nhảy vọt `264.0×` độ phân giải so với hệ 18 Phi Tinh *Đạo Tạng* `1445 CE`), **CỘNG** với bộ 14 hình mẫu tâm lý có độ đặc hiệu ngôn ngữ cao (`81.56%` so với ngẫu nhiên `7.14%`). **NHƯNG** khi tháo rời thiên kiến chọn lá (*cherry-picking*), lỗi chép mộc bản, hiệu ứng Barnum (*hiệu ứng tả chung ai nghe cũng thấy đúng mình* — `48.70%` lá tĩnh và `71.77%` năm động báo động kép cùng tốt lẫn xấu), và đưa ra **kiểm định mù đôi ngoài tập mẫu** (*double-blind out-of-sample* — chấm điểm trước khi mở nhãn kết cục thật), **không có bất kỳ phép thử dự đoán định mệnh nào vượt qua ngưỡng ý nghĩa thống kê sau hiệu chỉnh đa giả thuyết (`0/6` phép thử `p_Bonf < 0.01`)**.

### Sơ Đồ Tổng Hợp Kiến Trúc Sự Thật Của Tử Vi (`Đợt 1–3`)

### Bảng Đèn 3 Màu Tổng Kết 11 Thí Nghiệm Thực Chứng (`TN1–TN11`)

| Đợt | Thí nghiệm | Kết quả lõi đo được | Phán quyết |
|---|---|---|---|
| **Đợt 1** | `TN1` Đại số `Tử Vi(d,c)` & `144` khuôn | Công thức đóng khớp `150/150`; lệch phân phối `2.4286×` làm méo `21/134` cách cục `≥20%` | 🟢 **CHẮC** (Toán học nội tại) |
| **Đợt 1** | `TN2` Độ sáng `161` ô × `20.000` hoán vị | `Toàn Thư ↔ Tân Biên` chỉ khớp `54/161` (`33.54%`); bác bỏ Ngũ hành/góc chiếu/gương Dần-Thân | 🔴 **BÁC BỎ** (Công thức vật lý độ sáng) |
| **Đợt 1** | `TN3` Đồ thị `Tứ Hóa` & `Hóa Khoa` | Chuỗi `Lộc–Quyền` chặt (`p = 0.00018`); `Hóa Khoa` trượt cả `6` giả thuyết đại số | 🟡 **MỞ / BÁC BỎ** (Khoa là ghép quy ước) |
| **Đợt 2** | `TN4` Công thức đóng `Cục` & `Shannon` | `Cục` khớp `120/120`; `456.192/518.400` khuôn (`18.7286 bits`, `98.66%` hiệu suất) | 🟢 **CHẮC** (Kiến trúc mã hóa) |
| **Đợt 2** | `TN5` Thiên văn NASA `de440s.bsp` (`55.152` ngày) | `7/7` hành tinh trượt `Tử Vi(d,c)` (`R² ≤ 0.00022`, `p_Bonf = 1.00`); giờ thật TP.HCM lệch `31.53%` | 🔴 **BÁC BỎ** (Liên hệ thiên văn trực tiếp) |
| **Đợt 2** | `TN6` Cấu trúc ẩn `SVD` độ sáng & Đằng Sơn | Bảo tồn `SVD Rank-2` (`61.4%–66.3%`) + đối xung `+6`; bác bỏ bộ ba sinh của Đằng Sơn | 🟡 **ĐA PHÁI** (Cấu trúc thẩm mỹ cổ) |
| **Đợt 2** | `TN7` Ngữ nghĩa `TF-IDF` & Hủy hoại `+1h` | Phân biệt `14` sao đạt `81.56%`; lệch `1h` phá `97.67%` cách cục nhưng vẫn bắn `2.962` cách giả | 🟢 **CHẮC** (Giải thích cơ chế ảo giác) |
| **Đợt 3** | `TN8` Pháp y `114` lá cổ *Toàn Thư* Q4 | `19/113` (`16.81%`) lỗi cấu trúc; `21/34` sai năm sinh + `1` hư cấu (*Điêu Thuyền*); mốc `≥ 1568 CE`; nhóm Phú Quý được tô hồng (`z = +4.258`, `p = 0.0001`) | 🔴 **BÁC BỎ** (Huyền thoại Trần Đoàn & độ sạch Q4) |
| **Đợt 3** | `TN9` Phả hệ văn bản `600` năm (`1445 → nay`) | *Đạo Tạng 1445*: `0/8` chính tinh cốt lõi, `0` Cục, `0` Tứ Hóa; nhảy `+7.9737 bits` (`264×`) thế kỷ 16; `4` bảng độ sáng tách `2` cụm | 🟢 **CHẮC** (Lịch sử tiến hóa thuật toán) |
| **Đợt 3** | `TN10` Động lực học `Vận Hạn` (`120.000` nhân-năm) | Lệch `1h` đổi Cục `50%` & Đại Vận tuổi 35 `90%`; `100%` lá có `Tự Hóa`; `71.77%` năm báo động kép; `100%` thập kỷ có cảnh báo | 🟢 **CHẮC** (Chứng minh Barnum thời gian) |
| **Đợt 3** | `TN11` Kiểm định mù đôi bài kiểm định lịch sử ngoài tập mẫu | `0/6` phép thử ngoài tập đạt `p_Bonf < 0.01`; năm thảm kịch thật có điểm hung thấp hơn `10` năm trước (`diff = -0.125`, `p = 0.6907`) | 🔴 **BÁC BỎ** (Năng lực tiên tri định mệnh) |

---

### 1. Thí Nghiệm 8 (`TN8`) — Giải Phẫu Pháp Y `114` Lá Số Mẫu Cổ *Toàn Thư* Quyển 4

### 1.1. Lỗi In Mộc Bản & Đối Chiếu OCR `14` Chính Tinh
Trên `114` lá số mẫu trong hệ thống đối soát kết hợp bảng nhận dạng ký tự quang học (`OCR` — đọc ảnh 12 ô) `la_so_mau_12_o_toan_thu_quyen4.dữ liệu`:

| Chỉ số pháp y cấu trúc | Số đo thật | Diễn giải |
|---|---:|---|
| Tổng số lá số mẫu trong *Toàn Thư* Q4 | `114` | `1` lá khuyết dòng sinh (`#59`: `□未年九月□`), `113` lá đủ dữ kiện |
| Lá bị ghi chú phân xử lỗi (`phan_xu`) | `13 / 113` | `4` nhãn Cục **phi vật lý** (`木二局` ở `#2` Tử Lộ; `水三局` ở `#38` Chu Bột, `#96` Kỵ Thái Giám, `#102` Nạp Túc) + `9` lá lệch nhãn Cục hoặc sai dòng sinh |
| Lá vẽ lệch vị trí `Tử Vi` so với ngày sinh in (`lech_ngay`) | `6 / 113` | `#3` Nhan Hồi, `#5` Đoan Mộc Tứ, `#19` Trương Lương, `#73` Ân Luân, `#77` Hàng Khoan, `#98` Hồ Tổng Chế |
| **Tổng lá có lỗi cấu trúc (Cục / dòng sinh / ngày vẽ)** | **`19 / 113` (`16.81%`)** | Gần 1/6 tập mẫu "kinh điển" tự mâu thuẫn toán học ngay trong bản in gốc |
| Khớp `OCR 14 chính tinh` theo `dòng sinh tính lại` | `1.028 / 1.166` (`88.16%`) | `95` lá khớp `100%` các sao đọc được |
| Khớp `OCR 14 chính tinh` theo `cuc_in` | `1.012 / 1.123` (`90.12%`) | Loại trừ `4` lá có Cục phi vật lý |
| Khớp `OCR 14 chính tinh` theo **`Tử Vi vẽ trên hình`** | **`1.088 / 1.098` (`99.09%`)** | `97` lá khớp `100%` — chứng tỏ thợ khắc gỗ chép sai chữ dòng sinh/nhãn Cục nhiều hơn là vẽ sai sao vòng Tử Vi |

### 1.2. Kiểm Toán Niên Đại Lịch Sử (*terminus post quem* — mốc sớm nhất có thể biên soạn)
Đối chiếu `34` nhân vật xác định danh tính rõ trong `114` lá Q4 với **Chính Sử (*Nhị Thập Tứ Sử*)**:
- **Khớp chính xác Can-Chi năm sinh:** `5` nhân vật — nổi bật là cụm đại thần giữa–cuối nhà Minh: **`#87` Nghiêm Giới Khê (Nghiêm Tung, `1480 Canh Tý 1/22`)**, **`#90` Đàm Nhị Hoa (Đàm Luận, `1520 Canh Thìn`)**, **`#92` Bùi Ứng Chương (`1537 Đinh Dậu`, đậu Tiến sĩ năm `1568`, làm Thượng thư thập niên `1580–1590`)**, cùng `#56` Quách Tử Nghị (`697 Đinh Dậu`) và `#111` Gia Cát Lượng (`181 Tân Dậu`).
- **Khớp năm nhưng sai tháng/ngày so với sử liệu:** `3` nhân vật — `#1` **Khổng Tử** (`551 TCN Canh Tuất`; *Sử Ký / Công Dương / Cốc Lương* chép tháng 8 hoặc 10 ngày 21/27, Q4 in `11/01`!), `#3` Nhan Hồi, `#66` Lý Tự Nguyên (*Cựu Ngũ Đại Sử* chép `9/9`, Q4 in `9/5`).
- **Sai hẳn Can-Chi năm sinh so với Chính Sử:** **`21 / 34` nhân vật** — điển hình: `#18` Hạng Vũ (sử `232 TCN Kỷ Tỵ` vs Q4 `Đinh Mão`), `#20` Hàn Tín (`Canh Ngọ` vs `Giáp Tuất`), `#19` Trương Lương (`Tân Mùi` vs `Giáp Ngọ`), `#49` **Hán Quang Vũ Lưu Tú** (*Hậu Hán Thư* chép `5 TCN Ất Mão 12/6` vs Q4 `Bính Thìn 6/1`), `#50` Vương Mãng (`Bính Tý` vs `Giáp Thân`), `#51` Dương Quý Phi (`Kỷ Mùi` vs `Giáp Tý`), `#58` Lý Bạch (`Tân Sửu` vs `Bính Thìn`), `#69` Triệu Phổ (`Nhâm Ngọ` vs `Nhâm Thìn`), `#71` **Bạch Cư Dị** (*tự chép `772 Nhâm Tý 1/20`* vs Q4 `Ất Hợi 3/27`), `#75` Lữ Mông Chính, `#95` Thường Ngộ Xuân (`Canh Ngọ` vs `Tân Mão`), `#109` Lữ Thái Hậu, `#114` An Lộc Sơn (`Quý Mão` vs `Kỷ Mùi`).
- **Nhân vật hư cấu tiểu thuyết:** **`1` nhân vật — `#110` Điêu Thuyền** (không tồn tại trong *Tam Quốc Chí*, là nhân vật sáng tác trong *Tam Quốc Diễn Nghĩa*, nhưng Q4 vẫn in đủ ngày giờ sinh `Nhâm Tuất 8/23 giờ Dần` như người thật!).
- **Chưa rõ năm sinh trong Chính Sử:** `4` nhân vật (`#11` Tôn Tẫn, `#21` Triệu Cao, `#46` Dương Quốc Trung, `#67` Bạch Khởi).

> **Kết luận niên đại:** *Toàn Thư* Quyển 4 **KHÔNG** thể được viết bởi Trần Đoàn (`871–989`, Bắc Tống). Sự hiện diện của Bùi Ứng Chương (Tiến sĩ `1568`) khóa cứng mốc **`terminus post quem >= 1568 CE`** (biên tập hoàn chỉnh vào cuối thời Minh Vạn Lịch, khoảng `1570–1590+`), đồng thời việc in sai `21/34` năm sinh cổ nhân và đưa cả nhân vật hư cấu Điêu Thuyền vào cho thấy phần lớn lá cổ đại là **lá số minh họa gán ghép hậu nghiệm** để khớp cách cục trong Quyển 1.

### 1.3. Kiểm Định `Monte Carlo 20.000` Phép Lấy Mẫu — Thiên Kiến Chọn/Tô Hồng Cách Cục
Dùng phương pháp `Monte Carlo` (rút mẫu mô phỏng ngẫu nhiên lặp lại nhiều lần từ `4.000` lá nền đại diện không gian `518.400` lá) đo điểm ròng **`Cát - Hung`** (`cach_cuc_toan_thu.dữ liệu`):
- **Chuẩn nền `518.400` lá:** trung bình `2.2290 ± 1.8094` (độ lệch chuẩn mẫu `1.8094`).
- **Nhóm Phú Quý / Đắc Thế Q4 (`n = 101`):** trung bình **`3.0000`** (`3.1188` cát, `0.1188` hung) — **cao hơn nền `+0.7710`, `z = +4.258`, `p = 0.0001`** (`p-value` — xác suất ngẫu nhiên xảy ra nếu không có thiên kiến chọn lá).
- **Nhóm Bần Tiện / Yểu / Kỹ Nữ Q4 (`n = 7`):** trung bình `1.5714` (`1.8571` cát, `0.2857` hung) — thấp hơn nhóm Phú Quý `1.4286` điểm (`AUROC = 0.6754`, `p_one = 0.0446`, `p_two = 0.0953`).
- **Nhóm Tăng Đạo Q4 (`n = 5`):** trung bình `2.8000` (không thấp hơn nền).
- **Nhóm danh nhân sai năm sinh lịch sử (`n = 22`) vs khớp năm sinh (`n = 8`):** `3.0000` vs `2.2500` (`+0.7500`, `AUROC = 0.5994`, `p_one = 0.2177` — cùng xu hướng tô hồng nhưng cỡ mẫu nhóm khớp nhỏ nên chưa đạt ý nghĩa riêng).

---

### 2. Thí Nghiệm 9 (`TN9`) — Phả Hệ Văn Bản `600` Năm (`1445 → 1568+ → Hiện Đại`)

### 2.1. Bằng Chứng Hóa Thạch *Chính Thống Đạo Tạng* (`1445 CE`) & Bước Nhảy `264×` Thông Tin
Quét toàn văn `163.423` ký tự của hệ thống đối soát (*Chính Thống Đạo Tạng* thời Minh Anh Tông, sớm hơn *Toàn Thư* khoảng `125` năm):
- **Hệ thuật ngữ thực có:** Đầy đủ **`18/18` sao hệ `Chiếu Đởm Kinh` (18 Phi Tinh)** (ví dụ `紅鸞: 40`, `天庫: 30`, `紫微: 27`, `天虛: 27`, `天杖: 27`, `天貴: 26`, `天刃: 24`, `天哭: 24`, `天福: 22`, `天異: 22`, `天刑: 21`, `天印: 20`, `天壽: 20`, `天姚: 20`, `天祿: 18`) cùng thuật ngữ **Tử Bình Bát Tự** (`八字: 2`, `用神: 1`, `日主: 3`, `三合: 11`, `六合: 2`, `長生: 3`).
- **Những gì VẮNG MẶT TUYỆT ĐỐI (`0` lần xuất hiện, kiểm cả phồn thể lẫn giản thể):**
 - **`8/14` chính tinh cốt lõi hệ *Toàn Thư*:** `武曲 (0)`, `天同 (0)`, `廉貞 (0)`, `天府 (0)`, `貪狼 (0)`, `巨門 (0)`, `天相 (0)`, `天梁 (0)`.
 - **Cục Nạp Âm:** `水二局 (0)`, `木三局 (0)`, `金四局 (0)`, `土五局 (0)`, `火六局 (0)`, `納音/纳音 (0)`.
 - **Tứ Hóa:** `化祿/化禄 (0)`, `化權/化权 (0)`, `化科 (0)`, `化忌 (0)`.
- **Bước nhảy thông tin `Shannon entropy` (lượng thông tin phân biệt cấu hình, đo bằng bit):**

| Hệ thống lịch sử | Số cấu hình sao phân biệt | `Shannon entropy` (bits) | So sánh độ phân giải |
|---|---:|---:|---|
| `18 Phi Tinh` (*Đạo Tạng 1445* / `Chiếu Đởm Kinh` — không dùng ngày âm, không dùng Cục) | **`1.728`** (`12 × 12 × 12`) | **`10.75489`** | Gốc sơ khai thế kỷ 15 |
| `14 Chính Tinh + Phụ Tinh` (*Toàn Thư* cuối thế kỷ 16 — thêm `Tử Vi(ngày, Cục)`) | **`456.192`** | **`18.72861`** | **`+7.97372 bits` (`264.0×` chi tiết hơn)** |

> **Ý nghĩa lịch sử:** Hệ Tử Vi 14 chính tinh mà người Việt quen dùng **không hề rơi nguyên khối từ cổ đại**. Giữa năm `1445` và `1568`, các học giả cuối thời Minh đã tạo ra một bước tiến công nghệ tổ hợp (`264×`) bằng cách ghép phép chia lấy dư `Tử Vi(ngày âm, Cục Nạp Âm)` + cặp sao đối xứng `Thiên Phủ` + bảng `Tứ Hóa`.

### 2.2. Phả Hệ `26` Sách Tứ Hóa & `4` Bảng Độ Sáng
- **`26` sách Tứ Hóa (`tu_hoa_theo_sach.dữ liệu`):** `22` sách chép trọn bảng + `4` sách nhắc lẻ. Trong `13` sách máy trích đủ cả `10` can, tách thành **`6` cụm truyền bản** tính theo `Hamming distance` (số ô lệch trên `40` ô `10 can × 4 hóa`):
 - `6` can **đồng thuận tuyệt đối** ở mọi sách: `Giáp, Ất, Bính, Đinh, Kỷ, Quý`.
 - `4` can **phân nhánh lịch sử**: `Mậu` (`2` dị bản: *Hữu Bật* vs *Thái Dương*), `Canh` (`3` dị bản: *Khoa=Thái Âm/Kỵ=Thiên Đồng* vs đảo ngược *Khoa=Thiên Đồng/Kỵ=Thái Âm* vs *Thiên Phủ*), `Tân` (`4` dị bản), `Nhâm` (`2` dị bản: *Tả Phù* `11` sách vs *Thiên Phủ* `10` sách).
 - Các cụm chính so với bảng mặc định `bang_may`: `3` sách lệch `0/40`; `3` sách lệch `1/40` (`Nhâm Khoa = Thiên Phủ`); `3` sách lệch `2/40` (đảo `Canh Khoa/Kỵ`); `2` sách lệch `3/40` (cả `Canh` lẫn `Nhâm`); `1` sách lệch `3/40` (*Tam Hợp Phái*: `Mậu/Canh/Nhâm`); `1` sách lệch `1/40` (*Tân Biên*: `Tân Quyền = Thiên Lương`).
- **Ma trận phả hệ `4` bảng Độ Sáng (`do_sang_4_book_phylogeny`):**

| Cặp sách so sánh | Ô chung | Khớp chính xác | Tỷ lệ | Đảo ngược Sáng ↔ Hãm | `Spearman ρ` (tương quan thứ hạng) |
|---|---:|---:|---:|---:|---:|
| **`Tân Biên` ↔ `Luận Giải Các Chính Tinh`** | `147` | **`146`** | **`99.32%`** | `1` | **`0.9769`** |
| **`Toàn Thư Hán` ↔ `Trung Châu`** | `162` | `102` | `62.96%` | `4` | `0.8590` |
| `Toàn Thư Hán` ↔ `Tân Biên` | `162` | `59` | `36.42%` | **`14`** | `0.6016` |
| `Trung Châu` ↔ `Tân Biên` | `168` | `61` | `36.31%` | `11` | `0.6274` |
| `Trung Châu` ↔ `Luận Giải Các Chính Tinh` | `147` | `52` | `35.37%` | `10` | `0.6011` |
| `Toàn Thư Hán` ↔ `Luận Giải Các Chính Tinh` | `141` | `46` | `32.62%` | **`15`** | `0.5363` |

*(Ghi chú kỹ thuật: `Toàn Thư` trong bảng trên nạp từ `hinh` có `162` ô; chênh `1` ô so với `161` ô đã chuẩn hóa ở Đợt 1 không làm thay đổi cấu trúc tách **2 cụm hoàn toàn độc lập**: **Cụm Cổ Hán** và **Cụm Việt Nam Hiện Đại**.)*

---

### 3. Thí Nghiệm 10 (`TN10`) — Động Lực Học `Vận Hạn` & Định Lý Barnum Thời Gian

### 3.1. Chu Kỳ Đóng & Độ Nhạy Khi Lệch `1` Giờ Sinh (Quét Trọn `518.400` Lá)
- **Chu kỳ tất định:** `Đại Vận = 120 năm` (`12 cung × 10 năm`), `Lưu Niên Can-Chi = 60 năm`, vị trí cung `Lưu Niên = 12 năm`, `5 Lưu Tinh & Tứ Hóa Lưu Niên = 10 năm`.
- **Phân phối tuổi khởi `Đại Vận` (`Cục ∈ {2,3,4,5,6}`):** **đều tuyệt đối** (`103.680` lá cho mỗi Cục = `20.00%`).
- **Độ mong manh khi lệch `+1` giờ sinh:**
 - **`50.00%`** lá số bị **đổi tuổi khởi Đại Vận** (`|ΔCục| ≥ 1`).
 - **`90.00%`** lá số bị **đổi hẳn cung Đại Vận đang hành ở tuổi `35`**!

### 3.2. Mô Phỏng `120.000` Nhân-Năm (`2.000` lá × `60` năm đời người)
Kiểm chứng khớp tuyệt đối với engine gốc `van_han.py` trên `20/20` mẫu ngẫu nhiên (`phi_hoa_mismatches = 0`, `thuong_su_mismatches = 0`).

| Tín hiệu Vận Hạn | Tần suất nền (`120.000` nhân-năm) | Ý nghĩa toán học |
|---|---:|---|
| Lá số có **ít nhất `1` cung `Tự Hóa`** (nguyên cục) | **`100.00%`** | Kiểm chứng vét cạn `120/120` tổ hợp 14 chính tinh: `0` lá nào không có Tự Hóa (phân phối `1..6` cung!) |
| `Song Kỵ trùng phùng` (chồng 3 can Nguyên/Đại/Lưu) | **`28.02%`** | Khớp đúng lý thuyết xác suất trùng 3 can `1 - (10×9×8)/1000 = 28.0%` |
| `Song Lộc trùng phùng` (chồng 3 can) | **`28.02%`** | Xuất hiện **cùng xác suất** với Song Kỵ |
| `Lộc–Kỵ xung` (2 tầng hóa trái dấu cùng sao) | **`40.79%`** | Xảy ra ~4 năm trong mỗi 10 năm |
| `Lưu Kình / Lưu Đà` trùng hoặc xung bản mệnh | `26.03%` | Cứ ~4 năm gặp 1 lần |
| `Thiên Thương / Thiên Sứ` hội sát tinh | `11.26%` | Cứ ~9 năm gặp 1 lần |
| `toan_thu_q3_sau` (`nam` cảnh báo hung) / (cát) | `39.87%` / `21.08%` | Quét quy tắc cổ theo chi năm |
| `Lưu Niên Hóa Kỵ` / `Hóa Lộc` vào cung trọng yếu | `41.76%` / `41.64%` | Rơi vào Mệnh/Tật/Quan/Tài/Di hoặc Điền/Phúc |
| **Năm có `≥ 1` cảnh báo xấu (`any_warning`)** | **`90.73%`** | Hơn 9/10 năm đời người bị gắn cờ "cần đề phòng" |
| **Năm có `≥ 1` tín hiệu tốt (`any_positive`)** | **`77.14%`** | Gần 8/10 năm có dấu hiệu "thuận lợi/tài lộc" |
| **Năm BÁO ĐỘNG KÉP (cùng tốt lẫn xấu)** | **`71.77%`** | **>7/10 năm đời người cho phép thầy phán "năm nay vừa có cơ hội vừa có hao tổn/lo âu"!** |
| **Thập kỷ Đại Vận có `≥ 1` năm cảnh báo** | **`100.00%`** | Không có thập kỷ nào hoàn toàn "bình yên" |
| *Trung Châu Q2* (`2.000` nhân-năm tuổi `25–34`) | `72.90%` có luật / `3.10%` luật nặng | Phần lớn các năm đều có câu sách khớp |

> **Giải mã cảm giác "xem hạn năm nào cũng thấy đúng":** Với `71.77%` số năm đồng thời bật **cả** cờ tốt lẫn cờ xấu và `100%` lá số có `Tự Hóa`, hầu như bất kỳ sự kiện vui/buồn bình thường nào trong đời người đều khớp được với ít nhất một nhãn sao đã sẵn có trong năm đó — đây là **Hiệu ứng Barnum Thời Gian (*Temporal Barnum Effect*)** sinh ra từ xác suất chồng 3 Thiên Can, không phải bằng chứng dự báo siêu nhiên.

---

### 4. Thí Nghiệm 11 (TN11 / bài kiểm định lịch sử) — Kiểm Định Mù Đôi Thực Nghiệm Ngoài Tập Mẫu

Hàm kiểm định chuẩn dùng lại `run_w2_07_blind_protocol(scores, labels, n_perm=20000)` đã khóa cứng **công thức chấm điểm tiên nghiệm** (*pre-registered*, không chỉnh trọng số sau khi nhìn nhãn) gồm: `cach_cuc_net` (`Cát - Hung`), `brightness_core` (tổng điểm độ sáng Mệnh–Thân–Quan–Tài), và `aux_net` (`Lục Cát + Lộc + Hóa Cát - Lục Sát - Hóa Kỵ` hội Mệnh).

| Tập dữ liệu & Phép kiểm định | Cỡ mẫu | `AUROC` (diện tích ROC; `0.5` = tung đồng xu) | `Brier score` (thấp hơn = tốt hơn; `0.25` = đoán 50/50) | `p-value` gốc (1 phía) | `p_Bonf` (`× 6` giả thuyết) | Phán quyết (`α = 0.01`) |
|---|---:|---:|---:|---:|---:|---|
| *Nội tập tham chiếu* Q4 (`Toàn Thư`, thiên kiến chọn lá) | `113` (`101+/12-`) | `0.6654` | `0.2709` | `0.0406` (`aux_net`: `0.0117`) | *(ngoài 6 phép OOS)* | Thiên kiến nội tập |
| **OOS-1a** `40` lịch sử chuẩn vàng (`Toàn Thư`) | `40` (`20+/20-`) | `0.5975` | `0.2565` | `0.1452` | **`0.8715`** | **BÁC BỎ** |
| **OOS-1b** `40` lịch sử chuẩn vàng (`Trung Châu`) | `40` (`20+/20-`) | `0.6525` | `0.2394` | `0.0557` | **`0.3342`** | **BÁC BỎ** |
| **OOS-1c** `40` lịch sử chuẩn vàng (`Tân Biên`) | `40` (`20+/20-`) | `0.5900` (riêng độ sáng: **`0.4838`**) | `0.2686` | `0.2644` | **`1.0000`** | **BÁC BỎ** |
| **OOS-2** *Trích Thiên Tủy* Tứ Trụ nghiệm duy nhất (`1735–1835`) | `28` (`24+/4-`) | `0.6563` (riêng cách cục: **`0.4844`**) | `0.2705` | `0.1796` | **`1.0000`** | **BÁC BỎ** |
| **OOS-3** Thời gian nội cá nhân (**năm thảm kịch thật vs `10` năm trước**) | `20` người × `11` năm | *(hiệu tb = **`-0.125`**; `1.800` vs `1.925`)* | — | `0.6907` | **`1.0000`** | **BÁC BỎ MẠNH** |
| **OOS-4** `LOOCV Ridge 56` chiều (`14` sao × `4` cung) | `40` (`20+/20-`) | Acc = `0.6750` (null: `0.4894 ± 0.1046`) | — | `0.0519` | **`0.3114`** | **CHƯA ĐẠT (MỞ)** |

### Ghi Chú Thực Chứng Quan Trọng Cho ban biên tập
1. **Không gian thời gian sụp đổ hoàn toàn:** Trong `20` bi kịch lịch sử có năm ghi rõ (xử tử Nhạc Phi `1142`, Văn Thiên Tường `1283`, Vu Khiêm `1457`, Đàm Tự Đồng `1898`, Thu Cẩn `1907`, Cù Thu Bạch `1935`; tự vẫn Sùng Trinh `1644`, Nguyễn Linh Ngọc `1935`; rơi máy bay Từ Chí Ma `1931`, Đới Lạp `1946`, Lâm Bưu `1971`; ám sát Tống Giáo Nhân `1913`, Liêu Trọng Khải `1925`, Trương Tác Lâm `1928`; băng hà trẻ Thuận Trị `1661`, Hàm Phong `1861`, Đồng Trị `1875`, Quang Tự `1908`; sụp đổ Viên Thế Khải `1916`; bắt giam Phổ Nghi `1945`), **điểm hung hạn trung bình đúng năm thảm kịch (`1.800`) còn THẤP hơn trung bình 10 năm yên lành ngay trước đó (`1.925`)**!
2. **Mầm mống tín hiệu duy nhất đáng ghi nhận trung thực (cỡ mẫu còn nhỏ `N=40`):** `Trung Châu` đạt `AUROC = 0.6525` (`p_raw = 0.0557`) và `LOOCV 56 chiều` đạt `67.5%` (`p_raw = 0.0519`). **Cả hai đều CHƯA vượt `α = 0.05` hay `p_Bonf < 0.01`**, nhưng để tuyệt đối không thiên kiến, bộ máy `run_w2_07_blind_protocol` đã sẵn sàng kiểm lại ngay khi có tập dữ liệu mở lớn hơn (`N ≥ 300` nhân vật lịch sử công khai có giờ sinh xác thực hoặc khảo sát mù có đăng ký trước).

*(Ghi chú kỹ thuật minh bạch: ở `OOS-2` do bộ lọc nghiêm ngặt "chỉ giữ Tứ Trụ có đúng 1 nghiệm ngày duy nhất trong `1735–1835` để tránh bẫy trùng chu kỳ 60 năm" nên thu được `28` lá (`24+ / 4-`), mất cân bằng lớp vì sách *Trích Thiên Tủy* vốn thiên về chép mệnh quý hiển; tuy nhiên vẫn được đưa vào báo cáo đầy đủ và giữ nguyên kiểm định hoán vị không thiên vị.)*

---

### 5. Bảng Hiến Pháp Khoa Học Cuối Cùng Cho `YI-Chronos` (`Đợt 1–3`)

| **[1] Đã Chứng Minh Chắc Chắn (`CHẮC — Giữ làm lõi Engine`)** | **[2] Dị Bản Lịch Sử & Độ Nhạy (`CỜ ĐA PHÁI / CẢNH BÁO SAI SỐ`)** | **[3] Mê Lầm / Ngụy Khoa Học / Đã Bác Bỏ (`LOẠI — Gạt bỏ khỏi Yi`)** |
|---|---|---|
| Công thức đóng `Tử Vi(d, c)` (`150/150`) và `Nạp Âm Cục` (`120/120`) | `4` bảng Độ Sáng tách `2` cụm (`Toàn Thư/Trung Châu` vs `Tân Biên/Luận Giải`); `Tân Biên` lệch `Toàn Thư` tới `63.6%` (`14` đảo ngược Sáng↔Hãm) | Khẳng định Tử Vi bám trực tiếp hành tinh thiên văn vật lý (`7/7` hành tinh `R² ≤ 0.00022`, `p_Bonf = 1.00`) |
| Độ phân giải `456.192` khuôn (`18.72861 bits`, `98.66%` hiệu suất Shannon) — gấp `264×` hệ 18 Phi Tinh `1445 CE` | `4/40` ô `Tứ Hóa` bất đồng giữa `22+4` sách (`Mậu/Canh/Tân/Nhâm`) | Huyền thoại *Toàn Thư* 14 chính tinh do Trần Đoàn (Bắc Tống) viết nguyên bản (mốc thật `≥ 1568 CE`, có cả Điêu Thuyền hư cấu) |
| Phân phối `144` khuôn lệch `2.4286×` (`Tý 24.192` vs `Thìn 58.752`), làm méo `21/134` cách cục | Độ mong manh lịch đầu vào: VN/TQ lệch `3.63%`, giờ Mặt Trời `1943–1975` lệch tới `31.53%`, `±1h` phá `97.67%` cách cục & đổi Đại Vận tuổi 35 ở `90%` lá | Coi độ sáng là công thức vật lý (Ngũ hành sinh-khắc, góc chiếu Nhật/Nguyệt, gương Dần-Thân đều `BÁC BỎ`) hoặc coi bộ ba sinh Đằng Sơn là "tinh chỉnh huyền diệu" (`metaphor_not_proof`) |
| `14` chính tinh là `14` hình mẫu ngôn ngữ khác biệt thật (`TF-IDF LOOCV = 81.56%` vs `7.14%`) | `101` dị bản mộc bản *Toàn Thư* có `12` (`11.88%`) lần lật cực `cát ↔ hung`; `19/113` (`16.81%`) lá mẫu Q4 tự lỗi cấu trúc | Tiên tri định mệnh cát-hung / phán tử hạn / đoán năm biến cố (`0/6` phép kiểm định mù đôi bài kiểm định lịch sử vượt `p_Bonf < 0.01`; năm thảm kịch thật `p = 0.6907`) |
| Chu kỳ đóng `Vận Hạn` (`120/60/12/10`) & bất biến `100%` lá có `Tự Hóa`, `71.77%` năm báo động kép | Mầm mống mở `Trung Châu` (`AUROC = 0.6525`, `p_raw = 0.0557`) & `LOOCV` (`67.5%`, `p_raw = 0.0519`) chờ kiểm lại trên mẫu lớn `N ≥ 300` | Quả quyết "năm nay vừa tốt vừa xấu" như bằng chứng siêu nhiên (thực chất là xác suất Barnum thời gian `71.77%`/năm) |

### 5 Khuyến Nghị Kiến Trúc Cụ Thể Cho `YI-Chronos` (Tôn Trọng `A ∩ B = ∅` — Không Tự Sửa Repo Web)
1. **Định vị lại Độ Sáng theo nguồn rõ ràng:** Nếu dùng mặc định `Tân Biên` cho độc giả Việt Nam, bắt buộc gắn nhãn `Cụm Việt Nam Hiện Đại (khớp Luận Giải 99.32%, lệch Toàn Thư Hán 63.6%)` và cho phép bật đối chiếu `Trung Châu` / `Toàn Thư Hán`.
2. **Hiển thị cảnh báo độ nhạy giờ sinh ngay cạnh lá số:** Vì `±1` giờ sinh phá `97.67%` cách cục và làm nhảy cung Đại Vận tuổi 35 ở `90%` lá, cần hiển thị rõ chỉ số **"Độ tin cậy biên giờ sinh"** (giờ Mặt Trời thật + chênh múi giờ lịch sử `1943–1975`).
3. **Bóc tách `Tần suất nền` khỏi lời giải Vận Hạn & Cách Cục:** Mọi cảnh báo `Song Kỵ` (`28.02%`/năm), `Lộc–Kỵ xung` (`40.79%`/năm), `Tự Hóa` (`100%` lá) và `144` khuôn lệch `2.43×` cần ghi kèm **"tỷ lệ dân số gặp"** để khách không bị dọa hoặc nịnh bằng hiện tượng phổ quát.
4. **Dán nhãn niên đại thực chứng trên dữ liệu `Q4` & *Đạo Tạng*:** Ghi rõ *Đạo Tạng* (`1445 CE`) là hệ 18 Phi Tinh sơ khai và *Toàn Thư* Q4 được biên tập cuối Minh (`≥ 1568 CE`) có `19/113` lá lỗi in cùng `21/34` nhân vật sai năm sinh/hư cấu — tránh lấy Q4 làm "cơ sở dữ liệu chứng nghiệm".
5. **Giữ vững triết lý nguyên tắc đọc đồng dạng:** Khai thác thế mạnh thật sự của Tử Vi là **bản đồ ngôn ngữ đồng dạng giàu sắc thái (`81.56%` phân biệt hình mẫu trên khung đại số `18.73-bit`)** để soi chiếu tâm lý và đối thoại, **tuyệt đối cấm** biến thành máy phán định mệnh hay tử hạn — và tái sử dụng trực tiếp hàm `run_w2_07_blind_protocol` khi nào mở nghiên cứu mẫu lớn `N ≥ 300`.

---

### 6. Chuẩn Phân Ranh Khoa Học & Tôn Trọng Cổ Nhân (Chỉ Đạo ban biên tập — `28/12/2026`)

> *"Không nên dùng phán định số phận, mà nên dùng là kinh nghiệm cổ nhân, tất nhiên là có xác suất đúng / gần đúng; nhưng nếu chưa chứng minh được nó sai, thì vẫn cần trích dẫn đầy đủ sách, nhưng một cách tôn trọng tác giả."* — **ban biên tập **

### 6.1. Ranh Giới Lực Thống Kê (`Statistical Power` — khả năng phát hiện hiệu ứng thật khi cỡ mẫu còn nhỏ)
Việc `0/6` phép thử ngoài tập mẫu bài kiểm định lịch sử vượt `p_Bonf < 0.01` trên **`N = 40` (`20+/20-`, `SE₀ = 0.0924`)** **CHỈ** bác bỏ được giả thuyết **tiên tri định mệnh tất định cứng (`AUROC ≥ 0.849` ở `80% power`, `α = 0.01/6`)**. Với `N = 40`:
- Muốn đủ lực `80%` (`α = 0.01/6`) để kiểm định **kinh nghiệm quan sát mang tính xác suất vừa phải**:
 - `AUROC = 0.65` cần **`N ≈ 212`** ca,
 - `AUROC = 0.60` cần **`N ≈ 476`** ca,
 - `AUROC = 0.55` cần **`N ≈ 1.902`** ca.
- Ngay cả ở mức `α = 0.05` (1 phía, chưa hiệu chỉnh đa giả thuyết), `N = 40` cũng chỉ đủ phát hiện **`AUROC ≥ 0.730`**.
- **Nguyên tắc khoa học nghiêm cẩn:** *"Chưa đủ bằng chứng bác bỏ ở ngưỡng chặt trên mẫu nhỏ"* (**not proven true**) **khác hoàn toàn** với *"đã chứng minh cổ nhân sai"* (**disproven**). Đóng góp đáng quý của cổ nhân trong quan sát tính cách, tâm lý và khuynh hướng ứng xử **chưa từng bị chứng minh sai** bởi bài kiểm định lịch sử.

### 6.2. 3 Nguyên Tắc Biên Tập Bắt Buộc Cho Toàn Hệ `Yi`
1. **Không phán định số phận — giữ khung "Kinh nghiệm cổ nhân có xác suất":** Mọi nhận định từ sách cổ đều trình bày như *ghi chép kinh nghiệm quan sát của tiền bối, có xác suất đúng/gần đúng tùy hoàn cảnh và sự lựa chọn của mỗi người*.
2. **Chưa chứng minh sai thì vẫn trích dẫn đầy đủ, tôn trọng tác giả:** Cấm lấy kết quả bài kiểm định lịch sử làm cớ cắt bỏ trích dẫn sách cổ hay dùng giọng điệu miệt thị. Mọi đoạn trích giữ rõ **tên tác giả, tên sách, quyển, số trang** (đính chính lỗi in mộc bản hoặc sai niên đại theo lối chú giải học thuật lịch sự).
3. **Đặt đa phái song song kèm hệ quy chiếu:** Khi các học giả tiền bối ghi nhận khác nhau (như bảng Độ Sáng hoặc Tứ Hóa), bày song song từng góc nhìn và ghi rõ phái/tác giả để người đọc tự chiêm nghiệm.

## Chương 4. Giải phẫu tổ hợp sao trên cung trong luận giải

> **Trả lời trực diện câu hỏi của ban biên tập: *"Các tổ hợp sao trên cung trong luận giải thì sao?"***
> - **Mã nguồn tái lập:** hệ thống đối soát (`SEED = 20261231`, `62.69s`, thành công)
> - **Số liệu gốc:** hệ thống đối soát
> - **Ranh giới dữ liệu:** `A ∩ B = ∅` (`0` sửa repo web `yi`, `0` dữ liệu khách hàng đời tư, `0` khóa bí mật).

---

### 0. Tóm Tắt Điều Hành (`<= 30 giây` cho độc giả Anh Thắng)

**Kết luận sắc gọn:** Ở tầng luận giải từng cung, **tổ hợp sao đi kèm (sao đôi, phụ/sát/hóa, sáng/tối) mới là nơi mang nhiều thông tin nhất (`+0.6972 bits`, còn lớn hơn riêng `Sao chính +0.6559 bits`)** và **có tính cấu trúc thật cao hơn ngẫu nhiên (`p = 0.0005`)** — **NHƯNG** hệ luật sách cổ khi vận hành trên máy đang dính **4 lỗi/giới hạn chí tử**:
1. **`40 / 4.182` luật đang bật là luật CHẾT (`0 / 518.400` lá bao giờ khớp!)** — trong đó phát hiện nóng **`26` lỗi tên sao trong `tan_bien_cung.dữ liệu`** (`tuan_khong`/`triet_khong` thay vì `tuan`/`triet`) và **`14` luật bất khả thi toán học/độ sáng** (như `Phá Quân` hội `Thiên Lương/Thiên Phủ`, `Thiên Phủ Hóa Khoa`, `Hỏa–Linh` đồng cung theo công thức Bắc Phái).
2. **`87.79%` cung trên lá số dính ít nhất `1/6` sát tinh nếu tính cả hội chiếu** (so với `42.24%` nếu chỉ tính đồng cung — loãng gấp `2.078×`), khiến lời sách "hội sát tinh thì xấu" gần như luôn bật.
3. **Mâu thuẫn trực diện ngay trong cùng một cung:** Ghép `3` sách (*Toàn Thư + Trung Châu + Tân Biên*) khiến **`44.38%` cung-lá (`15.976 / 36.000`) tự nói ngược chính mình** (nặng nhất: **`Điền Trạch 71.77%`**, **`Phúc Đức 67.67%`**, **`Nô Bộc 67.33%`**).
4. **Kiểm định mù đôi ngoài tập mẫu bài kiểm định lịch sử (`TN15`):** Đưa toàn bộ tổ hợp sao trên cung chi tiết ra thử mù trên `40` nhân vật lịch sử chuẩn vàng (`sxtwl 40/40`) và `28` *Trích Thiên Tủy* nghiệm duy nhất → **`0/7` phép thử vượt `p_Bonf < 0.01`** (thậm chí *Trung Châu Q1* đạt `AUROC = 0.3538`, **`LOOCV 97 ý đồng dạng` đạt `40.0%`**, dưới cả tung đồng xu `50%`).

---

### 1. Thí Nghiệm 12 (`TN12`) — Tô-Pô Tổ Hợp, Pha Loãng Sát Tinh & Kiểm Toán `UNSAT` (`4.182` Luật)

### 1.1. Tô-Pô Cứng Của `14` Chính Tinh Trên `144` Ô (`12` vị trí Tử Vi × `12` địa chi)
| Đại lượng toán học | Giá trị chính xác | Ý nghĩa thực chiến |
|---|---:|---|
| Tổ hợp sao chính khả dĩ trong 1 cung | **`39` kiểu** (`24` VCD, `72` đơn thủ, `48` đồng cung đôi) | Không có sao nào luôn đơn thủ (`always_solo = 0`) |
| Số cung Vô Chính Diệu (VCD) trên mỗi lá | `0` cung (`2/12`), **`2` cung (`8/12`)**, `4` cung (`2/12`) | 2/3 số lá số có đúng 2 cung VCD |
| Cặp chính tinh đồng cung / $\binom{14}{2} = 91$ | **`24 / 91`** (`26.37%`) | `23` cặp trong `khop_la._CAP_DONG_CUNG` + **`Thái Dương – Thái Âm`** (Sửu/Mùi) |
| Cặp có thể đồng cung hoặc chiếu Tam Phương Tứ Chính | `35 / 91` (`38.46%`) | Chưa tới 4/10 cặp sao có thể nhìn thấy nhau trên lá gốc |
| **Cặp vĩnh viễn KHÔNG BAO GIỜ gặp/chiếu nhau** | **`56 / 91` (`61.54%`)** | Ví dụ: `Cự Môn` với `Tử Vi/Thiên Phủ/Vũ Khúc/Liêm Trinh/Tham Lang/Thất Sát/Phá Quân/Thiên Tướng/Thiên Lương/Thái Âm` |
| `Entropy` (độ bất định) cả bàn cờ khi **chỉ biết sao ở Mệnh** | **`0.87173 bits`** | Gần như khóa cứng cả 11 cung còn lại dù chưa biết địa chi |
| `Entropy` cả bàn cờ khi **biết sao ở Mệnh + địa chi + cờ VCD** | **`0.00000 bits`** | **Xác định duy nhất 100%** toàn bộ 12 cung chính tinh |

### 1.2. Định Lý Pha Loãng Sát Tinh & Bất Biến `Lộc Tồn ↔ Kình–Đà` (`3.600` lá = `43.200` cung-lá)
- **Tỷ lệ cung gặp `≥ 1` trong `6` sát tinh (`Kình, Đà, Hỏa, Linh, Không, Kiếp`):**
 - Chỉ xét **đồng cung**: **`42.24%`** (`0.42243`).
 - Xét cả **hội chiếu 4 cung (Tam Phương Tứ Chính)**: **`87.79%`** (`0.87792`) — loãng gấp **`2.078×`**. Đúng lý do `toan_thu_q3.py` phải chặn chỉ xét `đồng cung`!
- **Bất biến tuyệt đối:** `Lộc Tồn thủ cung ⇒ Kình Dương – Đà La giáp 2 bên` đạt **`100.00%`** (`3.600 / 3.600`).
- **Phát hiện nhỏ về `bo_phu_tinh.py`:** Trong `bo_phu_tinh.luan_bo_phu_tinh`, trường `the="dong_cung"` kèm `du_cap=True` thực chất nghĩa là **"có ít nhất 1 sao đứng trong cung VÀ sao kia nằm ở bất kỳ thế nào trong `{đồng, giáp, xung, hội}`"** (ví dụ `hoa_linh` trả `dong_cung_full = 8.33%` dù theo công thức Bắc Phái trong `an_sao.py`, `Hỏa Tinh` và `Linh Tinh` chạy cùng chiều từ mốc khác nhau nên **không bao giờ thực sự đồng cung: `0 / 720` tổ hợp!**). Ngoài ra, `an_quy` (`Ân Quang – Thiên Quý`) không bao giờ đồng/giáp/xung/hội nhau (`0%` đủ cặp trong Tam Phương, `50%` có liên hệ lẻ).

### 1.3. Kiểm Toán `UNSAT` (`0 / 518.400` Lá) Trên Toàn Bộ `4.182` Luật Đang Bật + `14` Luật `khong_the_co`
- **Cú pháp điều kiện `doc_dieu_kien`:** `0` lỗi parse trên toàn bộ `4.182` luật.
- **Tập `14` luật `khong_the_co` trong `trung_chau_q1.dữ liệu`:** Xác nhận vét cạn **`14 / 14` thật sự có `0` lá khớp**.
- **Tập `4.182` luật đang bật (`7` bảng):** `59` luật `0-hit` ở Chặng 1 (`3.600` lá) → vét cạn Chặng 2 cứu lại `19` luật cực hiếm và **bắt sống `40` luật CHẾT (`0 / 518.400`)**:
 - **`26` luật chết do lỗi tên sao (`engine_alias_mismatch`) trong `tan_bien_cung.dữ liệu`:** `13` luật ghi `sao: "tuan_khong"` và `13` luật ghi `sao: "triet_khong"`, trong khi `La` chỉ nạp `"tuan"` và `"triet"`! (**Sửa tên là sống lại ngay!**)
 - **`14` luật chết do bất khả thi toán học / bảng độ sáng (`astro_unsat`):**
 1. `toan_thu_q2:175`: `Phá Quân` ở Mệnh đòi `hoimot:thien_luong,thien_phu` (không bao giờ chiếu nhau).
 2. `toan_thu_q2:270`: `Hóa Lộc` đi với `Thiên Đồng` và hội `Thái Dương` (bất khả trên bảng `mac_dinh`).
 3. `toan_thu_q3:10081`, `10082`: `Văn Xương/Văn Khúc` tại `Dần/Ngọ/Tuất` (hoặc `Ngọ/Tuất`) gặp `Địa Không/Địa Kiếp` ở Huynh Đệ.
 4. `toan_thu_q3:10102`: `Hỏa Tinh co:linh_tinh` tại Huynh Đệ (`0/518.400` dưới công thức `an_sao.py` Bắc Phái; chỉ xảy ra nếu bật công thức Nam Phái).
 5. `toan_thu_q3:10228`, `10229`: `Thiên Cơ co:thien_luong` tại `Dần` hoặc `Thân` (chỉ đồng cung tại `Thìn/Tuất`).
 6. `toan_thu_q3:10018`, `10453`, `10700`, `10793` (`toi:vu_khuc`), `10921` (`toi:that_sat`), `10341` (`co:thai_am toi:thien_co`): không tồn tại ô `hãm` tương ứng trong bảng độ sáng `Toàn Thư`.
 7. `trung_chau_hoa_dieu:40045`: `Thiên Phủ Hóa Khoa` (không có trong bảng Tứ Hóa mặc định `mac_dinh`).

| Bảng luật | Số luật | `0-hit` Chặng 1 | Tỷ lệ khớp TB / lá | Trung vị | Hiếm `< 1%` |
|---|---:|---:|---:|---:|---:|
| `trung_chau_q1` | `1.172` | `9` | `2.69%` | `1.47%` | `339` |
| `tan_bien_cung` | `767` | **`26`** *(lỗi bí danh!)* | `2.91%` | `1.47%` | `144` |
| `toan_thu_q1` | `289` | `0` | `4.28%` | `3.08%` | `62` |
| `toan_thu_q2` | `464` | `9` | `10.48%` | `1.46%` | `199` |
| `toan_thu_q3` | `1.054` | `11` | `3.01%` | `1.64%` | `160` |
| `trung_chau_hoa_dieu` | `65` | `4` | `3.28%` | `0.83%` | `35` |
| `nguyet_do` | `371` | `0` | `10.29%` | `7.33%` | `34` |

---

### 2. Thí Nghiệm 13 (`TN13`) — Đảo Cực Phi Tuyến, Đồng Thuận Liên Phái & Tự Mâu Thuẫn Nội Cung

### 2.1. Tổ Hợp Sao Không Cộng Tuyến Tính — Mà **Lật Ngược Cực Nghĩa**
So sánh tập ý `dong` (`97` ý chuẩn, `19` cặp đối nghĩa trong `dong_dang.Y`) giữa **luật đơn/gốc** và **luật ghép tổ hợp (`co:, mot:, hoi:, hoa:, toi:...`)**:

| Trường phái | Luật có ý `dong` | Luật ghép tổ hợp | Sinh **ý mới** ngoài sao đơn | **Lật ngược `180°`** sang ý đối lập |
|---|---:|---:|---:|---:|
| *Toàn Thư* (Q1+Q3) | `888` | `587` | **`70.53%`** (`414`) | **`18.91%`** (`111`) |
| *Trung Châu* (Q1) | `872` | `654` | **`81.96%`** (`536`) | **`11.62%`** (`76`) |
| *Tân Biên* | `593` | `216` | **`53.70%`** (`116`) | **`31.02%`** (`67`) |

> Điều này chứng minh bằng số: **mọi mô hình đọc Tử Vi kiểu "cộng điểm từng sao rời"** đều sai ngay từ bản chất văn bản học, vì có từ **`11.6%` đến `31.0%`** tổ hợp ghép **lật ngược hoàn toàn nghĩa gốc** của sao đơn!

### 2.2. Đồng Thuận vs Xung Đột Trực Diện Liên Phái (`3.000` lá = `36.000` cung-lá, `2.000` hoán vị tráo lá)
| Cặp sách so sánh | Cung-lá chung | Đồng thuận `≥ 1` ý | Nền ngẫu nhiên (tráo lá) | Vượt nền (`Lift`) | `p-value` (hoán vị) | **Đụng độ trái nghĩa `(y, y_trai)`** | `Jaccard` TB |
|---|---:|---:|---:|---:|---:|---:|---:|
| *Toàn Thư* ↔ *Trung Châu* | `26.316` | **`77.47%`** | `65.69%` | `+11.79%` | `0.0005` | **`39.16%`** | `0.4028` |
| *Toàn Thư* ↔ *Tân Biên* | `23.303` | **`82.44%`** | `70.87%` | `+11.56%` | `0.0005` | **`40.94%`** | `0.4538` |
| *Trung Châu* ↔ *Tân Biên* | `22.835` | **`72.04%`** | `63.26%` | `+8.78%` | `0.0005` | **`37.13%`** | `0.3372` |

### 2.3. Tỷ Lệ **Tự Mâu Thuẫn Nội Cung** (`Intra-Palace Self-Contradiction`)
Trên cùng 1 cung của cùng 1 lá số, xác suất xuất hiện **đồng thời cả hai vế trái nghĩa `(y, y_trai)`**:
- Riêng **từng sách một mình**: *Toàn Thư* **`22.12%`**, *Trung Châu* **`16.02%`**, *Tân Biên* **`10.90%`**.
- **Khi gộp cả 3 sách trên một màn hình:** **`44.38%` (`15.976 / 36.000` cung-lá)!**
 - Cao nhất: **`Điền Trạch 71.77%`**, **`Phúc Đức 67.67%`**, **`Nô Bộc 67.33%`**, **`Phụ Mẫu 63.47%`**, **`Quan Lộc 55.53%`**, **`Phu Thê 49.10%`**, **`Tử Tức 47.60%`**, **`Huynh Đệ 45.07%`**, `Tài Bạch 29.93%`, `Thiên Di 17.60%`, `Mệnh 17.47%`.

> **Nghịch lý cần thấy rõ:** Lý do người đọc thấy "phần luận giải cung nói rất đầy đủ, sát đời" một phần đến từ việc **`44.38%` cung đang phát cùng lúc cả hai chiều tốt lẫn xấu** (ví dụ: *"vừa có nhà đất vừa nhà cửa hay đổi khó giữ"*, *"vừa sống thảnh thơi vừa hay lo khó yên lòng"*).

---

### 3. Thí Nghiệm 14 (`TN14`) — Ngữ Nghĩa Hợp Thành (`goc_khi.dữ liệu`), Luật Can Năm & Phân Rã `Shannon MI`

- **Kiểm toán `goc_khi.dữ liệu` (`32` sao):** Dẫn xuất được **`465 / 562` (`82.74%`)** ý (`237` sách nói thẳng `sach`, `228` suy từ khí gốc `suy`, trong đó `49` phải dùng tương tác cặp `cap`, `93` phụ thuộc điều kiện `dk`, `15` dựa ngũ hành/Đẩu). Còn **`97 / 562` (`17.26%`)** ý đồng thuận liên phái **chưa dẫn xuất được từ khí đơn** (`35` chưa rõ, `32` ngược với khí gốc, `19` con số đếm, `11` phụ thuộc sao đi kèm).
- **Giải mã luật chỉ định riêng Thiên Can năm sinh (`toan_thu_q2.dữ liệu`):** Trong `128` luật `can:`, **`108 / 128` (`84.38%`)** thực chất được giải thích gọn bằng sự hiện diện của `Lộc Tồn / Kình Dương / Tứ Hóa` theo can năm chiếu về đúng cung (như hàm `vi_nam` đã mã hóa) — chỉ còn `20` luật (`15.62%`) chưa giải thích được.
- **Phân rã `Mutual Information` (lượng thông tin tương hỗ trên `2.929` cặp luật–ý, `H(Ý) = 6.11362 bits`):**
 - Biết **`Cung`**: **`3.51081 bits` (`57.43%`)** — hơn nửa nội dung chỉ do chủ đề cung quyết định.
 - Cộng thêm **`Sao chính`**: **`+0.65593 bits` (`+10.73%`)** → `4.16674 bits`.
 - Cộng thêm **`Điều kiện tổ hợp sao đi kèm / sáng tối / hóa (dk)`**: **`+0.69720 bits` (`+11.40%`)** → **`4.86394 bits` (`79.56%`)**!
 - **Còn dư `1.24968 bits` (`20.44%`)** nằm ở sự bất đồng giữa các sách hoặc tên cặp/chi tiết chưa mã hóa hết trong `ops`.

---

### 4. Thí Nghiệm 15 (TN15 / bài kiểm định lịch sử) — Kiểm Định Mù Đôi Thực Nghiệm Tổ Hợp Sao Trên Cung

Áp cùng giao thức chuẩn **`run_w2_07_blind_protocol`** (`20.000` hoán vị, `Bonferroni × 7`, **0 chỉnh trọng số sau khi nhìn nhãn**) với phân cực tiên nghiệm khóa cứng trên `19` cặp đối nghĩa `dong_dang.Y` + `14 Bộ Phụ Tinh theo Thế`:

| Phép thử / Bộ máy tổ hợp cung | Tập `Q4` nội mẫu (`n=113`) `AUROC` | **`40` lịch sử chuẩn vàng (`20+/20-`) `AUROC`** | `p_raw` (1 phía) | **`p_Bonf` (`× 7`)** | Phán quyết (`α = 0.01`) |
|---|---:|---:|---:|---:|---|
| *Trung Châu Q1* (`1.172` luật) | `0.5850` (`p=0.2216`) | **`0.3538`** *(ngược chiều!)* | `0.9179` | **`1.0000`** | **BÁC BỎ** |
| *Toàn Thư Q1+Q2+Q3* (`1.807` luật) | `0.5367` (`p=0.1258`) | `0.5325` | `0.3523` | **`1.0000`** | **BÁC BỎ** |
| *Tân Biên* (`767` luật) | `0.4340` (`p=0.6814`) | `0.5063` | `0.7120` | **`1.0000`** | **BÁC BỎ** |
| `14 Bộ Phụ Tinh theo Thế` | `0.5083` (`p=0.3277`) | `0.5888` | `0.1275` | **`0.8925`** | **BÁC BỎ** |
| `Đồng thuận 3 phái (≥ 2/3)` | `0.5347` (`p=0.2903`) | `0.5200` | `0.4383` | **`1.0000`** | **BÁC BỎ** |
| *Trích Thiên Tủy* nghiệm duy nhất (`n=28`, `3 phái`) | — | `0.6667` (`Bo14=0.5000`) | `0.1025` | **`0.7175`** | **BÁC BỎ** |
| `LOOCV Ridge 97 ý đồng dạng` (`40` lịch sử) | — | Acc = **`0.4000`** (null: `0.4911 ± 0.1037`) | `0.8363` | **`1.0000`** | **BÁC BỎ** |

> **Kết luận tối hậu về tổ hợp sao trên cung:** Kể cả khi dùng đủ `4.182` luật tổ hợp chi tiết của cả `3` phái lớn + `14 Bộ Phụ Tinh`, khả năng dự đoán kết cục đời thật ngoài tập mẫu vẫn là **`0/7` vượt ngưỡng `p_Bonf < 0.01`** (thậm chí vector `97` ý đồng dạng qua học máy chéo `LOOCV` chỉ đạt `40.0%`, thua tung đồng xu `50%`). **Chú ý hội tụ liên viện:** Song song ngay trong lúc đó, Viện Bát Tự Thực Chứng (`Viện Bát Tự Thực Chứng` Đợt 2, `01a2bd5b`) cũng đo được **`0/6` phép thử bài kiểm định lịch sử vượt `Bonferroni < 0.01` (`tất cả p_Bonf = 1.0`)**, **`68.5%` năm báo động kép** (Tử Vi `71.77%`), và **`100%` thập kỷ cảnh báo** (Tử Vi `100%`)!

---

### 5. 4 Việc Kỹ Thuật Cụ Thể `YI-Chronos` Nên Sửa Ngay Ở Tầng Tổ Hợp Cung

1. **Sửa lỗi `26` luật chết trong hệ thống đối soát:** Đổi mã `"tuan_khong"` → `"tuan"` và `"triet_khong"` → `"triet"` (hoặc map bí danh trong `nguyet_do.La`) để hồi sinh toàn bộ `26` luật Tân Biên đang chết im lặng (`0 / 518.400`).
2. **Gắn cờ minh bạch cho `14` luật `astro_unsat` & `bo_phu_tinh.py`:** Sửa nhãn hiển thị của `bo_phu_tinh.py` để phân biệt *"cả hai sao cùng ô"* với *"1 sao trong cung + sao kia hội chiếu"*, và dán nhãn *"Chỉ áp dụng Nam Phái"* cho `toan_thu_q3:10102` (`Hỏa–Linh đồng cung`) hoặc kiểm tra lại `13` luật `astro_unsat` còn lại.
3. **Bổ sung `('Thái Dương', 'Thái Âm')` vào ghi chú tài liệu `_CAP_DONG_CUNG`:** Để rõ sự khác biệt giữa `24` cặp đồng cung toán học và `23` cặp `khop_la` cố ý giữ.
4. **Dập ảo giác tự mâu thuẫn `44.38%` trên giao diện 12 cung:** Khi 3 sách cùng bật cả hai vế `(y, y_trai)` (như `Điền Trạch 71.77%`), **tuyệt đối không in liền mạch kiểu "đúng cả hai"** — phải gom thành khung **"Điểm phân hóa giữa các trường phái (Sách A nói X / Sách B nói ngược lại Y)"** kèm ghi rõ **`11.6%–31.0%` tổ hợp lật cực** và **không bao giờ dùng để đoán định số phận**.

---

### 6. Minh Oan Văn Bản Học & Chuẩn Tôn Trọng Tác Giả (Chỉ Đạo ban biên tập — `28/12/2026`)

> *"Không nên dùng phán định số phận, mà nên dùng là kinh nghiệm cổ nhân, tất nhiên là có xác suất đúng / gần đúng; nhưng nếu chưa chứng minh được nó sai, thì vẫn cần trích dẫn đầy đủ sách, nhưng một cách tôn trọng tác giả."* — **ban biên tập **

### 6.1. Rất Nhiều Luật "Chết `0/518.400`" Thực Chất Là Do Máy Áp Nhầm Hệ Quy Chiếu Lên Tác Giả
Không được vội gán lỗi cho tiền nhân khi chưa đối chiếu đúng hệ an sao và bảng tra của chính sách đó:
- **`trung_chau_hoa_dieu:40045` (*Thiên Phủ Hóa Khoa*):** Không phải tác giả viết bậy — **Vương Đình Chi** (*Trung Châu*) ghi chép cẩn trọng truyền thống `Nhâm Khoa = Thiên Phủ` vốn có mặt ở **`10/21` sách** trong kho (`TN9`). Chỉ vì máy đang kiểm dưới bảng mặc định (`Nhâm Khoa = Tả Phù`) nên luật này bị ép thành `0/518.400`.
- **`toan_thu_q3:10102` (*Hỏa Tinh đồng cung Linh Tinh*):** Hoàn toàn khả thi trong phái an **Hỏa/Linh thuận–nghịch theo Âm Dương (Nam Phái)**. Nó chỉ bằng `0/720` khi ép chạy dưới công thức chạy cùng chiều Bắc Phái của `an_sao.py`.
- **`26` luật `tuan_khong` / `triet_khong` trong `tan_bien_cung.dữ liệu`:** Là kinh nghiệm của cụ **Vân Đằng Thái Thứ Lang** (*Tân Biên*), bị tắt hoàn toàn chỉ vì lệch tên biến giữa dữ liệu (`tuan_khong`/`triet_khong`) và bộ nạp (`tuan`/`triet` trong `nguyet_do.La`).

### 6.2. Lực Thống Kê (`Statistical Power`) & Kỷ Luật Giữ Trích Dẫn
Với **`N = 40`** (`20+/20-`, `SE₀ = 0.0924`) và `Bonferroni × 7`, `TN15` chỉ đủ lực `80%` để bác bỏ khả năng **tiên tri định mệnh cứng (`AUROC ≥ 0.853`)**. Muốn đủ lực kiểm chứng kinh nghiệm xác suất vừa phải (`AUROC = 0.55–0.65`) cần **`N ≈ 217–1.951`** ca. Do đó:
- **Gỡ bỏ giọng "phán định số phận"**, chuyển sang khung **"Kinh nghiệm quan sát có xác suất của cổ nhân / học giả tiền bối"**.
- **Giữ nguyên trích dẫn đầy đủ và tôn trọng tác giả** (tên tác giả, tên sách, quyển, trang) cho mọi quan sát chưa bị chứng minh sai toán học.
- **Tôn trọng khác biệt trường phái:** Khi hai sách ghi nhận trái chiều (`37.1%–40.9%`), đặt song song rõ ràng kèm đúng bảng độ sáng/Tứ Hóa/phép an của từng tác giả để người đọc tự đối chiếu và suy ngẫm.

## Chương 5. Tam vòng Chiêu Đởm, định giờ sinh, hợp hôn và đối sánh liên viện

> **Nguồn số liệu tái lập 100%:** bộ số liệu thực chứng · Kịch bản: kiem_chung_dot_5.py · Kiểm thử: test_kiem_chung_dot_5.py (`12 passed`, thành công, `9.86s`, `SEED = 20261231`, `MC_PERMS = 20.000`).
> **Nguyên tắc tôn trọng tác giả cổ thư:** Mọi nhận định về *Toàn Thư*, *Trung Châu*, *Cụ Thiên Lương (Nghiệm Lý)*, *Cụ Nguyễn Phát Lộc (Tử Vi Hàm Số 1972)* và *Chiếu Đởm Kinh* đều được trình bày như **kinh nghiệm cổ nhân có xác suất đúng/gần đúng**, tách bạch rõ **bất biến toán học / lỗi chép mã** với **giả thuyết thực nghiệm chưa đủ lực thống kê ở cỡ mẫu nhỏ**.

---

### 1. `TN16` — Đại số Tam Vòng Thiên–Địa–Nhân, `5 Bậc Tuổi`, `Thân Cư` & `119` luật `Tử Vi Hàm Số`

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
3. **Kiểm toán `122` luật hệ thống đối soát (*Cụ Nguyễn Phát Lộc 1972*, gồm `119` luật ban đầu + `3` luật `quan_phu 30120–30122` từ `) & `20 đính chính:**
 - Cú pháp sạch **`0` lỗi phân tích** (`43` sao; `77` câu thường, `44` gắn cờ `benh_nang`, `1` gắn cờ `loi_che`); tỷ lệ khớp trung bình **`39.50%`**.
 - Trên **`720` lá quét trải đều 60 Hoa Giáp × 12 giờ**: **`115 / 122` luật khớp**, còn **`7` luật `0` hit** (ứng viên `UNSAT` — cần soát lại bản gốc/quy ước `hoi:`): `30008`, `30009` (*Vũ Khúc hội Cự Môn*), `30046` (*Thái Âm hội Cự Môn nữ*), `30084` (*Long Trì*), `30089` (*Thai hội Mộc Dục*), `30094` (*Thiên Hỉ*), `30117` (*Thiên Sứ hội Tang Môn & Bạch Hổ*).
 - Tệp sua_cung_ham_so.dữ liệu ghi nhận **`20` đính chính thật** (`7 dong` + `13 y`), chủ yếu do khâu dọn chữ cũ tự nối nhầm tên cung viết tắt (*"Ở DI"* → *"Điền Trạch"* thay vì *"Thiên Di"*).

---

### 2. `TN17` — Cầu nối `Chiếu Đởm Kinh 1445` ↔ `Toàn Thư`, `3` lối `Hỏa–Linh` & `101` dị bản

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
3. **Phân loại định lượng `101` dị bản *Toàn Thư* (di_ban_toan_thu.dữ liệu: `28` Q1 + `73` Q2):**
 - Chính tả / dấu câu / chữ gần hình: **`48`** (`47.5%`, vd. `眼有高低` → `限有高低`).
 - Thêm/bớt điều kiện sao chế hóa: **`17`** (`16.8%`, vd. `流年最忌` → `遇杀无制,乃流年最忌`).
 - Sai Can-Chi / cung vị: **`14`** (`13.9%`, vd. `甲子辰` → `申子辰`, `丙戌人` → `丙戊生人`).
 - Sai/lệch tên sao: **`14`** (`13.9%`, vd. `天府、天梁` → `天府天相`).
 - **Sai Ngũ hành sao: `7`** (`6.9%`, vd. `廉贞水` → `廉贞火`, `贪狼火` → `贪狼木`).
 - Khuyết chữ mộc bản: **`1`** (`1.0%`, `戌□` → `戊己`).

---

### 3. `TN18` — Toán học `Định Giờ Sinh` (`tim_gio.py`) & `10.000` cặp `Hợp Hôn` (`hop_hon.py`)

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
 - **Thành phần chi phối phương sai điểm tổng (`r` Pearson):** `truc_cuong_nhu` chiếm áp đảo **`0.85802`**, `tu_vi 0.33431`, `bat_tu 0.33375`, `con_cai 0.23859`, còn **`ha_lac = 0.0` (điểm hằng số `50`, chưa tác động thật vào công thức điểm)**.
 - **Độ mong manh theo giờ sinh (`1.000` cặp):** lệch `+1` canh giờ ở một người làm **`45.8%`** cặp **nhảy bậc hợp** và **`25.6%`** cặp **lật cờ `ung_nhau`**.

---

### 4. `TN19` — Đối đầu mù Liên Viện (`Tử Vi` vs `Bát Tự` vs `Song Phái 50D`) trên `N = 100`

Sử dụng đúng tập `100` nhân vật lịch sử công cộng của `Viện Bát Tự Thực Chứng` (`50 van_nghe` / `50 quan_chinh_khoa`, `91` có giờ ghi chép, `max_death_year = 2014`, `20.000` hoán vị, `Bonferroni × 6`, **`α_Bonf = 0.001667`**):

| Mã phép thử | Nội dung đo mù | Thống kê chính | `p_raw` | `p_Bonf (×6)` | Kết luận |
|---|---|---:|---:|---:|---|
| `L1` (`Tử Vi`) | Chỉ số cổ điển Văn tinh vs Võ–Quý (`N=100`) | `AUROC = 0.5166` | `0.39153` | `1.0` | **BÁC BỎ** |
| `L2` (`Tử Vi`) | Giờ ghi chép thật vs TB `11` giờ sai (`N=91`) | `Δ = -0.49201` (`39+ / 52-`) | `0.300335` | `1.0` | **BÁC BỎ** |
| `L3` (`Tử Vi`) | Vận hạn *Trung Châu* `peak` vs `adverse` (`N=91`) | `Δ = -0.07692` (`20+ / 23- / 48=`) | `0.515574` | `1.0` | **BÁC BỎ** |
| `L4` (`Tử Vi`) | `119` luật *Tử Vi Hàm Số* `peak` vs `adverse` (`N=91`) | `Δ = +0.23077` (`45+ / 36- / 10=`) | `0.622019` | `1.0` | **BÁC BỎ** |
| `L5` (`Tử Vi`) | `Ridge LOOCV 25D` phân loại lĩnh vực (`N=100`) | `AUROC = 0.412` (`acc=0.43`) | `0.79876` | `1.0` | **BÁC BỎ** |
| `L6` (`Song Phái`) | `Ridge LOOCV 50D` (`TV 25D + BT 25D`, `N=100`) | `AUROC = 0.712` (`acc=0.66`) | `0.00205` | `0.012299` | **BÁC BỎ** |
| *Đối chiếu `Viện Bát Tự Thực Chứng`* | `M1` (đỉnh vs biến cố) / `M6 Ridge 25D` | `Δ = -0.12292` / `AUROC = 0.6212` | `0.1076` / `0.0228` | `0.64587` / `0.136793` | **BÁC BỎ** |

### Bài học phương pháp luận lớn nhất Đợt 5 — Phanh phui "Ảo ảnh `AUROC = 0.712–0.756`"
Ngay khi thấy `L6 (Song Phái 50D)` vọt lên `AUROC = 0.712`, em chạy **phân rã theo từng trụ (`pillar ablation`)** và bắt được **bẫy nhiễu chọn mẫu theo Can năm** trong tập `N = 100`:
- `BT_25D_local` (bản proxy đơn giản): **`0.7556`** → `Song Phái 50D`: **`0.712`** *(bị `Tử Vi 25D = 0.412` làm **giảm** chứ không bổ trợ)*.
- Chỉ **`YEAR_10` (Can–Chi năm sinh)**: **`0.6908`** (`Kim/Thủy` vs `Mộc/Hỏa`: `van_nghe 29 vs 7`, `quan_chinh 19 vs 20`, **`p_Fisher = 0.007521`**).
- Chỉ **`MONTH_10`**: **`0.4588`** · Chỉ **`DAY_10`**: **`0.5060`** · Chỉ `birth_year` tuyến tính: `0.5308`.
- **Kết luận thẳng thắn:** đây là **bằng chứng kinh điển** cho thấy trên cỡ mẫu `N = 100`, chỉ cần một độ lệch ngẫu nhiên của chữ số cuối năm sinh (`mod 10`) cũng tạo ra ảo ảnh `AUROC > 0.70` nếu không chạy phân rã từng trụ!

### Giới hạn lực thống kê theo *(không đánh đồng "chưa đủ lực" với "chứng minh cổ nhân sai")*
Ở ngưỡng `α_Bonf = 0.01/6 = 0.001667` và lực `80%`:
- **`N = 40` (Đợt 3):** chỉ phát hiện được hiệu ứng rất mạnh **`AUROC >= 0.8684`**.
- **`N = 91` / `100` (Đợt 5):** chỉ phát hiện được **`AUROC >= 0.7425` / `0.7313`**.
- Nếu kinh nghiệm cổ nhân mang tín hiệu xác suất thật nhưng vừa phải (`AUROC = 0.65 / 0.60 / 0.55`), cần tối thiểu **`N = 236 / 530 / 2.119`** hồ sơ lịch sử sạch độc lập để kiểm định dứt điểm ở **Đợt 6**.

---

### 5. Bảng Tổng Kết 3 Cột cho độc giả Anh Thắng

| [1] Đã chứng minh chắc chắn (Toán / Mã) | [2] Kinh nghiệm cổ nhân / Giả thuyết mở (Cần Đợt 6 `N >= 530`) | [3] Lỗi chép sách / Bão hòa Barnum / Cảnh báo sản phẩm |
|---|---|---|
| • **Nam `Mộc Dục ∩ Lộc Tồn TPTC = 0/259.200`** (Nữ `8.640/259.200`); tổng **`16` bất biến `0%`** trên lưới Tam Vòng.<br/>• `Thân Cư` đều tuyệt đối `86.400`/cung; `5 Bậc Tuổi` đều `12/12/12/12/12` (`p=1.0`).<br/>• Giải mã `toan_thu_q3:10102`: *Hỏa–Linh đồng cung* = `0` (Trung Châu/Toàn Thư) nhưng = **`120/1.440`** (sách Việt).<br/>• `Chiếu Đởm Kinh` trực giao điểm cát/hung với `Toàn Thư` (`ρ=-0.00036, NMI=0.0067`).<br/>• `tim_gio` tách tốt nội tại (`Oracle 100%`, `Nhiễu 20% = 94.5%`, `0%` tự tin sai). | • `115/122` luật *Tử Vi Hàm Số (1972)* khớp được trên lá thật (`L4 Δ = +0.23077`, còn mở do `MDE = 0.7425` ở `N=91`).<br/>• `101` dị bản *Toàn Thư* (trong đó `17` đổi điều kiện chế hóa, `7` sai Ngũ hành sao, `14` sai Can-Chi).<br/>• Đợt 6 cần mở rộng bộ lịch sử độc lập cân bằng Can năm (`>= 530` người) và **bắt buộc chạy `pillar ablation`**. | • **`hop_hon.py`**: `95.92%` cặp ngẫu nhiên dính cả khen lẫn nhắc (`Dual Barnum`), `ha_lac` hằng số `50` (`r=0.0`), lệch `+1` giờ làm **`45.8%`** cặp nhảy bậc hợp.<br/>• **`ham_so_han.dữ liệu`**: `7/122` luật `0` hit (`30008, 30009, 30046, 30084, 30089, 30094, 30117`) cần rà lại nguyên văn.<br/>• **`TN19` bẫy Can năm**: `BT_25D_local = 0.7556` và `L6 = 0.712` là ảo ảnh chọn mẫu `mod 10` (`p_Fisher = 0.0075`), không phải sức dự báo thật. |

## Chương 6. Lưu niên và vận 12 tháng âm lịch chống hiệu ứng Barnum

- **Kiểm thử:** hệ thống đối soát (`4 passed in 0.14s`).

### 1. Kiểm định chống Barnum (Độ trùng lặp `Jaccard` trên `24` hồ sơ · `276` cặp)

| Năm âm lịch | `n_profiles` | `n_pairs` | `mean_jaccard` *(độ trùng trung bình)* | `min_jaccard` | `max_jaccard` |
|---|---:|---:|---:|---:|---:|
| **Đinh Mùi `2027`** (mùng 1 Tết: `2027-02-06`, `0` tháng nhuận) | `24` | `276` | **`0,0586` (`5,86%`)** | `0,0000` | `0,9024` |
| **Ất Tỵ `2025`** (nhuận tháng `6`, song phương án trước/sau) | `24` | `276` | **`0,0621` (`6,21%`)** | `0,0000` | `0,8571` |

- Trùng lặp trung bình chỉ **`5,86%–6,21%`** (so với bẫy Dual-Barnum `95,92%` ghi nhận ở báo cáo `05`!). Cặp gần trùng hiếm hoi là hệ quả toán học khi hai lá số ngẫu nhiên trùng bất biến `(menh + lunar_m − 1 − hour) mod 12` kèm trùng Cục và vị trí sao chính.

### 2. Xử lý tháng nhuận & đa phái Tứ Hóa

- **Năm không nhuận (`Đinh Mùi 2027`):** `co_thang_nhuan = False`, tháng Giêng đúng `Nhâm Dần` (Ngũ Hổ Độn can Đinh), đủ `12` tháng.
- **Năm có nhuận (`Ất Tỵ 2025`):** `thang_nhuan = 6`, xuất song song hai phương án gắn tháng `6` / tháng `7` theo cổ pháp *Tử Vi Đẩu Số Đằng Sơn* (Tập 1, Chương 2).
- **Chọn phái Tứ Hóa (`tu_hoa_phai`):** Năm `Mậu Thân 2028` tách minh bạch Hóa Khoa mặc định (`Hữu Bật`) và Trung Châu (`Thái Dương`).

### 3. Tỷ lệ nền & Ranh giới nhận thức

- **Tỷ lệ nền toán học:** mỗi cung chức đón Lưu Nguyệt đúng **`1/12 = 8,33%`/tháng**; `4` Tứ Hóa tháng rọi tối đa **`4/12 = 33,33%`** cung.
- **Giọng văn tôn trọng cổ nhân:** trích rõ `4` nguồn (*Toàn Thư*, *Tân Biên*, *Trung Châu*, *Đằng Sơn*); đọc như lịch nhắc chú ý chủ động — không phán định số phận.

## Chương 7. Đối chiếu sáu trường phái Tử Vi và hợp tuổi đầu năm

- **Kiểm thử:** hệ thống đối soát (`2 passed in 0.13s`).

### 1. Ma trận đồng thuận độ sáng thực tế trên 3 bảng sách đã chép

| Cặp sách đối chiếu | Số ô chung | Số ô khớp y hệt | Tỷ lệ khớp |
|---|---:|---:|---:|
| `tan_bien` ↔ `toan_thu_zh` | `161` | **`54`** | **`33,54%`** |
| `tan_bien` ↔ `trung_chau` | `168` | **`61`** | **`36,31%`** |
| `toan_thu_zh` ↔ `trung_chau` | `161` | **`102`** | **`63,35%`** |

*(Ghi chú: ô `('Phá Quân', 'Mùi')` đánh dấu `ghi_hai_lan` trong `ghi_chu_ban_in` của `do_sang_toan_thu_zh.dữ liệu` được loại ra thay vì đoán ngầm, khớp đúng `TT_161` của báo cáo 01.)*

- Đối chiếu đủ **`6` trường phái** (`mac_dinh`, `toan_thu_gian_the`, `toan_thu_ban_dich`, `trung_chau`, `thien_luong`, `dang_son`), chỉ rõ bất đồng Tứ Hóa ở **3 can `Mậu, Canh, Nhâm`**; riêng ẩn dụ trường khí phái *Đằng Sơn* luôn gắn cờ **`metaphor_not_proof`**.

### 2. Tỷ lệ nền thật Hợp Tuổi Đầu Năm (`144` cặp Địa Chi & `3.600` cặp Hoa Giáp)

- **Kiểm giao hoán:** `asymmetry_violations = 0 / 3.600` (`hop_tuoi_dau_nam(a, b) == hop_tuoi_dau_nam(b, a)` khớp từng byte).
- **144 cặp Địa Chi (`12 × 12`):** `trung_tinh 72 (50,00%)` · `tam_hop 24 (16,67%)` · `dong_chi 12 (8,33%)` · `luc_hop 12 (8,33%)` · `luc_xung 12 (8,33%)` · `luc_hai 12 (8,33%)`.
- **3.600 cặp Hoa Giáp (`60 × 60`, `1960–2019`):** `can_bang_trung_tinh 1.950 (54,17%)` · `tuong_tro_cao 1.160 (32,22%)` · `can_giao_tiep_kheo 490 (13,61%)`.

> **Khuyến nghị:** Tuyệt đối không dùng nhãn `Lục Xung` (`8,33%` nền ngẫu nhiên) hay `Lục Hại` (`8,33%`) để kiêng kỵ xông đất hay phán rạn nứt đầu năm.

## Chương 8. Vòng phản hồi ẩn danh và kiểm định thống kê Wilson 95%

- **Kiểm thử:** hệ thống đối soát.

### Nguyên tắc bảo mật & thống kê
1. **Chặn cứng `PII` (`Luật 91/2025/QH15`):** chỉ chấp nhận 3 khóa `(outcome, zi_convention, count)`; phát hiện `user_id`, `person_key`, `note`, `email`, `phone`, `birth_date`, `name`, `ip` lập tức ném `ValueError`.
2. **Tách riêng `dang_theo_doi`:** không trộn các ca chưa ngã ngũ vào mẫu số tỷ lệ đúng.
3. **Khóa mẫu nhỏ (`N_resolved < 30`):** trả `status="chua_du_mau"`, `rate=None`, `low_95=None`, `high_95=None` để không gây ngộ nhận.
4. **`Wilson 95%` & `Wald SPRT` hiệu chỉnh `Bonferroni 6` miền:** `alpha_adj = 0,05 / 6 = 0,008333`, `beta = 0,10`, giả thuyết nền `p0 = 0,50` vs `p1 = 0,65`.

> **Đợt 9 (Campbell 1931):** vẫn khóa cứng tuyệt đối tới `2027-01-01T00:00:00Z` (`check_campbell_1931_gate.py`).
