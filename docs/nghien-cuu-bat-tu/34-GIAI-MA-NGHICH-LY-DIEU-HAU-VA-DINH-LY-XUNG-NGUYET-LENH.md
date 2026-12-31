# Chuyên khảo 34 — Giải Mã Trọn Vẹn Nghịch Lý *Điều Hầu* & Định Lý Va Chạm *Nguyệt Lệnh* (`120` Ô Bảng Cổ)

> **Đợt 146 (`TN75–TN76`)** · Giải thích tận gốc vì sao phép tra *Điều hầu* (`BANG_DIEU_HAU`) chỉ đạt `40,59%–44,56%` ở Chuyên khảo 33 (`−14,94` điểm `%`!). Phân rã `386` / `353` dòng *Trích Thiên Tủy Xiển Vi* theo `4` mùa, `5` hành trội, `3` dải độ vượng (`<40%`, `40–80%`, `>=80%`), va chạm *Lục Xung*, kiểm định phân tầng kép `CMH` (`MC = 20.000` hoán vị, `SEED = 20261231`), và chứng minh **định lý va chạm *Nguyệt lệnh*** trên toàn bộ `120` ô `BANG_DIEU_HAU` + `40` lá mẫu Thiệu Vĩ Hoa · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN75` — Hai nguyên nhân tạo nên cú sụt **`−14,94` điểm `%`** của *Điều hầu*

### 1.1. Phân rã theo `4` mùa và `5` hành trội (loại trừ nghịch lý *Simpson* đơn giản)

| Nhóm cắt lớp (`386` dòng) | Khớp *Điều hầu* → tốt | Không khớp → tốt | Chênh lệch | `Fisher p` thô |
|---|---:|---:|---:|---:|
| Mùa Xuân | `30/64` (`46,88%`) | `32/57` (`56,14%`) | `−9,27` điểm `%` | `0,363790` |
| **Mùa Hạ** | **`17/48` (`35,42%`)** | **`31/52` (`59,62%`)** | **`−24,20` điểm `%`** | **`0,017622`** |
| Mùa Thu | `16/27` (`59,26%`) | `22/37` (`59,46%`) | `−0,20` điểm `%` | `1,000000` |
| **Mùa Đông** | **`20/49` (`40,82%`)** | **`32/52` (`61,54%`)** | **`−20,72` điểm `%`** | **`0,047154`** |

Cả **`4/4` mùa** và **`5/5` hành trội** (*Mộc* `−1,40`, *Thổ* `−5,71`, *Hỏa* `−15,44`, *Thủy* `−18,10`, *Kim* `−19,23` điểm `%`) đều mang dấu âm hoặc gần `0`; đặc biệt **cú sụt tập trung toàn bộ ở hai mùa khí hậu cực đoan là *Hạ* (`−24,20` điểm `%`) và *Đông* (`−20,72` điểm `%`)**, trong khi *Thu* phẳng tuyệt đối (`−0,20` điểm `%`).

### 1.2. Nguyên nhân 1 — Va chạm trực diện với vùng *Cực vượng / Tòng* (`phe >= 80%`)!

| Dải độ vượng `phe` (`386` dòng) | Khớp *Điều hầu* → tốt | Không khớp → tốt | Chênh lệch | `Fisher p` thô |
|---|---:|---:|---:|---:|
| Yếu (`< 40%`) | `22/53` (`41,51%`) | `36/67` (`53,73%`) | `−12,22` điểm `%` | `0,202188` |
| **Cân bằng (`40%–80%`)** | **`57/100` (`57,00%`)** | **`52/90` (`57,78%`)** | **`−0,78` điểm `%`** | **`1,000000`** |
| **Cực vượng (`>= 80%`)** | **`4/35` (`11,43%`)** | **`29/41` (`70,73%`)** | **`−59,30` điểm `%`** | **`< 0,000001`** |

- Trên **`353` dòng có *Địa chi***: dải `40%–80%` gần bằng nhau tuyệt đối (`57,78%` vs `58,33%`, `−0,56` điểm `%`, `p = 1,000000`); dải **`>= 80%`** lao dốc **`4/28` (`14,29%`) vs `26/38` (`68,42%`)** (`−54,14` điểm `%`, `p = 0,000014`).
- **Kiểm tra độ bền riêng nhóm `>= 80%`:**
  - `MC` hoán vị `20.000` lần: **`p = 0,000050`**.
  - Khi **loại sạch *Lục Xung*** (`46` dòng): vẫn sụt **`2/15` (`13,33%`) vs `22/31` (`70,97%`)**, chênh **`−57,63` điểm `%`**, `Fisher p = 0,000370`.
  - Khi chỉ giữ **câu đầu tiên mỗi lá** (`36` dòng, `0` tương quan cụm): **`3/11` (`27,27%`) vs `17/25` (`68,00%`)**, chênh `−40,73` điểm `%`, `Fisher p = 0,033512`.
  - **Đối chiếu sạch cụm `202` câu đầu theo `3` dải độ vượng** *(trước khi kiểm soát Lục Xung)*: dưới `40%` là `17/34` (`50,00%`) vs `23/34` (`67,65%`, `−17,65` điểm `%`, `p = 0,217680`); `40%–80%` là `29/50` (`58,00%`) vs `35/50` (`70,00%`, `−12,00` điểm `%`, `p = 0,297560`); `>= 80%` là `3/9` (`33,33%`) vs `17/25` (`68,00%`, `−34,67` điểm `%`, `p = 0,115709`).
  - *(Cần lưu ý: dải `>= 80%` là `76` dòng / `36` lá trong sách cổ Nhậm Thiết Tiều — phản ánh triết lý «thuận thế không nghịch thế» của riêng tác giả, không phải bằng chứng nhân quả đời thực.)*

### 1.3. Nguyên nhân 2 — Khớp *Điều hầu* tự kéo tỷ lệ *Lục Xung* tăng vọt **`+14,96` điểm `%`**!

- Trên **`353` dòng có *Địa chi***:
  - Khi **khớp *Điều hầu***: **`71/166` (`42,77%`)** gặp *Lục Xung* bản mệnh!
  - Khi **không khớp *Điều hầu***: chỉ **`52/187` (`27,81%`)** gặp *Lục Xung* (**`+14,96` điểm `%`**, **`Fisher p = 0,003644`**).
  - Xung trực tiếp chi **Tháng** (*Nguyệt lệnh*): `28/166` (`16,87%`) vs `20/187` (`10,70%`, `p = 0,119208`).
- **Phép kiểm quyết định (`CMH` loại nhóm `>= 80%`, phân tầng theo *Lục Xung*):**
  - Khi **bỏ `phe >= 80%` và kiểm soát *Lục Xung***: **`χ² = 0,0131`**, **`OR = 0,9726`**, **`p = 0,909033`**!
  - Tức là toàn bộ hiệu ứng *"ngược dấu"* của *Điều hầu* trên lá thường **tan biến sạch về đúng `OR = 0,9726` (trung tính tuyệt đối)**.
  - *(Đối chiếu thêm: `CMH` toàn bộ `353` dòng phân tầng theo «Lục Xung» còn `OR = 0,6793, p = 0,078331`; phân tầng kép `phe × xung` còn `OR = 0,6590, p = 0,054049`; riêng `CMH` phân tầng theo `phe` `386` dòng đạt `p = 0,001857` vì chưa tách «Lục Xung».)*

---

## 2. Kết quả `TN76` — Định lý va chạm *Nguyệt lệnh* trên `120` ô `BANG_DIEU_HAU` & `40` lá Thiệu Vĩ Hoa

| Phép đo cấu trúc (thuần toán học, không phụ thuộc sách *TTT*) | Giá trị đo được | Kỳ vọng ngẫu nhiên | Ghi chú |
|---|---:|---:|---|
| Xác suất chọn đều `1` chi thuộc hành *Điều hầu* chính xung **chi Tháng** (`120` ô) | **`14,17%`** | `8,33%` | Gấp **`1,70×`** mức ngẫu nhiên |
| Riêng **Mùa Hạ** (`30` ô) | **`26,67%`** | `8,33%` | Gấp **`3,20×`**! (*Thủy* xung *Ngọ / Tỵ*) |
| Riêng **Mùa Đông** (`30` ô) | **`16,67%`** | `8,33%` | Gấp **`2,00×`**! (*Hỏa* xung *Tý / Hợi*) |
| Riêng **Mùa Xuân** (`30` ô) | `8,33%` | `8,33%` | Đúng bằng mức ngẫu nhiên |
| Riêng **Mùa Thu** (`30` ô) | `5,00%` | `8,33%` | Thấp hơn mức ngẫu nhiên |
| Lá *Trích Thiên Tủy* cực vượng (`>= 80%`): *Điều hầu* đánh ngược phe mình | **`30/36` (`83,33%`)** | — | Va chạm trực diện *Tòng cách* |
| Mẫu *Thiệu Vĩ Hoa* (`40` lá): *Điều hầu* chính ngược phe *Phù ức* | **`15/40` (`37,50%`)** | — | Hơn `1/3` lá mẫu xung đột nội bộ |

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Nghịch lý *Điều hầu* (`40,59%–44,56%` ở Chuyên khảo 33) được **giải mã trọn vẹn bởi `2` cơ chế**: **(1)** va chạm *Cực vượng / Tòng* (`>= 80%`: **`11,43%` vs `70,73%`**, **`−59,30` điểm `%`**, `MC p = 0,000050`; `83,33%` lá `>= 80%` bị đánh ngược phe mình); **(2)** định lý toán học trên `120` ô `BANG_DIEU_HAU` đẩy xác suất xung *Nguyệt lệnh* lên **`14,17%`** (mùa Hạ **`26,67%` = `3,20×`**, mùa Đông **`16,67%` = `2,00×`**) và kéo *Lục Xung* thực tế từ `27,81%` lên **`42,77%`** (`p = 0,003644`) | Kiểm tra lại nếu có cổ thư chuyên theo phái *Cùng Thông Bảo Giám* độc lập (ngoài Nhậm Thiết Tiều) xem quy tắc *Điều hầu* có vượt trung tính trên dải `40%–80%` hay không | Nói *"cứ đi ngược Điều hầu là tốt"* — thực tế **khi bỏ nhóm `>= 80%` và kiểm soát *Lục Xung*, `CMH` của *Điều hầu* bằng `OR = 0,9726` (`p = 0,909033`, hoàn toàn trung tính)**! |
| Trên dải cân bằng **`40%–80%`**, *Điều hầu* hoàn toàn phẳng (**`57,00%` vs `57,78%`, `p = 1,000000`**; có *Địa chi*: `57,78%` vs `58,33%`, `p = 1,000000`) | — | Áp cứng bảng *Điều hầu* lên lá cực vượng mà không kiểm tra xung đột với thế của lá (ngay trên `40` lá mẫu Thiệu Vĩ Hoa đã có **`37,50%`** xung đột trực diện với *Phù ức*) |
