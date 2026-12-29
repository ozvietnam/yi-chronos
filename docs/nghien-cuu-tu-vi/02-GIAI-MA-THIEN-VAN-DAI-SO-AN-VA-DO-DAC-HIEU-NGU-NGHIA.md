# Báo Cáo Thực Chứng Đợt 2 — Giải Mã Thiên Văn JPL, Đại Số Ẩn (`SVD`) & Độ Đặc Hiệu Ngữ Nghĩa (`yi-tu-vi`)

> **Ngày đo:** `2026-12-28` · **Nhánh:** `agy/vien-tu-vi-thuc-chung` · **Kịch bản tái lập:** [kiem_chung_dot_2.py](../../scripts/tu_vi_lab/kiem_chung_dot_2.py) (`24,78s`, `EXIT=0`, `seed = 20261229`) · **Số liệu gốc:** [so-lieu-dot-2.json](so-lieu-dot-2.json) · **Kiểm thử:** `test_kiem_chung_dot_1.py` + `test_kiem_chung_dot_2.py` (**`26/26 passed` trong `0,52s`**, `EXIT=0`).
>
> **Nối tiếp:** [01-GIAI-PHAU-TOAN-HOC-VA-3-PHEP-THU-BAC-BO.md](01-GIAI-PHAU-TOAN-HOC-VA-3-PHEP-THU-BAC-BO.md).

## Tóm tắt điều hành (đọc trong 30 giây)

Trả lời trực diện câu hỏi của anh Thắng (*"chắc chắn ẩn sâu trong Tử Vi là toán học đo được — tại sao lại có cảm giác chính xác rất cao?"*):

1. **Có toán học cấu trúc thật rất đẹp:**
   - **Nạp Âm Cục** rút gọn về 1 công thức mô-đun đóng (`0/120` lỗi, xóa bỏ bảng tra 30 ô). Năm tầng sao tách biệt tới **`456.192 / 518.400` khe sinh** (`18,7286 / 18,9837 bit`, hiệu suất **`98,66%`**).
   - **Độ sáng 12 sao (trừ Nhật/Nguyệt)** ẩn một **không gian con `SVD` hạng 2** (phân rã giá trị kỳ dị — kỹ thuật tìm trục ẩn chung mạnh nhất của ma trận) xuyên cả 3 sách: riêng trục `v1` trùng nhau **`|cos| = 0,9082–0,9708`**, tách cực rõ **`Tứ Mộ` (Thìn, Tuất, Sửu, Mùi) DƯƠNG** đối lập **`Tỵ, Hợi, Mão, Dậu` ÂM**.
   - **14 chính tinh có hồ sơ tâm lý tách bạch rõ rệt** (`TF-IDF LOOCV = 81,56%` so với ngẫu nhiên `7,14%`, `p = 0,0001`), truyền thừa xuyên 3 sách (`p_trace ≤ 0,0019`).
2. **Nhưng không phải lực hành tinh hay phép tiên tri miễn nhiễm với nhiễu:**
   - Sau `10.000` phép hoán vị khối tháng âm trên lịch thiên văn **`NASA JPL de440s.bsp`** (`55.152` ngày `1900–2050`), **cả `7/7` thiên thể đều bị `BÁC BỎ`** (`R² ≤ 0,00022`, `p_Bonf = 1,00`). Duy nhất góc pha Trăng–Trời (`R² = 0,0796`) có tín hiệu — chỉ là tiếng vọng cơ học của việc đếm ngày âm `d`.
   - **Cảm giác "nghe rất đúng"** đến từ cơ chế kép: **`48,70%` lá số** (gần nửa dân số; `54,63%` nếu tính cả cách bị phá) ôm **cùng lúc cả cách `cát` lẫn `hung/hai mặt`**. Khi **lệch chỉ `1` giờ sinh**, `94,12%` lá đổi sạch chính tinh Mệnh và độ trùng cách cục sụp còn **`2,33%`** — nhưng lá *sai* vẫn kích hoạt **`2,962` cách trọn** nghe rất hợp lý!
   - **3 cú sốc đầu vào nghiêm trọng trong thực tế VN:** (i) Người sinh **TP.HCM `1943–1975`** lệch giờ pháp định / Mặt Trời thật **`31,53%`** (Đà Nẵng `29,65%`), (ii) **Lịch VN `UTC+7` vs Trung Quốc `sxtwl UTC+8`** lệch **`3,632%` ngày** (nhảy khuôn `3,049%`, lệch Tết **`8` năm**), (iii) **`101` dị bản Toàn Thư** có tới **`12` (`11,88%`) đảo cực cát↔hung** và **`47` (`46,53%`) nhầm sao/can/chi/hành**; riêng `Hỏa/Linh` lệch **`83,33%–91,67%`** giữa các phái!

