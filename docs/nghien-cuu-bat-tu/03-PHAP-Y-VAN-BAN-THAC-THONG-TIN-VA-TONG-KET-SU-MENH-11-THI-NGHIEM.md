# Báo cáo Đợt 3 & Tổng kết Sứ mệnh 11 Thí nghiệm — Viện Bát Tự Thực Chứng (`yi-bat-tu`)

> **Kính gửi:** Anh Thắng (CEO OZ Việt Nam)  
> **Người báo cáo:** Tư lệnh Độc lập `🔥 Viện Bát Tự Thực Chứng` (`yi-bat-tu`, nhánh `agy/vien-bat-tu-thuc-chung`)  
> **Ngày hoàn tất:** `2026-12-28` · **Nguồn số liệu:** [so-lieu-dot-3.json](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/docs/nghien-cuu-bat-tu/so-lieu-dot-3.json) (cùng [so-lieu-dot-1.json](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/docs/nghien-cuu-bat-tu/so-lieu-dot-1.json) và [so-lieu-dot-2.json](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/docs/nghien-cuu-bat-tu/so-lieu-dot-2.json))  
> **Kỷ luật tái lập:** hạt giống (`seed`) = `20261230` · hoán vị `Monte Carlo` (giả lập xáo trộn ngẫu nhiên) = `20.000` lần · mức ý nghĩa toàn cục `Bonferroni` (hiệu chỉnh chống đoán mò khi thử nhiều giả thuyết cùng lúc) `α_global = 0,01` · lịch thiên văn `JPL DE440s (1900–2049)` + `sxtwl (1560–2050)` · thời gian chạy Đợt 3: **`20,49` giây** (`EXIT=0`).

---

## Tóm tắt Điều hành (`≤ 30 giây`)

- **Không gian & cấu trúc toán học thật:** Bát Tự chứa đúng `518.400` bộ 8 chữ (`18,9837` bit lý thuyết; `18,6912` bit thực tế trên `657.444` canh giờ `1900–2049`). **Nạp Âm 60 Hoa Giáp** khớp 100% (`60/60`, `0` lỗi) một công thức modulo đóng và **song ánh 1-1** với `Ngũ Hành Cục` của Tử Vi. `Thai Nguyên` và `Cung Mệnh` có đúng **`0,0` bit** thông tin mới (thuần hàm xác định từ 4 trụ).
- **Nén thông tin & ảo giác cá nhân hóa:** Đi từ 4 trụ gốc (`18,6912` bit) xuống `Dụng thần` 5 hành (`2,3169` bit) làm **bốc hơi `87,604%` thông tin** (so mẫu `20.000` lá: `83,762%`). Trên cầu nối **Bát Tự Hà Lạc** (`1.500` lá), **`93,067%`** có ít nhất 1 trong 3 nhãn khen (`Hóa Công` / `Thiên Nguyên Khí` / `Địa Nguyên Khí`). Bộ ghép đôi `compatibility.py` (`10.000` cặp) chấm **`55,93%`** là `"rất thuận"` / `"thuận"` so với chỉ **`7,44%`** `"thử thách"`, và lệch giờ nam `+2` tiếng làm lật nhãn **`17,7%`** cặp đôi.
- **Kẻ sống sót duy nhất của Đợt 2 đã bị giải phẫu:** `Nguyệt lệnh × Xung` từng sống sót ở nhóm đơn chi (`6/33 = 18,18%` tốt so với `128/250 = 51,2%`, `Fisher p = 0,000331`). Khi soi sang nhóm đa chi (`n = 70`), tỷ lệ đảo chiều hẳn sang **`12/15 = 80,0%`** tốt so với `40/55 = 72,73%` (`p = 0,743811`); khi gộp cả `353` dòng còn `18/48 = 37,5%` vs `168/305 = 55,08%` (`p = 0,029052`), trong khi tỷ lệ tốt tổng thể giữa đơn chi và đa chi chênh tới **`47,35%` vs `74,286%`** (`Fisher p = 0,000052`). Đây là **tạo tác phân đoạn câu chuyện** (tác giả kể từng vận khi gặp biến cố, gộp nhiều vận khi đời yên ổn), **không phải** quy luật nhân quả.
- **Phán quyết kiểm mù đôi `100` danh nhân lịch sử (`TN11`, `50` văn nghệ / `50` quân chính-khoa học, mất `≤ 2014`):** **`0/6` phép thử vượt `Bonferroni` (`α = 0,001667`)** — toàn bộ **`BÁC BỎ`**. Kể cả `M3` (`Nguyệt lệnh × Xung` ngoài đời thật: `Δ_ĐạiVận = +0,005`, `Δ_LưuNiên = 0,0`, `p_Bonf_6 = 1,0`) và mô hình máy học **`M6` `Ridge Hat Matrix LOOCV` 25 chiều** (`AUROC = 0,6212`, `p_raw = 0,022799`, `p_Bonf_6 = 0,136793`).
- **Kết luận toàn sứ mệnh `TN1–TN11`:** Bát Tự là **một cấu trúc lịch pháp – khí hậu – văn học triết lý cổ đáng tôn trọng** (`0` bằng chứng dự báo tương lai hay phân biệt năng khiếu trên `100` cuộc đời thật đã khép lại).

