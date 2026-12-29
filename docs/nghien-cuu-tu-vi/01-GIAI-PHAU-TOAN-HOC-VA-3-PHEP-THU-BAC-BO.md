# Báo Cáo Thực Chứng Đợt 1 — Giải Phẫu Toán Học & 3 Phép Thử Bác Bỏ (`yi-tu-vi`)

> **Ngày đo:** `2026-12-28` · **Nhánh:** `agy/vien-tu-vi-thuc-chung` · **Kịch bản tái lập:** [kiem_chung_dot_1.py](../../scripts/tu_vi_lab/kiem_chung_dot_1.py) · **Số liệu gốc:** [so-lieu-dot-1.json](so-lieu-dot-1.json) · **Kiểm thử:** [test_kiem_chung_dot_1.py](../../tests/tu_vi_lab/test_kiem_chung_dot_1.py) (`13/13` xanh, `EXIT=0`) · **Hạt giống ngẫu nhiên (`seed` — số khởi tạo giúp chạy lại ra y hệt):** `20261228`.

## Tóm tắt điều hành (đọc trong 30 giây)

1. **Cái tính được chắc chắn:** Công thức đóng `Tử Vi(ngày, cục)` khớp `150/150` cặp; `144` khuôn lá số **không hề đều nhau** (chênh lệch tối đa **`2,43×`** từ `2.016` tới `4.896` lá trên `518.400` lá) khiến **`21/134` cách cục bị méo `≥ 20%`** chỉ do phép chia Cục.
2. **Độ sáng 3 sách — tam sao thất bản nặng & chỉ còn 1 quy luật sống sót:** `Toàn Thư Hán` (`161` ô) chỉ khớp **`54/161` (`33,54%`)** với `Tân Biên` (`14` ô đảo hẳn sáng↔tối) nhưng khớp **`102/161` (`63,35%`, `ρ = 0,8454`)** với `Trung Châu` (`3` ô đảo). Sau hiệu chỉnh đa giả thuyết (`Bonferroni` — siết ngưỡng phạt khi thử nhiều giả thuyết cùng lúc), **Ngũ hành sinh-khắc (`H1a`), Trường Sinh (`H1b`), góc chiếu toàn bộ 14 sao (`H2a/H2c`), gương Dần–Thân (`H3a`), gương Tý–Ngọ (`H3b`), và vị trí vòng Tử Vi/Phủ (`H4a/b/c`) đều bị `BÁC BỎ`**. Duy nhất **đối xứng đối cung `+6` trên 12 sao trừ Nhật/Nguyệt (`H3d`)** thắng tuyệt đối trên cả 3 sách (`p_Bonf = 0,00180`; riêng `Tân Biên` đạt `r = 0,7898`, nghi bị biên tập làm phẳng).
3. **Tứ Hóa — `Lộc–Quyền` có trật tự thật, `Hóa Khoa` chưa có gốc:** Bỏ phép gập nửa vòng (`mod 6`) của Đằng Sơn, chuỗi `Lộc–Quyền` vẫn sát nhau trên vòng `12` cung thật (`8/10` cặp, `p = 0,00006` tại Hợi). Bất đồng 5 phái tập trung đúng **`4/40` ô** (`Mậu/Canh/Nhâm Khoa` và `Canh Kỵ`). Mọi giải thích "cân bằng `1/3`" hay "vòng đều" cho `Hóa Khoa` đều bị **`BÁC BỎ`**.

```mermaid
flowchart LR
  A["518.400 lá số hợp lệ"] --> B["TN1: Tử Vi(ngày, cục) lệch 2,43x (χ²=30.136)"]
  A --> C["TN2: 161 ô Độ sáng × 20.000 hoán vị"]
  A --> D["TN3: Đồ thị Tứ Hóa 5 phái × 50.000 hoán vị"]
  B --> E["21/134 cách cục méo ≥20% do phép chia Cục"]
  C --> F["BÁC BỎ H1, H2a/c, H3a/b, H4 · Chỉ sống H3d (đối cung +6)"]
  D --> G["Lộc-Quyền có trật tự · Hóa Khoa cân bằng BÁC BỎ"]
```

---

## Thí nghiệm 1 — Đại số phép an `Tử Vi` & bẫy xác suất trong `518.400` lá số