```mermaid
flowchart LR
  A["518.400 khe sinh & 55.152 ngày JPL"] --> B["TN4: Nạp Âm đóng + 98,66% Entropy"]
  A --> C["TN5: 7/7 hành tinh BÁC BỎ · 31,53% lệch giờ HCM"]
  A --> D["TN6: SVD trục v1 trùng |cos|=0,91-0,97 · TB fisher p=0,0012"]
  A --> E["TN7: LOOCV 81,56% · Sai 1 giờ Jaccard=0,0233"]
  B --> F["Toán học hệ ký hiệu CÓ THẬT"]
  D --> F
  C --> G["Cảm giác đúng cao: phủ cát+hung & sụp đổ im lặng"]
  E --> G
```

---

## Thí nghiệm 4 — Đại số đóng Nạp Âm & Lý thuyết Thông tin `Shannon` 5 tầng (`CHẮC`)

### 4.1. Công thức đóng Nạp Âm Ngũ Hành Cục (xóa bảng tra `30` ô)
Với chỉ số Can năm `ys ∈ {0..9}` và chi cung Mệnh `b ∈ {0..11}`:
$$y = ys \bmod 5, \quad \text{pal\_can} = (2y + 2 + (b - 2) \bmod 12) \bmod 10, \quad k = \left(\lfloor \text{pal\_can}/2 \rfloor + (\lfloor b/2 \rfloor \bmod 3)\right) \bmod 5$$
Ánh xạ `Cục = (4, 2, 6, 5, 3)[k]` (Kim `4`, Thủy `2`, Hỏa `6`, Thổ `5`, Mộc `3`) khớp **`120/120` cặp** với `engine/tu_vi/an_sao.py::cuc_so` (`0` sai lệch).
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

## Thí nghiệm 5 — Thiên văn `NASA JPL de440s.bsp` & 3 cú sốc lịch pháp (`W2-01` + `W2-06`)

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
2. **Lưới lịch sử thật `1900–2050` vs lưới đều `518.400` (`W2-06`):** `Ngày 30` âm chỉ xuất hiện **`991` lần** so với `ngày 29` (`1.867` lần, tỉ lệ **`0,5308`**). Trong **`56` tháng nhuận**, định luật `Kepler` (Trái Đất đi nhanh hơn ở cận điểm mùa đông) ép phân bố tháng nhuận về `[0, 7, 6, 9, 12, 9, 6, 4, 1, 1, 1, 0]` — **tháng Giêng và tháng Chạp đều `0` lần nhuận**. Tuy vậy, khoảng cách tổng biến thiên **`TVD(144 khuôn) = 0,00991`** (mức lệch tổng thể nhỏ ~`1%`, nhưng khuôn lệch mạnh nhất lệch tương đối **`8,127%`**).
3. **Giờ đồng hồ giấy khai sinh vs Giờ Mặt Trời thật (`Equation of Time` — phương trình thời gian `±16` phút + kinh độ + đổi giờ `1943–1975`):** Lấy mẫu `96` mốc/ngày (`15` phút/mốc, đã kiểm parity khớp tuyệt đối `200/200` mẫu với `core.true_solar_time.gio_mat_troi`; lưu ý trong `1947–1954` hàm giữ `tru=0` khi chưa hỏi vùng Pháp/kháng chiến):