---

## Phần 1 · `TN8` — Pháp y Văn bản & Bán kính Ảnh hưởng 6 Dị biệt Trường phái

### 1.1 `TN8a` — Công thức đóng Nạp Âm `60/60`, song ánh Cục Tử Vi & `0` bit của trụ phụ
- **Công thức vòng đóng:** đặt `NAP_AM_RING = ('kim', 'thủy', 'hỏa', 'thổ', 'mộc')`, với chỉ số thiên can `c` (`0..9`) và địa chi `z` (`0..11`) thỏa `(c - z) % 2 == 0`:  
  `hành_nạp_âm = NAP_AM_RING[((c // 2) + ((z // 2) % 3)) % 5]`
- Kiểm định cả **`60/60` cặp Hoa Giáp**: **`0` lỗi** so với `lay_cung.nap_am`, **`0` lỗi** so với `compatibility.NAP_AM_MAP`, mỗi hành chiếm đúng **`12` cặp**.
- **Song ánh 1-1 (`bijection` — ánh xạ hai chiều không trùng)** với `Ngũ Hành Cục` trong Tử Vi: `kim → 4 (Kim tứ cục)`, `thủy → 2 (Thủy nhị cục)`, `hỏa → 6 (Hỏa lục cục)`, `thổ → 5 (Thổ ngũ cục)`, `mộc → 3 (Mộc tam cục)`.
- **Entropy có điều kiện (`conditional entropy` — lượng thông tin mới còn lại khi đã biết 4 trụ gốc):** trên `10.000` lá thật (`9.937` bộ 4 trụ duy nhất), `Thai Nguyên` có `0` khóa mơ hồ (**`0,0` bit mới**) và `Cung Mệnh` có `0` khóa mơ hồ (**`0,0` bit mới**). Hai trụ này chỉ là cách viết lại toán học của chính 4 trụ sinh.
- **Tỷ lệ nền (`Base Rate` — xác suất tự nhiên gặp không cần xét tài giỏi) của 4 câu `lay_cung` trên `10.000` lá:**