### 1.1. Công thức đóng & bất biến hai vòng (`CHẮC`)
- Đặt chỉ số địa chi `Tý = 0, Sửu = 1, Dần = 2, ..., Hợi = 11`. Với ngày âm `d ∈ {1..30}` và Cục `c ∈ {2, 3, 4, 5, 6}`:
  $$x = (-d) \bmod c, \qquad q = \left\lceil \frac{d}{c} \right\rceil = \frac{d + x}{c}, \qquad \text{Tử Vi}(d, c) = \bigl(1 + q + (-1)^x \cdot x\bigr) \bmod 12$$
- **Kiểm chứng vét cạn:** Khớp **`150/150` cặp** `(c, d)` với `engine/tu_vi/an_sao.py::tu_vi_position` (`0` sai lệch).
- **Bất biến hai vòng 14 chính tinh (đúng `12/12` thế):**
  - `Thiên Phủ = (4 - Tử Vi) mod 12` (soi gương qua trục Dần–Thân; chỉ trùng cung tại **Dần, Thân**).
  - Tam hợp `{Thiên Phủ, Thiên Tướng}` luôn đối diện tam hợp `{Thất Sát, Phá Quân, Tham Lang}` (`12/12`).
  - Toàn bộ **`6/6` cách cục `khong_the_co`** trong [cach_cuc_toan_thu.json](../../data/tu_vi/cach_cuc_toan_thu.json) đều bằng **`0` tuyệt đối** (ví dụ: *Tài Ấm giáp ấn*, *Hình tù giáp ấn*, *Kim dư phù giá*, *Ấm Ấn củng Thân* vì cung Thân chỉ rơi vào 6 cung Mệnh/Phu/Tài/Di/Quan/Phúc).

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

## Thí nghiệm 2 — Kiểm định `Monte Carlo` (`20.000` phép hoán vị) trên Độ Sáng 3 sách

> Giải thích nhanh: **`Monte Carlo permutation`** (mô phỏng hoán vị ngẫu nhiên) xáo trộn `12` cung **trong từng hàng sao** `20.000` lần (giữ nguyên trung bình sáng riêng của từng sao) để đo xác suất trùng hợp ngẫu nhiên **`p-value`** (xác suất đạt kết quả mạnh ít nhất bằng thực tế nếu chẳng có quy luật gì). Hiệu chỉnh đa giả thuyết **`Bonferroni`** trên `12 × 3 = 36` phép kiểm định: ngưỡng đạt **`α_adj = 0,01 / 36 = 0,000278`**, kèm **`q_BH`** (`Benjamini-Hochberg FDR` — tỉ lệ phát hiện sai kỳ vọng).

### 2.1. Ma trận trùng khớp 3 sách (lộ rõ tam sao thất bản)
Hình `Toàn Thư Hán` (`do_sang_toan_thu_zh.json`) có **`161` ô in rõ** (`7` ô trống/trùng in được ghi chú riêng; đối chiếu nhạy cảm với bản bù lời Q2 đủ `168` ô giữ nguyên kết luận).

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

## Thí nghiệm 3 — Cấu trúc đồ thị đại số `Tứ Hóa` & Kiểm toán phái `Đằng Sơn`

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
- **Thứ tự vòng đều theo can (cả 5 phái):** tối đa `5/10` can thẳng hàng, **`p = 0,6547 .. 0,7396`** → **`BÁC BỎ`**.
- **Khoảng cách `Khoa` tới `Lộc / Quyền / Kỵ` cùng can:** `p = 0,5833 / 0,7227 / 0,3840` → **`BÁC BỎ`**.
- **Phân biệt theo cực tính Âm/Dương của can:** `Fisher exact p = 1,0000` → **`BÁC BỎ`**.
- **Loại trừ 4 sao chữ xấu (`Liêm, Tham, Cự, Phá`):** `1/495` (`p = 0,00202`), **NHƯNG cảnh báo `post-hoc`** (nhìn bảng xong mới gom 4 chữ xấu; có tới `C(12,4) = 495` cách chọn 4 sao bất kỳ!). Chưa giải được ánh xạ `can → sao`.

### 3.4. Kiểm toán `dang_son_verify.py` & gắn cờ `metaphor_not_proof`
- **Phát hiện bẫy xác suất cơ bản ở "tam hợp tương sinh":** Ba hành ngẫu nhiên chọn từ 5 hành có **`5/10 = 50%`** xác suất xếp thành chuỗi tương sinh (`2` bộ độc lập cùng đạt là **`25%`**; thực tế trên `364` bộ 3 sao của 14 chính tinh có `94/364 = 25,82%`). Do đó hai bộ *Tử–Vũ–Liêm* và *Sát–Phá–Tham* tương sinh **không phải bằng chứng thiết kế hiếm**.
- Các cụm **"hai sóng hấp dẫn"**, **"bẻ cong không-thời-gian"**, **"sửa chữa di truyền"**, **"lượng tử / vòng xoáy thiên hà ≈ Dịch"** tiếp tục bị khóa nhãn **`metaphor_not_proof`** (ẩn dụ mượn uy tín khoa học, không có phương trình hay đo đạc).