| Thành phố | `1943–1975` lệch TB (phút) | `1943–1975` **đổi giờ/ngày** | `1976–2025` lệch TB (phút) | `1976–2025` **đổi giờ/ngày** |
|---|---:|---:|---:|---:|
| **TP. Hồ Chí Minh** (`106,70°E`, Nam) | `35,31` | **`31,53%`** *(đổi ngày âm `2,63%`)* | `8,85` | `5,10%` |
| **Đà Nẵng** (`108,22°E`, Nam) | `33,71` | **`29,65%`** *(đổi ngày âm `2,47%`)* | `13,09` | `6,13%` |
| **Điện Biên** (`103,02°E`, Bắc) | `15,77` | `16,76%` | `10,21` | **`12,19%`** |
| **Hà Nội** (`105,85°E`, Bắc) | `12,50` | `11,03%` | `7,52` | `6,58%` |

---

## Thí nghiệm 6 — Không gian con `SVD` hạng 2 của Độ Sáng (`W2-02`) & Kiểm tra cuối `Tứ Hóa`

### 6.1. Phát hiện trục ẩn chung `v1` bất biến xuyên cả `3` sách (`12` sao trừ Nhật/Nguyệt)
*(**`SVD`** — phân rã giá trị kỳ dị giúp lộ ra trục dao động chung ẩn dưới bảng `12 × 12` sao-cung; `20.000` phép hoán vị trong từng hàng sao.)*

| Sách | `s1` (% phương sai) | `p(s1)` | `s1 + s2` (%) | `p(s1+s2)` | `s1 + s2 + s3` (%) |
|---|---:|---:|---:|---:|---:|
| **`TT_161`** *(Toàn Thư Hán)* | **`44,71%`** *(null `28,59%`)* | `0,00015` | **`66,29%`** *(null `49,69%`)* | `0,00010` | `78,75%` |
| **`TB_168`** *(Tân Biên)* | **`40,42%`** *(null `27,31%`)* | `0,00055` | **`65,80%`** *(null `47,84%`)* | `0,00005` | `78,60%` |
| **`TC_168`** *(Trung Châu)* | **`44,50%`** *(null `26,67%`)* | `0,00005` | **`61,42%`** *(null `46,88%`)* | `0,00015` | `76,25%` |

- *(Kiểm nhạy `TT_168`: `s1 = 45,23%`, `s1+s2 = 66,92%`, `|cos(v1 vs TT_161)| = 0,9942`.)*
- **Độ trùng trục ẩn giữa 3 sách (`|cos(v1_A, v1_B)|` / trung bình cos không gian con hạng 2):**
  - `TT_161 ↔ TC_168`: **`|cos v1| = 0,9708`** · hạng 2 = **`0,8711`** (`[0,9913, 0,7508]`)
  - `TB_168 ↔ TC_168`: **`|cos v1| = 0,9302`** · hạng 2 = `0,7516`
  - `TT_161 ↔ TB_168`: **`|cos v1| = 0,9082`** · hạng 2 = `0,7541`
- **Tọa độ trục `v1` (`TT_161`):** **`Tứ Mộ` toàn DƯƠNG** (`Thìn +0,2843`, `Tuất +0,3267`, `Sửu +0,2550`, `Mùi +0,2689`) cùng `Ngọ +0,2630`, `Tý +0,1412`; **`Tỵ -0,4431`, `Hợi -0,5190`, `Mão -0,2126`, `Thân -0,2148`, `Dậu -0,1691` toàn ÂM** (`Dần ≈ 0`). Đây là **bằng chứng đại số mạnh nhất** cho thấy 3 bảng cổ dùng chung **một quy ước "đất tĩnh/Tứ Mộ vs đất động/Tứ Sinh-Bại"** ẩn dưới lớp chữ Hán bị chép lệch!

### 6.2. `LOOCV` vs `LOPO-CV` vuông góc & Kiểm định `Fisher` biên tập `Tân Biên` (`W2-02`)
*(**`LOOCV`** — giữ lại 1 ô để dự đoán từ các ô còn lại; **`LOPO-CV ±3`** — đoán chỉ từ 2 cung vuông góc `b±3`, cắt đứt hoàn toàn rò rỉ từ đối cung `+6`.)*