| Câu điều kiện trong `lay_cung` | Đếm (`n = 10.000`) | Đo thật (`%`) | Khoảng tin cậy `95%` | Ghi trong mã (`%`) | Lệch (`pp`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `tn_sinh_menh` | `2.125` | **`21,25%`** | `20,459–22,063` | `21,8%` | `-0,55` |
| `tn_khac_menh` | `2.011` | **`20,11%`** | `19,336–20,907` | `19,3%` | `+0,81` |
| `tn_quy_nhan` | `2.982` | **`29,82%`** | `28,931–30,724` | `29,8%` | `+0,02` |
| `cm_xung` | `2.896` | **`28,96%`** | `28,079–29,857` | `31,3%` | `-2,34` |

### 1.2 `TN8b` — Thống kê lỗi in sách gốc & kiểm chéo 4 sách phục dựng
- **Tổng số lỗi/mâu thuẫn nội tại đã được mã hóa kiểm chứng trong hệ `engine/bat_tu/`:** **`40` mục lỗi in / sách lệch** (`do_vuong.CHO_SACH_LECH = 9`, `cach_cuc.CHO_SACH_LECH = 10`, `cach_cuc.CHO_SACH_LECH_DAC_BIET = 7`, `dung_than.CHO_SACH_LECH = 5`, `than_sat.in_sai = 9`), cộng thêm **`9` sao đã gỡ bỏ** (`SAO_DA_GO`: Hồng Loan, Thiên Hỷ, Văn Khúc, Lưu Hà, Tang Môn, Điếu Khách, Bạch Hổ, Phục Ngâm, Phản Ngâm) ⇒ tổng **`49` điểm xử lý văn bản**.
- **Quét chỉ-đọc 4 sách phục dựng** (sau khi tách riêng dãy Đại vận tiến/lùi `±1`, dòng `> 4` cặp Can-Chi và câu liệt kê quy tắc để chỉ giữ **lá Tứ Trụ thật** vi phạm `60 Hoa Giáp`, `Ngũ Hổ Độn` hoặc `Ngũ Thử Độn`):

| Sách phục dựng (`data/restored_books/`) | Lá hợp lệ xuôi / ngược | Lá duy nhất | Bỏ qua ĐV/`>4` cặp | Bỏ qua luật / lặp | Dòng lỗi OCR thô | **Dòng lá sai lịch thật** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `du-doan-tu-tru-thieu-vy-hoa` | `70 / 2` | `67` | `45` | `0 / 1` | `117` | **`11`** |
| `du-bao-theo-tu-binh` | `8 / 0` | `8` | `42` | `6 / 0` | `63` | **`0`** |
| `tu-xem-van-menh-theo-tu-tru` | `0 / 0` | `0` | `10` | `1 / 0` | `5` | **`0`** |
| `trich-thien-tuy-binh-chu-nham-thiet-tieu` | `344 / 1` | `339` | `470` | `2 / 8` | `63` | **`8`** |

  - Mẫu lỗi thật tiêu biểu ở Thiệu Vĩ Hoa: `L7330` (`Bính Dần | Tân Hợi | Giáp Thân | Kỷ Tỵ`, sai `Ngũ Hổ Độn`), `L11569` (sai cả `Ngũ Hổ` lẫn `Ngũ Thử`), `L15821/15958/15970/16422/17154` (chứa cặp không thuộc `60 Hoa Giáp`).  
  - Mẫu lỗi thật tiêu biểu ở *Trích Thiên Tủy*: `L2448`, `L3781` (`#207`), `L3786` (`#208`) sai `60 Hoa Giáp`; `L5013` (`#287`), `L5734` (`#346`) sai `Ngũ Hổ Độn`; `L6251` (`#390`), `L7073`, `L7088` sai `Ngũ Thử Độn`.
- **Ma trận trùng lặp (đo bằng chỉ số `Jaccard` — giao chia hợp):**
  - `TTT_json_219` vs `SVH_engine_61`: giao **`0` lá** (`Jaccard = 0,0`) — hai kho lá hoàn toàn độc lập.
  - `TTT_json_219` vs `trich-thien-tuy-binh-chu-nham-thiet-tieu` (`339` lá trích được): giao **`143` lá** (`Jaccard = 0,34458`, độ chứa `containment_min = 0,65297`).
  - Cụm **5-gram chữ Việt** (chuỗi 5 từ liên tiếp đo mức chép văn): *Thiệu Vĩ Hoa* giao với *Tự xem vận mệnh theo Tứ trụ* đạt `6.267` cụm (`containment_min = 0,07932`), với *Dự báo theo Tử Bình* đạt `4.977` cụm (`containment_min = 0,04207`); trong khi *Trích Thiên Tủy* hầu như tách biệt hoàn toàn với cả 3 sách hiện đại (`containment_min` chỉ `0,00257–0,00668`).

### 1.3 `TN8c` — Bán kính ảnh hưởng khi lật 6 công tắc dị biệt (`di_biet_sach.py`, `10.000` lá thật: `5.000` nam / `5.000` nữ)

| Điểm bất đồng kinh điển (sách chuẩn vs sách khác) | Phạm vi ảnh hưởng | Mức đảo kết quả đo được |
| --- | ---: | --- |
| 1. **Trường Sinh can âm** (đi nghịch vs đi thuận như can dương) | `4.960` lá âm (`49,6%` tổng lá) | **`100,0%`** đổi nhãn cả 4 trụ; **`92,278%`** đổi điểm; **`38,286%`** lá âm (**`18,99%`** mọi lá) **đảo dấu hẳn `+ ↔ -`** |
| 2. **Thiên Ất can Canh** (`Dần/Ngọ` vs `Sửu/Mùi`) | `1.919` lá có Canh (`19,19%`) | **`57,895%`** lá Canh (**`11,11%`** mọi lá) đảo có/không; **`80,146%`** đổi tập trụ trúng |
| 3. **Bỏ Hình & Hại** (theo *Trích Thiên Tủy*) | Toàn bộ `10.000` lá | **`72,87%`** lá mất ít nhất 1 cặp (`Hình 55,5%`, `Hại 39,98%`) |
| 4. **Sao Cha** (`Thiên Tài` vs `Ấn`) | Toàn bộ `10.000` lá | **`29,42%`** đảo có/không trong lá; **`54,85%`** đảo lộ can |
| 5. **Sao Con lá nam** (`Quan Sát` vs `Thực Thương`) | `5.000` lá nam | **`8,96%`** đảo có/không; **`59,64%`** đảo lộ can |
| 6. **Sao Chồng lá nữ** (`Quan Sát` vs `Dụng thần`) | `5.000` lá nữ | **`63,7%`** **trật hẳn ngũ hành sao chồng**; `5,76%` đảo có/không |

> **Ý nghĩa cho CEO:** Chỉ cần đổi bản dịch hoặc sách tham khảo, từ **`1/5` đến gần `3/4`** lá số bị lật kết luận cơ bản — chưa kể bất đồng nội tại giữa `Phù ức` và `Điều hầu` (`73,55%` không đồng thuận ở Đợt 1).

---

## Phần 2 · `TN9` — Thác Thông tin `Shannon`, `TF-IDF`, Cầu nối `Hà Lạc` & Kiểm toán Ghép đôi

### 2.1 `TN9a` — Thác `Shannon entropy` (`L0 → L4`, đo lượng thông tin theo đơn vị `bit`)
- Trên toàn bộ `657.444` canh giờ (`1900–2049`):
  - Trần lý thuyết đều trên `518.400` bộ: **`18,9837` bit**.
  - **`L0` (4 trụ gốc đầy đủ):** `450.835` trạng thái quan sát, **`18,6912` bit**.
  - **`L1` (`120` cặp Can ngày × Chi tháng):** `120` trạng thái, **`6,9065` bit** (rớt `11,7847` bit ngay tầng đầu).
- Trên mẫu `20.000` lá thật:
  - `L0_sample` (`19.806` duy nhất) = **`14,2683` bit** → `L3` (`5×2×10×5×5` cốt lõi, `498` trạng thái) = **`7,7878` bit** → `L2` (`DM×Tháng×Cách cục`, `222` trạng thái) = **`7,4677` bit** → `L1_sample` (`120`) = **`6,902` bit** → **`L4` (`5` hành Dụng thần)** = **`2,3169` bit**.
  - **Tổng thông tin mất từ `L0_full → L4`: `87,604%`** (so trong mẫu `20.000`: **`83,762%`**).
  - **`NMI` (thông tin tương hỗ chuẩn hóa, `0` = độc lập, `1` = trùng khít):** `NMI(L1, L2) = 0,9606` (Cách cục hầu như chỉ lặp lại Can ngày × Tháng!), `NMI(L2, L4) = 0,0755`, `NMI(L3, L4) = 0,4586`.
- **Chữ ký nhị phân trên `3.000` lá thật (`1.500` nam / `1.500` nữ):** `39 Thần sát` tạo **`2.981/3.000`** chữ ký khác nhau (`11,5376` bit), `Sổ Đời Sống` (11 mục) tạo **`2.999/3.000`** chữ ký (`11,5501` bit, trung bình **`28,649`** câu/lá) — giải thích vì sao người đọc thấy *"lá số nào cũng riêng biệt cho mình"* dù thực chất chỉ là tổ hợp `Barnum` dày đặc.
- **Cầu nối `Bát Tự Hà Lạc` (`1.500` lá thật):**
  - Chỉ còn **`328` cặp quẻ Tiên–Hậu** (`8,0081` bit) và **`328` cặp Tiên–Nguyên Đường** (`8,0081` bit).
  - Tỷ lệ nền thực tế: `Hóa Công` **`64,6%`** (mã ghi `63%`), `Thiên Nguyên Khí` **`60,867%`** (mã `59%`), `Địa Nguyên Khí` **`62,333%`** (mã `63%`), `Phú Quý song toàn` (cả TNK & ĐNK) **`40,133%`** (mã `40%`), **ít nhất `1` trong `3` nhãn khen: `93,067%`**, không có gì chỉ **`6,933%`** (mã `8%`).
  - **Đối chiếu 3 danh sĩ đã mất (`data/seeds/danh_si_ha_lac.json`):** khớp **`3/3`** (`tan_da`: `Mông / Khiêm / Phục`; `nguyen_hien_le`: `Quán / Thái / Bác`; `to_hoai`: `Đại Quá / Tiểu Súc / Kiền`).

### 2.2 `TN9b` — Phân loại văn bản `TF-IDF LOOCV Nearest-Centroid` trên `249` câu `Sổ Đời Sống`
*(Kiểm chứng `LOOCV` — bỏ từng câu ra để đoán lại bằng trọng tâm từ vựng `TF-IDF`; kiểm tra xem lời sách khác biệt bằng nội dung chủ đề hay chỉ lặp từ khóa cố định)*

| Bài toán (`249` câu, `10.000` hoán vị) | Nền đa số | `LOOCV` độ đúng | `Macro-F1` | TB ngẫu nhiên | `p-value` |
| --- | ---: | ---: | ---: | ---: | ---: |
| 11 mục (`muc`) — nguyên văn (`622` từ) | `18,072%` | **`72,691%`** | `0,71527` | `11,061%` | `0,0001` |
| 11 mục (`muc`) — che từ khóa miền (`588` từ) | `18,072%` | **`59,036%`** | `0,52347` | `11,025%` | `0,0001` |
| 3 sắc thái (`khen/dan/ta`) — nguyên văn (`622` từ) | `40,161%` | **`70,683%`** | `0,69422` | `33,803%` | `0,0001` |
| 3 sắc thái (`khen/dan/ta`) — che từ khóa (`597` từ) | `40,161%` | **`65,462%`** | `0,64355` | `33,741%` | `0,0001` |

### 2.3 `TN9c` — Kiểm toán mô-đun ghép đôi `compatibility.py` (`10.000` cặp nam–nữ ngẫu nhiên, `1943–2025`)
- **Phân phối điểm:** trung bình **`+1,9385`**, độ lệch chuẩn `2,4512`, `min = -6`, `median = 2,0`, `max = 11` (sai số phân rã tuyến tính tối đa = **`0,0`**).
- **Lệch ngọt (`Positivity Bias`):** `"rất thuận"` **`26,0%`** + `"thuận"` **`29,93%`** = **`55,93%`** cặp ngẫu nhiên được khen thuận, `"trung bình"` **`36,63%`**, và chỉ **`7,44%`** rơi vào `"thử thách"`.
- **Phân rã phương sai chính xác (`exact_cov_share_pct`, tổng = `100%`):** `Cung Phối` (**`35,384%`**) · `Nạp Âm` (**`30,297%`**) · `Day Master` (**`19,884%`**) · `Spouse Check` (`7,977%`) · `Ngũ Hành Dynamics` (`6,457%`).
- **Độ nhạy sai số giờ sinh:**
  - Lệch nam **`+2` tiếng** (`1.000` cặp): lật nhãn **`17,7%`**, chênh trung bình `|Δđiểm| = 0,534`, tương quan `r = 0,8983`.
  - Lệch múi giờ lịch sử **TP.HCM `1943–1975`** (`500` cặp, `486` cặp có ít nhất 1 bên nằm trong giai đoạn hiệu lực UTC+8): lật nhãn **`7,6%`**, `|Δđiểm| = 0,212`.

---

## Phần 3 · `TN10` — Phân rã Tạo tác Phân đoạn & 3 Quy tắc Phụ *Trích Thiên Tủy* (`Bonferroni M = 5`, `α = 0,002`)

| Mã kiểm định | Nội dung & Cỡ mẫu | Con số chính | `p_raw` | `p_Bonf_5` | Phán quyết |
| --- | --- | --- | ---: | ---: | --- |
| **`P1`** | Tạo tác phân đoạn `Nguyệt lệnh × Xung` (đơn chi `n=283` vs đa chi `n=70`) | Đơn chi: `6/33` (**`18,18%`**) vs `128/250` (`51,2%`, `Δ=-33,018 pp`); Đa chi: `12/15` (**`80,0%`**) vs `40/55` (`72,73%`, `Δ=+7,273 pp`); Tương tác `Δ = -40,29 pp` | `0,015599` | `0,077996` | **`BÁC BỎ`** |
| **`P2`** | Kho sách độc lập ngoài TTT (*Thiệu Vĩ Hoa* + *Dự báo theo Tử Bình*) | `n = 9` ca có đủ ĐV + kết quả rõ (`0` ca Xung, `3/9` không Xung, `CI 95% = 12,06–64,58%`) | `1,0` | `1,0` | **`KHÔNG ĐỦ LỰC`** |
| **`H5`** | Cái đầu / Tiết cuốc (`199` dòng đủ 1 trụ vận; gộp `269`) | `199` dòng: `27/70` (`38,57%`) vs `70/129` (`54,26%`), `OR_MH = 0,5194` (`269` dòng: `48/99` vs `101/170`, `p = 0,099145`) | `0,039148` | `0,19574` | **`BÁC BỎ`** |
| **`H6`** | Chữ bị chặn (`chu_bi_chan`, `199` dòng) | Tốt bị chặn: `38/88` (`43,18%`) vs Xấu bị chặn: `8/32` (**`25,0%`**, *ngược kỳ vọng!*) | `0,092945` | `0,464727` | **`BÁC BỎ`** |
| **`H7`** | Sức Dụng thần (`suc_dung_than`, `190` dòng / `143` lá, hoán vị theo cụm lá) | `r = +0,2552` (`strong_clean`: `32/46 = 69,57%` vs `72/144 = 50,0%`) | `0,00215` | `0,010749` | **`BÁC BỎ`** |

> **Giải mã sâu kẻ sống sót duy nhất của Đợt 2 (`P1`):** Khi gộp trọn `353` dòng có chi Đại vận (`283 + 70`), tỷ lệ tốt của `Nguyệt lệnh × Xung` là `18/48 = 37,5%` vs `168/305 = 55,08%` (`Δ = -17,582 pp`, `Fisher p = 0,029052` — trượt ngưỡng `Bonferroni`). Quan trọng hơn, **tỷ lệ bình tốt tổng thể của dòng đơn chi chỉ là `134/283 = 47,35%` nhưng ở dòng đa chi vọt lên `52/70 = 74,286%` (`Fisher p = 0,000052`)**. Đó là dấu vân tay rõ ràng của **thiên lệch cách kể chuyện**: lúc gặp vận xấu/xung, cổ nhân tách riêng từng vận để bình chi tiết; lúc đời thuận buồm xuôi gió, họ gộp 2–3 vận làm một câu (`67` dòng `2` chi, `3` dòng `3` chi), khiến nhóm đa chi mang `80,0%` kết cục tốt ngay cả khi có xung Nguyệt lệnh.

---

## Phần 4 · `TN11` — Kiểm định Mù đôi `100` Danh nhân Lịch sử (`Bonferroni M = 6`, `α = 0,001667`)

Mở rộng nguyên vẹn **`40` danh nhân Đợt 2** (giữ nguyên byte-for-byte) cộng thêm **`60` danh nhân mới** (`30` văn nghệ + `30` quân chính/khoa học; **tất cả đã mất `≤ 2014`**, không trùng ID, tuổi đỉnh/biến cố đều nằm trong `[17, tuổi mất)`). Kết quả trung bình qua `12` canh giờ:

| Mã | Phép thử bác bỏ (`MC = 20.000`) | Số đo thực nghiệm | `p_raw` | `p_Bonf_6` | Phán quyết |
| --- | --- | --- | ---: | ---: | --- |
| **`M1`** | Nội cá nhân: điểm `Dụng/Kỵ` năm đỉnh vs năm biến cố | `Δ = -0,12292` (*hơi ngược chiều!*) | `0,107645` | `0,64587` | **`BÁC BỎ`** |
| **`M2`** | Nội cá nhân: số dấu hiệu `SO_NAM_HAN` năm biến cố vs năm đỉnh | `Δ = -0,1275` (*ngược chiều!*) | `0,304085` | `1,0` | **`BÁC BỎ`** |
| **`M3`** | **Ngoài đời thật:** `Nguyệt lệnh × Xung` (Đại vận & Lưu niên) | `Δ_ĐV = +0,005` (`p=0,911104`); `Δ_LN = 0,0` (`p=1,0`) | `0,979951` | `1,0` | **`BÁC BỎ`** |
| **`M4`** | Hoán đổi chéo `100×100` lá số (đường chéo thật vs lệch người) | Thật `-0,12292` vs Lệch `-0,0008` | `0,958752` | `1,0` | **`BÁC BỎ`** |
| **`M5`** | Nghề văn nghệ vs quân chính/khoa học có tỷ lệ `Hỏa/Mộc` cao hơn | `Phù ức`: `0,4567` vs `0,3833`; `Điều hầu`: `0,4783` vs `0,4617` | `0,574971` | `1,0` | **`BÁC BỎ`** |
| **`M6`** | Máy học `Ridge Hat Matrix LOOCV` 25 chiều (`λ = 10,0`) đoán lĩnh vực | `acc = 62,0%`, **`AUROC = 0,6212`** (nền hoán vị `TB = 0,461`, `p95 = 0,5956`) | `0,022799` | `0,136793` | **`BÁC BỎ`** |

*(Ghi chú minh bạch kỹ thuật: công thức đóng `Ridge Hat Matrix LOOCV` được kiểm tra đối chiếu trực tiếp với vòng lặp rời từng người 100 lần cho sai số tuyệt đối **`0,0`** cả về `accuracy` lẫn `AUROC`. Dù `M6` đạt `p_raw = 0,0228`, sau hiệu chỉnh `Bonferroni` 6 phép thử `p_Bonf_6 = 0,1368` — vẫn **không** vượt chuẩn bác bỏ, và có thể bị nhiễu bởi phân bố thập kỷ/thế kỷ sinh giữa nhóm nhạc sĩ–văn hào thế kỷ 19 và chính khách–nhà khoa học thế kỷ 18–20.)*

---

## Phần 5 · So sánh Hiệp đồng Liên Viện (`🔥 yi-bat-tu` vs `🔮 yi-tu-vi`)

| Trục kiểm định | `🔥 Viện Bát Tự (yi-bat-tu)` | `🔮 Viện Tử Vi (yi-tu-vi)` | Điểm giao thoa / Bài học chung |
| --- | --- | --- | --- |
| **Không gian trạng thái** | `518.400` bộ 8 chữ (`18,98` bit); thiếu `67.565` bộ (`13,03%`) trong `150` năm | `518.400` lá âm lịch *(hội tụ cùng bậc lớn từ ràng buộc lịch pháp)* | Không phải hàng chục triệu khả năng tự do |
| **Cầu nối toán học** | Nạp Âm `60/60` theo vòng mod `5` | `Ngũ Hành Cục` (`2, 3, 4, 5, 6`) | **Song ánh 1-1 hoàn hảo** (`kim↔4, thủy↔2, hỏa↔6, thổ↔5, mộc↔3`) |
| **Thiên văn & khí hậu** | `Kepler 2`: Hạ/Đông `1,0605×` (`p = 3,83e-70`); `SVD Rank-1` Điều hầu `70,56%` | Âm lịch + tháng nhuận (giãn nở mùa) | Cả hai hệ đều mang dấu vết vật lý thiên văn trong lịch pháp |
| **Ảo giác `Barnum` & độ mỏng manh** | `17/39` Thần sát `≥ 30%`; `93,07%` Hà Lạc có nhãn khen; `+2h` lật `49%` Dụng thần | Mật độ sao/lời bình dày đặc, nhạy ranh giờ Tý/tháng nhuận | Dễ tạo cảm giác "đúng với mình" dù không có lực phân biệt |
| **Dự báo đời thật (kiểm mù)** | **`0/6`** (`n=40`, Đợt 2) và **`0/6`** (`n=100`, Đợt 3) — **toàn bộ `BÁC BỎ`** | Kết quả bác bỏ tương đồng khi kiểm mù có hiệu chỉnh `Bonferroni` | **Không dùng làm công cụ đoán vận / định mệnh** |

---

## Phần 6 · Bảng Tổng kết 3 Cột Toàn Sứ mệnh `TN1–TN11` (Dành cho CEO Anh Thắng)

| [1] Đã chứng minh chắc chắn (Toán học · Thiên văn · Văn bản) | [2] Chưa đủ lực thống kê / Giới hạn dữ liệu mở | [3] Đã **`BÁC BỎ`** thực nghiệm / Ảo giác `Barnum` & Tạo tác |
| --- | --- | --- |
| **`TN1`:** Không gian thật đúng `518.400` bộ; `Kepler 2` kéo dài mùa Hạ gấp `1,06047×` mùa Đông (`p=3,83e-70`); `1900–2049` vắng `67.565` bộ (`13,0334%`). | **`TN10 P2`:** Kho sách độc lập ngoài TTT (*Thiệu Vĩ Hoa* + *Dự báo theo Tử Bình*) mới trích tự động được `n = 9` ca có ĐV + kết quả rõ (`0` ca Xung) — **chưa đủ lực kiểm định**. | **`TN3` & `TN6`:** `H1` Phù ức tuyến tính (`52,07%`), `H2` ngưỡng cực vượng `80%→85%` (hụt khi chuyển tác giả `-3,28 pp` SVH, `-2,33 pp` TTT), `H3` Điều hầu sạch (`54,84%` vs `54,88%`), `H1` 12 nhánh vùng yếu (`AUROC=0,3586`). |
| **`TN2`:** `Tàng Can` khớp `12/12` Tam Mệnh; `Phù ức` vs `Điều hầu` chỉ đồng thuận `26,45%` (`κ=0,0805`). | **`TN10 H7` (`Sức Dụng thần`):** `r = +0,2552`, `p_raw = 0,00215`, `p_Bonf_5 = 0,010749` (sát ngưỡng `0,01`, mới trên 1 tác giả TTT — cần mẫu độc lập khác để kiểm chứng lại nếu muốn). | **`TN10 P1`:** Kẻ sống sót duy nhất Đợt 2 (`Nguyệt lệnh × Xung` đơn chi `18,18%`) **đảo chiều sang `80,0%` tốt** ở đa chi; gộp `353` dòng trượt `Bonferroni`; tỷ lệ tốt đơn chi `47,35%` vs đa chi `74,286%` (`p=0,000052`) ⇒ **tạo tác phân đoạn câu chuyện**. |
| **`TN4` & `TN8c`:** Độ mong manh khổng lồ — lệch `+2h` lật `49,0%` Dụng thần và `17,7%` nhãn ghép đôi; lật 6 dị biệt sách làm đảo `18,99%` dấu Trường Sinh và `63,7%` hành sao chồng. | **`TN11 M6` (`Ridge 25D`):** `AUROC = 0,6212` (`p_raw = 0,0228`, `p_Bonf_6 = 0,1368`) — trượt `Bonferroni` nhưng đáng lưu ý kiểm soát **nhiễu thế kỷ sinh** nếu nghiên cứu lịch sử xã hội học sau này. | **`TN10 H5/H6`:** Cái đầu/Tiết cuốc (`p_Bonf_5 = 0,19574`) và Chữ bị chặn (`p_Bonf_5 = 0,464727`, ngược chiều) — **`BÁC BỎ`**. |
| **`TN5`:** `SVD Rank-1` bảng Điều hầu đạt `70,56%` (trục nhiệt Thủy `-0,71 ↔ Hỏa +0,65`); *Đạo Tạng 1445* có `9/20` thuật ngữ Bát Tự (`36` lần). | **Dữ liệu giờ sinh chính xác ngoài đời:** Bộ `100` danh nhân dùng trung bình `12` canh giờ vì giờ sinh lịch sử hiếm ghi chính xác đến phút (làm giảm nhẹ lực thống kê trụ Giờ, nhưng **không** cứu được trụ Năm–Tháng–Ngày). | **`TN7` (`n=40`) & `TN11` (`n=100`):** **`0/6`** và **`0/6`** phép thử vượt `Bonferroni` trên đời thật (`M1–M6` đều `BÁC BỎ`, kể cả `M3` `Nguyệt lệnh × Xung` `Δ_ĐV=+0,005, Δ_LN=0,0, p_Bonf_6=1,0`). |
| **`TN8a/b`:** Nạp Âm `60/60` công thức đóng song ánh Cục Tử Vi; `Thai Nguyên`/`Cung Mệnh` = `0,0` bit mới; `40` lỗi in/sách lệch + `9` sao gỡ bỏ; `11` lỗi lá thật ở SVH & `8` lỗi ở TTT; `3/3` danh sĩ Hà Lạc khớp. | — | **Ảo giác `Barnum` & lệch ngọt:** `17/39` Thần sát `≥ 30%`, `93,067%` Hà Lạc có nhãn khen, `55,93%` cặp `compatibility.py` được khen thuận vs `7,44%` thử thách. |
| **`TN9a/b`:** Thác `Shannon` mất **`87,604%`** bit từ `L0 → L4`; `39` Thần sát / `Sổ Đời Sống` tạo chữ ký gần duy nhất (`11,55` bit); `TF-IDF` phân biệt chủ đề `Sổ Đời Sống` rõ (`72,69%` raw / `59,04%` masked). | — | — |

### Khuyến nghị thực dụng cho `yi-chronos` (`kinhdich.online`)
1. **Giữ định vị đúng Iron Rules #4/#6/#8/#9 & khung liên viện `ADR-0002` (chỉ đạo CEO Anh Thắng 28/12/2026):** không dùng Bát Tự & Hà Lạc để phán định số phận cứng, mà trình bày như **“kinh nghiệm cổ nhân có xác suất”** — trích dẫn đầy đủ **tác giả, sách, quyển, trang** một cách tôn trọng đối với mọi nhận định chưa chứng minh được là sai.
2. **Hiển thị minh bạch xác suất nền, lực thống kê & độ bất định:** cạnh mỗi nhãn `Thần sát`, `lay_cung`, `Hà Lạc` và `compatibility.py`, luôn ghi kèm tỷ lệ nền (ví dụ `93,1%` lá có ít nhất 1 trong 3 nhãn khen Hà Lạc; `55,9%` cặp ngẫu nhiên được chấm thuận) và cảnh báo nhảy kết luận khi lệch giờ sinh hoặc đổi trường phái. Đồng thời ghi rõ giới hạn lực thống kê (`statistical power`): ở `N = 100` (`50/50`, `SE0 = 0,0580`, `Bonferroni α = 0,001667` hai phía, lực `80%`), `TN11` đủ bác bỏ tiên tri cứng (**`AUROC ≥ 0,7313`**), còn tín hiệu xác suất vừa phải (`AUROC = 0,55–0,65`) cần **`N ≈ 236–2.119`** (nên không dùng `TN11` để phủ nhận sạch hay cắt bỏ trích dẫn của tiền nhân).
3. **Sửa lỗi đầu vào trước khi luận:** bắt buộc chuẩn hóa múi giờ lịch sử (`1943–1975` miền Nam UTC+8) và đính chính các dòng lá sai lịch trong kho tài liệu phục dựng (`11` dòng ở SVH, `8` dòng ở TTT).

---

*Báo cáo khép lại trọn vẹn sứ mệnh 11 thí nghiệm (`TN1–TN11`) của `🔥 Viện Bát Tự Thực Chứng · yi-bat-tu`.*