---

## Bảng Phân Loại 3 Cột cho CEO Anh Thắng

| [1] ĐÃ CHỨNG MINH CHẮC CHẮN (`CHẮC`) | [2] GIẢ THUYẾT MỞ (cần phép thử Đợt 2) | [3] MÊ LẦM / NGỤY KHOA HỌC / LỖI CHÉP SÁCH (`LOẠI`) |
|---|---|---|
| Công thức đóng `Tử Vi(d, c)` khớp `150/150`; hai vòng 14 sao, `144` khuôn, `{Phủ, Tướng}` đối tam hợp `{Sát, Phá, Tham}` (`12/12`). | **`W2-01` Thiên văn JPL (`de440s.bsp`):** Tác động thực của chuyển giờ `UTC+7/1943–1975 → True Solar Time` (giờ Mặt Trời thật) và độ không tương quan với Bắc Đẩu. | Mọi ẩn dụ vật lý/sinh học giả (`metaphor_not_proof`): *sóng hấp dẫn, bẻ cong không-thời-gian, lượng tử, sửa gen* trong phái Đằng Sơn. |
| `6/6` cách cục `khong_the_co` trong Toàn Thư Q1 bằng `0` tuyệt đối trên `518.400` lá số. | **`W2-02` Giả thuyết biên tập `Tân Biên`:** Độ đối xứng đối cung `84,72%` (`H3d: r = 0,79`) có phải do làm đẹp thế kỷ 20? | Giả thuyết "cân bằng `Kỵ/(L+Q+K) ≈ 1/3`" của Hứa Hưng Trí / Đằng Sơn để giải thích `Hóa Khoa` (`p = 0,22–0,56`). |
| Độ lệch `Tử Vi`: **`χ² = 30.136,32`**, `max/min = 2,43×` (`2.016`–`4.896` lá/khuôn); **`21/134` cách cục méo `≥ 20%`** do phép chia Cục. | **`W2-03` Dị bản khắc bản `Toàn Thư`:** Kiểm đếm đảo cực cát↔hung trong `28` dị bản Q1 + `73` dị bản Q2 ([di_ban_toan_thu.json](../../data/tu_vi/di_ban_toan_thu.json)). | Giả thuyết mọi bảng độ sáng suy ra sạch từ Ngũ hành (`H1a`), Trường Sinh (`H1b`), gương Dần–Thân/Tý–Ngọ (`H3a/b`), hay vòng sao (`H4a/b/c`). |
| Tam sao thất bản 3 bảng độ sáng: `TT↔TB` khớp `54/161` (`33,54%`, `14` đảo cực), `TT↔TC` khớp `102/161` (`63,35%`, `3` đảo cực), `3` sách chỉ khớp `41/161` (`25,47%`). | **`W2-04` Phú & lá mẫu `Q4`:** Kiểm `786` dòng [q4_phu_thi_corpus.json](../../data/tu_vi/q4_phu_thi_corpus.json) & lá mẫu cổ (ví dụ Hỏa/Linh theo chi năm). | Lập luận "2 tam hợp *Tử–Vũ–Liêm* & *Sát–Phá–Tham* tương sinh là chứng cứ thiết kế tinh vi" (ngẫu nhiên đã là `50%` mỗi bộ / `25%` cả hai!). |
| `H3d` (đối cung `+6`, 12 sao trừ Nhật/Nguyệt) đạt Bonferroni cả 3 sách (`p_Bonf = 0,00180`); `Lộc–Quyền` bền vững cả khi bỏ gập `mod 6` (`mod 12 max: p = 0,00018`). | **`W2-05` Hiệu ứng Barnum trong `72.364` `atomic_questions`** (mở `wiki.sqlite3?mode=ro`) & **`W2-06` Lịch thật `1900–2100` (tháng thiếu/nhuận)**. | Coi 1 bảng độ sáng duy nhất (nhất là `Tân Biên` khi chưa ghi chú bất đồng) hay 1 bảng Tứ Hóa `Mậu/Canh/Nhâm` là "bản gốc chân truyền duy nhất". |
| Tứ Hóa 5 phái bất đồng đúng `4/40` ô; `toan_thu_gian_the` và `thien_luong` đặt `Canh Kỵ = Thái Âm` làm phá vỡ phân hoạch vòng Tử Vi. | **`W2-07` Kiểm mù `pre-registered`** (đăng ký trước giả thuyết) trên dữ kiện đời thật ẩn danh — cấm dùng dữ liệu khách riêng. | Dùng diễn giải `post-hoc` (`1/495` cho 4 chữ xấu của `Hóa Khoa`) như bằng chứng nhân quả khi chưa khóa trước giả thuyết. |