| Phép kiểm (`Bonferroni 15`) | `TT_161` (`r`, `p_Bonf`) | `TB_168` (`r`, `p_Bonf`) | `TC_168` (`r`, `p_Bonf`) | Phán quyết |
|---|---|---|---|---|
| `doi_cung_mod6` | `+0,6904`, `0,00075` | **`+0,7886`, `0,00075`** | `+0,6256`, `0,00075` | **`ĐẠT_TÍN_HIỆU`** |
| `sinh_vuong_mo_mod3` *(còn dính đối cung)* | `+0,5244`, `0,00075` | `+0,4640`, `0,00075` | `+0,3985`, `0,00075` | `ĐẠT` *(nhưng ăn ké `+6`!)* |
| **`LOPO_ortho_plus_minus_3`** *(cắt `+6`)* | `+0,2944`, `0,38323` | `+0,1368`, `1,00000` | `+0,1339`, `0,52722` | **`BÁC BỎ`** |
| `tam_hop_mod4` | `+0,0252`, `1,00000` | `-0,0106`, `1,00000` | `-0,1482`, `1,00000` | **`BÁC BỎ`** |
| `am_duong_mod2` | `+0,2644`, `0,56547` | `+0,2677`, `0,03300` | `+0,0629`, `0,56772` | **`BÁC BỎ`** |

- **`Fisher exact` (`W2-02`):** `TB_168` có **`61/72` (`84,72%`)** cặp đối cung khớp tuyệt đối (**`6/12` sao** đối xứng `6/6`) cao vượt trội so với `TC_168` (`44/72 = 61,11%`, `1/12` sao; **`p_greater = 0,00122`, `p_two = 0,00244`**) và nhỉnh hơn `TT_161` (`46/66 = 69,70%`, `1/12` sao; `p_greater = 0,02791`).

### 6.3. Hai phép thử đại số cuối cùng cho `Tứ Hóa` (`20.000` hoán vị, cả 5 phái)
- **Ngũ hành `Can năm × Sao Hóa` (`Thập Thần Thiên Can`):** **0/20** cặp `(phái, hóa)` đạt kể cả `p < 0,05` (`mac_dinh`: `p_chi2 = 0,0663..1,0000`, `p_directed = 0,0785..0,8084`) → **`BÁC BỎ`**.
- **Bước nhảy `mod 11` trên chuỗi `LOC_QUYEN_WALK` (`Khoa` & `Kỵ`):** Toàn bộ 5 phái cho `p = 0,35463..0,83361` → **`BÁC BỎ`**.

---

## Thí nghiệm 7 — Dị bản `Toàn Thư`, Độ lệch đa phái, Ngữ nghĩa `TF-IDF` & Cơ chế "nghe rất đúng"

### 7.1. Giải phẫu `101` dị bản `Toàn Thư` (`W2-03`) & lệch công thức đa phái (`W2-04`)
- **`101` dị bản chữ Hán** ([di_ban_toan_thu.json](../../data/tu_vi/di_ban_toan_thu.json)):
  - **`12` (`11,88%`) đảo cực cát↔hung** *(ví dụ: `诸吉合照` vs `诸凶合照`, `福非轻` vs `祸非轻`, `作祸无深` vs `作祸忧深`, `无祸危` vs `有祸危`)* — vượt xa ngưỡng cảnh báo `5%`!
  - **`47` (`46,53%`) nhầm tên sao / thiên can / địa chi / ngũ hành** *(ví dụ: `廉贞水` vs `廉贞火`, `贪狼火` vs `贪狼木`, `武曲之全` vs `武曲之金`, `甲子辰` vs `申子辰`, `化气为阴` vs `化气为荫`)*!
  - **`42` (`41,58%`) khác biệt cú pháp / từ vựng**.
- **Phú cổ `Q4` (`786` dòng) & độ lệch trên `518.400` lá giữa các phái:** Riêng cặp **`Hỏa Tinh / Linh Tinh`** đổi vị trí trên **`91,67%`** lá (`Toàn Thư` cố định giờ Tý vs `engine`), **`83,33%`** lá (`Tân Biên` vs `engine`), **`25,00%`** lá (`Đằng Sơn` vs `engine`); **`Thiên Khôi / Thiên Việt`** đổi vị trí trên **`10,00%`** lá (`Toàn Thư` vs `Tân Biên`, năm Canh).

### 7.2. Độ đặc hiệu ngữ nghĩa `TF-IDF` — Không phải toàn lời `Barnum`! (`W2-05`)
*(**`TF-IDF`** — trọng số từ ngữ đặc trưng; **`cosine`** — độ giống nhau góc giữa 2 văn bản.)*
- Trên **`640` đoạn `sao_noi_dung`** (chỉ-đọc `wiki.sqlite3?mode=ro`, từ điển `1.115` từ):
  - `cosine` nội cùng sao = **`0,1007`** vs liên sao khác nhau = **`0,0463`** (chênh `+0,0544`, null `0,000016`, **`p = 0,0001`**).
  - Độ chính xác **`LOOCV` đoán đúng 1 trong 14 chính tinh: `81,56%`** (gấp **`11,4×`** mức đoán mò `7,14%`!).
- **Đồng dạng ngữ nghĩa xuyên 3 sách độc lập (`10.000` hoán vị):**
  - `Toàn Thư ↔ Trung Châu`: `top-1 = 4/14` (`28,6%`), `top-3 = 8/14` (`57,1%`), **`p_trace = 0,0001`**.
  - `Toàn Thư ↔ Tân Biên`: `top-1 = 3/14` (`21,4%`), `top-3 = 7/14` (`50,0%`), **`p_trace = 0,0006`**.
  - `Trung Châu ↔ Tân Biên`: `top-1 = 1/14` (`7,1%`), `top-3 = 6/14` (`42,9%`), **`p_trace = 0,0019`**.

### 7.3. Vì sao lá số sai vẫn "nghe rất đúng"? (Phủ mâu thuẫn & Sụp đổ `Jaccard`)
- **Phủ đồng thời `Cát` & `Hung/Trung` trên toàn bộ `518.400` lá:**
  - Chỉ tính cách **trọn**: `81,62%` có `≥ 1` cách `cát`, `60,57%` có `≥ 1` cách `hung/hai mặt`, **`48,70%`** có **CẢ HAI cùng lúc**.
  - Tính cả cách **`bi_pha`**: `85,56%` `cát`, `64,47%` `hung/hai mặt`, **`54,63%`** có **CẢ HAI cùng lúc**.
- **Độ phân biệt (`Jaccard distance`, `20.000` cặp ngẫu nhiên):** `0,9391` trên vector `372 bit` và `0,9686` trên tập cách cục (tạo cảm giác "mỗi lá số rất riêng biệt").
- **Phép thử sụp đổ đầu vào (`4.000` lá mẫu phân tầng):**

| Nhiễu đầu vào | Đổi chính tinh cung Mệnh | Độ trùng cách cục (`Jaccard`) | Số cách trọn còn lại trên **lá SAI** |
|---|---:|---:|---:|
| **Lệch `1` giờ sinh (`+1 chi`)** | **`94,12%`** | **`0,0233` (`2,33%`)** | **`2,962` cách** |
| **Lệch `1` ngày âm** *(VN vs TQ)* | **`88,17%`** | **`0,3040` (`30,40%`)** | **`2,943` cách** |

> **Chìa khóa hiểu trọn câu hỏi của anh Thắng:** Lá số Tử Vi có khả năng tạo ra bộ khung mô tả **rất sắc nét, rất phân biệt (`LOOCV 81,56%`, `Jaccard 0,94–0,97`)**, nên người đọc dễ tin rằng "phải có toán học chính xác đứng sau". Thực tế, **toán học đứng sau là đại số tổ hợp/hệ ký hiệu rất chặt (`98,66%` entropy, `SVD` `|cos|=0,91–0,97`)** — *nhưng* nó **không gắn với lực hành tinh (`7/7 BÁC BỎ`)**, bị nhiễu bởi `31,53%` lệch giờ `1943–1975`, `3,63%` lệch lịch VN/TQ, `83%–92%` lệch Hỏa/Linh và `11,88%` dị bản đảo cực. Nếu không có **kiểm mù `pre-registered` (`W2-07`)** ngoài đời thật, ngay cả một lá số **sai hoàn toàn giờ sinh (`Jaccard = 2,33%`)** vẫn in ra gần `3` cách cục mạch lạc y như thật!

---

## Bảng Tổng Hợp Sự Thật 3 Cột (Hợp nhất Đợt 1 + Đợt 2 cho CEO Anh Thắng)