---

## Bản đồ 7 giả thuyết thực chứng Đợt 2 (kèm điều kiện bác bỏ `H0`)

Dữ liệu sẵn có đã kiểm kê ở chế độ chỉ-đọc (`?mode=ro`): `wiki.sqlite3` (`16` works, `7.198` passages, `72.364` atomic_questions, `2.611` sao_noi_dung, `535` case_studies, `702` tu_hoa_nguon, `55` van_han_nguon); `di_ban_toan_thu.json` (`28` Q1 + `73` Q2); `q4_phu_thi_corpus.json` (`786` dòng); `data/ephemeris/` (`de421.bsp`, `de440s.bsp`).

| Mã | Giả thuyết `H` | Dữ liệu | Điều kiện bác bỏ `H0` trước khi đo |
|---|---|---|---|
| `W2-01` | Chuyển `UTC+7/1943–1975` → giờ Mặt Trời thật đổi cung Mệnh đáng kể; góc hành tinh/Bắc Đẩu không khớp `tu_vi(d, c)`. | `de440s.bsp` + lưới 1940–2000 | Đổi giờ/cung `< 5%` hoặc tương quan vị trí thiên văn `p ≥ 0,01` ⇒ bác bỏ liên hệ vật lý trực tiếp. |
| `W2-02` | `Tân Biên` có tỉ lệ đối xứng đối cung `+6` cao bất thường do biên tập làm phẳng so với `TT` & `TC`. | 3 JSON độ sáng | `Fisher exact` / hoán vị so sánh 3 sách cho `p ≥ 0,01` ⇒ chưa đủ bằng chứng biên tập. |
| `W2-03` | Dị bản `Toàn Thư` chứa tỉ lệ đảo cực cát↔hung đủ lớn để làm lệch thống kê lời luận. | `di_ban_toan_thu.json` (`101` mục) | Tỉ lệ đảo cực tính `≤ 5%` ⇒ tác động nhỏ. |
| `W2-04` | Lá mẫu cổ `Q4` khớp công thức Hỏa/Linh của `TT Q2` (theo chi năm) hơn phái VN hiện hành. | `q4_phu_thi_corpus.json` + `wiki.sqlite3?mode=ro` | Không khác biệt ý nghĩa (`p ≥ 0,01`) ⇒ Q4 thiếu chuẩn hóa. |
| `W2-05` | `72.364` `atomic_questions` bị trùng lặp kiểu Barnum giữa 14 chính tinh. | `wiki.sqlite3?mode=ro` | TF-IDF/cosine hoán vị `≥ 10.000` lần cho các sao tách biệt rõ (`p < 0,01`, chênh `≥ 20%`). |
| `W2-06` | Tháng thiếu (`29` ngày) & tháng nhuận chu kỳ `Metonic` `19` năm làm lệch thêm `144` khuôn so với lưới đều `518.400`. | Lịch 1900–2100 (`73.414` ngày) | Độ lệch `χ²` tối đa `< 2%` ⇒ lưới `518.400` đủ đại diện. |
| `W2-07` | Kiểm mù `double-blind` (đăng ký trước) trên biến khách quan đời thật ẩn danh (chưa có dữ liệu sạch). | Chưa mở | Độ chính xác `≤` cơ hội ngẫu nhiên (`p ≥ 0,01` sau `Bonferroni`) ⇒ bác bỏ tiên tri thực nghiệm. |

---

## Lệnh tái lập (đã chạy `EXIT=0`)

```bash
# chạy từ thư mục gốc kho yi-chronos
PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_1.py
PYTHONPATH=. .venv/bin/python3 -m pytest tests/tu_vi_lab/test_kiem_chung_dot_1.py -v
```
- Thời gian chạy toàn bộ Đợt 1: **`32,35` giây** (`TN1: 6,25s`, `TN2` 20.000 hoán vị, `TN3` 50.000 + 20.000 hoán vị).
- `pytest`: **`13/13 passed in 0,76s`** (`EXIT=0`).