| [1] TOÁN HỌC & VĂN BẢN ĐÃ CHỨNG MINH (`CHẮC`) | [2] GIẢ THUYẾT MỞ (cần dữ liệu đời thật) | [3] MÊ LẦM / NGỤY KHOA HỌC / LỖI (`LOẠI`) |
|---|---|---|
| Công thức đóng `Tử Vi(d, c)` (`150/150`) & Nạp Âm Cục (`120/120`, `Dần=Tuất`, `Mão=Hợi`); `144` khuôn lệch `2,43×` (`21/134` cách méo `≥ 20%`). | **`W2-07` Kiểm mù `double-blind` (`pre-registered`):** Chưa có tập dữ kiện đời thật ẩn danh khách quan để đo độ đúng dự báo ngoài đời (đây là chốt chặn cuối cùng không thể thay bằng toán nội tại). | **`7/7` thiên thể `NASA JPL`** (`Sun..Saturn`) có liên hệ với vị trí `Tử Vi(d, c)` (`R² ≤ 0,00022`, `p_Bonf = 1,00`). |
| Độ phân giải `5` tầng đạt **`456.192 / 518.400`** (`98,66%` entropy); cung Mệnh khóa cứng `72,7%–80,9%` bit của 11 cung còn lại. | Gốc lịch sử của **ánh xạ `can → sao` trong `Hóa Khoa`** và lý do 3 sách độ sáng cùng chia trục `SVD v1` (`Tứ Mộ` dương vs `Tỵ/Hợi/Mão/Dậu` âm). | Ẩn dụ vật lý giả (`metaphor_not_proof`) của Đằng Sơn (*sóng hấp dẫn, bẻ cong không-thời-gian, lượng tử, sửa gen*) & "cân bằng `1/3` Hóa Khoa". |
| **Không gian con `SVD` hạng 2** xuyên cả 3 sách (`61,4%–66,3%` phương sai, **`|cos v1| = 0,908–0,971`**) + `Tân Biên` đối xứng hóa vượt `Trung Châu` (`Fisher p = 0,00122`). | Giải mã **`H2b` (Nhật/Nguyệt ngày–đêm `r = 0,50–0,69`)** trên bản cổ Đạo Tạng chưa bị chỉnh sửa. | Thuyết Ngũ hành sinh-khắc, Trường Sinh, Thập Thần Can×Sao (`p = 0,07–1,00`), bước nhảy `mod 11` (`p = 0,35–0,83`), và `LOPO ±3` vuông góc (`p_Bonf ≥ 0,38`). |
| Chuỗi `Lộc–Quyền` sát cung ở `mod 12` thật (`p = 0,00018`); **14 chính tinh tách bạch ngữ nghĩa (`LOOCV 81,56%`, `p = 0,0001`)**. | Đối chiếu từng lá mẫu cụ thể trong ảnh gốc `Toàn Thư Q4` (`Hỏa/Linh` theo chi năm vs giờ sinh). | "2 tam hợp tương sinh là thiết kế hiếm" (`50%`/bộ ngẫu nhiên); tin lá số đơn lẻ khi chưa xử lý lệch giờ `1943–1975` (`31,53%`), lịch VN/TQ (`3,63%`) & dị bản đảo cực (`11,88%`). |
| `48,70%` lá ôm cả `cát` & `hung/hai mặt` (`54,63%` gồm `bi_pha`); sai `+1 giờ` làm `Jaccard` cách cục sụp còn **`2,33%`** nhưng vẫn sinh **`2,96` cách trọn**. | Quy trình chuẩn hóa đa phái khi hiển thị (`kept_all` + cảnh báo biên giờ `±15` phút + chọn lịch VN/TQ). | Coi 1 bảng độ sáng duy nhất hay 1 bảng `Hỏa/Linh`, `Tứ Hóa` là "chân truyền tuyệt đối không có lỗi chép". |

---

## Lệnh tái lập (đã chạy `EXIT=0`)

```bash
# chạy từ thư mục gốc kho yi-chronos
PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_2.py
PYTHONPATH=. .venv/bin/python3 -m pytest tests/tu_vi_lab/test_kiem_chung_dot_1.py tests/tu_vi_lab/test_kiem_chung_dot_2.py -v
```
- `kiem_chung_dot_2.py`: **`24,78` giây**, **`EXIT=0`**.
- `pytest`: **`26/26 passed in 0,52s`**, **`EXIT=0`**.
