# 54. Giải Phẫu Nhóm Đối Xứng `D₁₂` (`Z₂ × Z₂`), `15` Cặp Trục Đối Cung & Trục `Thìn–Tuất` Trên `3` Bảng Độ Sáng (`168` Ô)

Tiếp nối Chuyên khảo `50`–`53` (vốn chỉ xét **nhị phân sáng/tối** và phát hiện trục đối cung `180°` + cặp *Nhật–Nguyệt*), chuyên khảo này kiểm định **khớp đúng nguyên bậc** (`5` hoặc `7` mức tùy sách — hợp nhất `8` tên mức trên `3` bảng: `miếu, vượng, đắc, bình, hãm`, riêng *Trung Châu* có `nhàn`, riêng *Toàn Thư* có `lợi, bất đắc`) trên toàn bộ nhóm đối xứng nhị diện `D₁₂` (dihedral group — gồm `11` phép quay vòng không tầm thường `d = 1..11` gom thành `6` bước vô hướng `d = 1..6` do `d` và `12 − d` trùng cặp, cùng `12` phép phản xạ gương `k = 0..11`), và `15` cặp trục đối cung × `2` chiều ghép (`same`/`flip`).

- **Tệp tái lập:** `scripts/tu_vi_lab/kiem_chung_dot_115.py` (`seed = 115`, `N = 50.000` phép hoán vị *permutation* — xáo ngẫu nhiên, chạy hết `29,5 s`).
- **Số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-115.json`.
- **Ngưỡng hiệu chỉnh đa giả thuyết `Bonferroni` (hạ ngưỡng ý nghĩa khi thử nhiều giả thuyết cùng lúc):**
  - `6` bước quay vô hướng × `3` sách (`18` phép): `α₁₈ = 0,05 / 18 = 0,002778`.
  - `12` trục phản xạ × `3` sách (`36` phép): `α₃₆ = 0,05 / 36 = 0,001389`.
  - `15` cặp trục × `2` chiều × `3` sách (`90` phép): `α₉₀ = 0,05 / 90 = 0,000556`.
  - Giao thoa *Thái Dương* ↔ *Thái Âm* (`12` quay + `12` phản xạ) × `3` sách (`72` phép): `α₇₂ = 0,05 / 72 = 0,000694`.
  - Tự đối xứng *Nhật–Nguyệt* (`2` sao × `12` trục phản xạ × `3` sách = `72` phép, dùng tham chiếu cùng cỡ họ `α₇₂ = 0,000694`; nếu xét riêng trong `1` sao là `α₁₂ = 0,05 / 12 = 0,004167`).

> **Tôn trọng cổ nhân:** kết quả dưới đây tách rõ **dấu ấn biên tập/hình học riêng từng dòng sách** (để tra cứu đúng nguồn) khỏi khẳng định số phận.

---

## 1. Đối xứng nguyên bậc `180°` (`d = 6`) — **Bất biến chung cả `3` sách**

| Sách | Số bậc | Khớp đúng bậc `180°` (`12` sao không tính Nhật–Nguyệt) | Lệch `|Δđiểm| ≤ 1` | `mean |Δ|` | `p_free` | Qua `α₁₈` |
| --- | ---: | ---: | ---: | ---: | ---: | :---: |
| *Toàn Thư* (Q2) | `7` | **`46/66` (`69,7%`)** | `53/66` | `0,6591` | `0,00002` | Có |
| *Tân Biên* (1956) | `5` | **`61/72` (`84,72%`)** | `64/72` | `0,5139` | `0,00002` | Có |
| *Trung Châu* (Q1) | `5` | **`44/72` (`61,11%`)** | `55/72` | `0,8889` | `0,00002` | Có |

- **Không phép quay `d ∈ {1, 2, 3, 4, 5}` nào qua `α₁₈ = 0,002778`** ở cả `3` sách (*Trung Châu* `d = 3` đạt `41/144 = 28,47%`, `p_free = 0,00646`; *Toàn Thư* `d = 3` đạt `36/132 = 27,27%`, `p_free = 0,02482`; *Tân Biên* `d = 2, 4` chỉ `30/144 = 20,83%`).
- **Từng trục đối cung `180°`:** trong *Tân Biên*, **`Thìn–Tuất` đạt `12/12` (`100,0%`)** và `Sửu–Mùi` đạt `11/12` (`91,67%`), cao hơn `Tý–Ngọ` (`9/12`), `Tỵ–Hợi` (`9/12`), `Dần–Thân` (`10/12`), `Mão–Dậu` (`10/12`). Trong *Toàn Thư*, `Tỵ–Hợi` đạt `10/11` (`90,91%`) và `Thìn–Tuất` đạt `10/12` (`83,33%`). Trong *Trung Châu*, `Tỵ–Hợi` đạt `9/12` (`75,0%`) và `Mão–Dậu` thấp nhất (`5/12 = 41,67%`).

---

## 2. Phát hiện mới — **Dấu vân tay tách rời `3` dòng sách**

### 2.1. Riêng *Tân Biên*: cặp phản xạ vuông góc `Z₂ × Z₂` (*Klein 4-group* — nhóm tứ Klein: `180°`, `Sửu–Mùi` `k = 2`, `Thìn–Tuất` `k = 8`)

Kiểm định phản xạ `i → (k − i) mod 12` **có điều kiện giữ nguyên `6` cặp đối cung `180°`** (`p_cond_180`: xáo ngẫu nhiên `6` trục đối cung và lật chiều `50/50` trong từng sao):

| Sách | Trục phản xạ dẫn đầu | Khớp | `p_free` | `p_cond_180` | Qua `α₃₆` | Loại `Thìn–Tuất` (`k = 2`, `p₅` / `p₄`) |
| --- | --- | ---: | ---: | ---: | :---: | --- |
| ***Tân Biên*** | **`k = 2` (`Sửu–Mùi`)** | **`32/60` (`53,33%`)** | **`0,00002`** | **`0,00022`** | **Có** | **`20/48` (`41,67%`), `p₅ = 0,00058` (qua `α₃₆`), `p₄ = 0,00268` (chưa qua `α₃₆`)** |
| ***Tân Biên*** | **`k = 8` (`Thìn–Tuất`)** | **`31/60` (`51,67%`)** | **`0,00002`** | **`0,00036`** | **Có** | (tích `r₈ = R₆ ∘ r₂` với phép quay `180°` trong `Z₂ × Z₂`; trên `4` cặp còn lại trùng `20/48`) |
| *Toàn Thư* | `k = 2` (`Sửu–Mùi`) | `18/57` (`31,58%`) | `0,01946` | `0,158537` | Không | `8/45` (`17,78%`), `p₅ = 0,296094`, `p₄ = 0,527509` |
| *Trung Châu* | `k = 5` (`Dần/Mão–Thân/Dậu`) | `22/72` (`30,56%`) | `0,02304` | `0,0028` | Không | (`k = 2`: `6/48 = 12,5%`, `p₅ = 0,732485`, `p₄ = 0,827263`) |

- **Kiểm tra độ bền hậu nghiệm *post-hoc* (tránh ngộ nhận từ `Thìn–Tuất` `12/12`):** vì cặp `(Thìn, Tuất)` tự đối nhau qua `k = 2` và vốn khớp `12/12` ở `180°`, phép thử độ nhạy `p₅` loại hẳn `(Thìn, Tuất)` rồi hoán vị `5` trục còn lại vẫn giữ **`p₅ = 0,00058 < 0,001389`**. Nếu cố định thêm cả `Sửu–Mùi` và chỉ hoán vị `4` trục còn lại, `p₄ = 0,00268` (vẫn `< 0,05`, **nhưng chưa qua `α₃₆ = 0,001389`**; lý do kỳ vọng tăng mạnh từ `8,70` lên `11,50` là vì `Sửu–Mùi` tập trung `đắc` (`13/24`), tách khỏi `2` trục thiên `miếu/vượng` là `Tý–Ngọ` (`18/24`) / `Dần–Thân` (`18/24`) và `2` trục thiên `hãm` là `Mão–Dậu` (`12/24`) / `Tỵ–Hợi` (`12/24`)). Ghi nhận trung thực cả hai.
- **Lưu ý mô tả theo từng sao (không gắn `Bonferroni` riêng):** **`Liêm Trinh` trong *Tân Biên*** là sao duy nhất (`1/36` bảng sao–sách) đạt `Z₂ × Z₂` hoàn hảo (`180° = 6/6`, `k = 2 = 5/5`, `k = 8 = 5/5`, `exact_klein4 = True`). Các sao khác trong *Tân Biên* như *Tử Vi, Vũ Khúc, Tham Lang, Thiên Lương, Thất Sát, Phá Quân* đạt `3/5` ở cả `k = 2` và `k = 8`.

### 2.2. Riêng *Trung Châu* (và xu hướng cùng hướng ở *Toàn Thư*): cặp trục **`Tứ Mộ` (`Sửu–Mùi` vs `Thìn–Tuất`)**

Quét vét cạn `15` cặp trục đối cung × `2` chiều ghép (`same`/`flip`) dưới kiểm định `p_cond_180` (`Bonferroni` `α₉₀ = 0,000556`):

| Sách | Cặp trục #1 | Chiều | Khớp | `p_cond_180` | Qua `α₉₀` |
| --- | --- | :---: | ---: | ---: | :---: |
| ***Trung Châu*** | **`Sửu–Mùi` vs `Thìn–Tuất`** | **`flip`** | **`13/24` (`54,17%`)** | **`0,00006`** | **Có** |
| ***Trung Châu*** | **`Sửu–Mùi` vs `Thìn–Tuất`** | **`same`** | **`12/24` (`50,0%`)** | **`0,00014`** | **Có** |
| *Toàn Thư* | `Sửu–Mùi` vs `Thìn–Tuất` | `same` | `10/21` (`47,62%`) | `0,00112` | Không (sát ngưỡng) |
| *Tân Biên* | `Tý–Ngọ` vs `Dần–Thân` | `same` | `11/24` (`45,83%`) | `0,006` | Không |

- **Hệ quả đối chiếu:** cả hai bản Trung Hoa cổ/hiện đại (*Toàn Thư* và *Trung Châu*) đều xếp cặp **`Tứ Mộ` (`Sửu–Mùi` vs `Thìn–Tuất` — bốn cung Thổ)** ở hạng **#1**, và *Trung Châu* vượt xa ngưỡng `Bonferroni₉₀` ở **cả hai chiều ghép** (`flip`: `54,17%`, `same`: `50,0%`), phù hợp trực giác rằng cả `4` cung Thổ thường được gán mức sáng gần nhau (cũng giải thích phần lớn trục *Trung Châu* `k = 5, 11`: `22/72` = `12/24` & `13/24` từ *Tứ Mộ*, cộng thêm chỉ `10/48` & `9/48` từ `4` trục còn lại). Lưu ý về ô khuyết ở *Toàn Thư*: phép kiểm số đếm thô `cm >= 10` (`p_cond_180 = 0,00112` / `0,00148`) mang tính **bảo thủ** do `Mùi` khuyết `3` ô (`obs_total = 21` so với trung bình hoán vị `22,07`). Ngược lại, trong *Tân Biên*, `Sửu–Mùi` vs `Thìn–Tuất` chỉ còn `6/24` (`25,0%`, `p = 0,238295`), còn hai cặp riêng lẻ `Tý–Ngọ vs Dần–Thân` (`11/24 = 45,83%`, `p = 0,006`) và `Mão–Dậu vs Tỵ–Hợi` (`9/24 = 37,5%`, `p = 0,035`) đều chưa qua `α₉₀` (và `12/15` cặp trục của *Tân Biên* có `same == flip` do độ đối xứng `180°` cao).

---

## 3. Cặp Nhật–Nguyệt (*Thái Dương*, *Thái Âm*): trục `Thìn–Tuất` hoàn hảo ở *Tân Biên*

| Sách | Tự đối xứng tốt nhất `Thái Dương` | Tự đối xứng tốt nhất `Thái Âm` | Giao thoa quay `Dương(i) == Âm(i+d)` | Giao thoa gương `Dương(i) == Âm(k−i)` |
| --- | --- | --- | --- | --- |
| *Toàn Thư* | `k = 11` (`Tỵ/Ngọ–Hợi/Tý`): `2/5` (`p = 0,093438`) | `k = 7` (`Mão/Thìn–Dậu/Tuất`): `3/6` (`p = 0,036459`) | `d = 5`: `4/11` (`p = 0,080418`) | `k = 2`: `5/11` (`p = 0,0172`) |
| ***Tân Biên*** | `k = 8` (`Thìn–Tuất`): `3/5` (`p = 0,072019`) | **`k = 8` (`Thìn–Tuất`): `5/5` (`100,0%`, `p = 0,00076`, qua `α₁₂`, chưa qua `α₇₂`)** | `d = 6`: `9/12` (`75,0%`, `p = 0,0011`, chưa qua `α₇₂`) | `k = 2`: `9/12` (`75,0%`, `p = 0,00108`, chưa qua `α₇₂`) |
| *Trung Châu* | `k = 9` (`Thìn/Tỵ–Tuất/Hợi`): `3/6` (`p = 0,056339`) | `k = 11` (`Tỵ/Ngọ–Hợi/Tý`): `2/6` (`p = 0,198456`) | `d = 5`: `7/12` (`58,33%`, `p = 0,0062`) | `k = 3`: `5/12` (`41,67%`, `p = 0,085158`) |

- **Đồng nhất đại số của *Thái Âm* trong *Tân Biên*:** `Âm(2 − i) == Âm(i + 6)` đúng trên **`12/12`** địa chi! Hệ quả là *Thái Dương* khớp *Thái Âm* đúng `9/12` (`75,0%`) ở cả `d = 6` lẫn `k = 2` (cùng bản chất do `Âm` đã đối xứng hoàn hảo `5/5` qua trục `Thìn–Tuất`). Cả **`Thái Âm k = 8` (`p = 0,00076`)** lẫn giao thoa `9/12` (`p = 0,00108 / 0,0011`) đều **chưa qua `α₇₂ = 0,000694`** (dù `Thái Âm k = 8` qua `α₁₂ = 0,004167` nội bộ một sao), nên được ghi nhận trung thực là **tín hiệu mạnh đặc thù của *Tân Biên*, không phải định luật chung cả `3` sách**.

---

## 4. Kết luận `3` cột cho bài toán gốc của Viện

1. **Đã chứng minh chắc chắn (vượt `Bonferroni` đúng họ phép thử):**
   - `12` sao không tính Nhật–Nguyệt giữ đối xứng **nguyên bậc** `180°` ở **cả `3` sách** (`61,11%–84,72%`, `p = 0,00002`, qua `α₁₈`).
   - *Trung Châu* ghép cặp **`Tứ Mộ` (`Sửu–Mùi` vs `Thìn–Tuất`)** ở mức `54,17%` (`flip`, `p = 0,00006`) và `50,0%` (`same`, `p = 0,00014`), đều qua `α₉₀`.
   - *Tân Biên* mang thêm cấu trúc phản xạ `k = 2` (`Sửu–Mùi`, `p_cond_180 = 0,00022`) & `k = 8` (`Thìn–Tuất`, `p_cond_180 = 0,00036`), qua `α₃₆` (phép thử độ nhạy hậu nghiệm loại `Thìn–Tuất`: `p₅ = 0,00058` qua `α₃₆`, nhưng cố định thêm `Sửu–Mùi` thì **`p₄ = 0,00268` chưa qua `α₃₆`**).
2. **Tín hiệu đặc thù đáng chú ý & giả thuyết mở (chưa vượt `α₇₂`/`α₉₀` hoặc chưa có kiểm định từng sao):**
   - Riêng trong *Tân Biên*, **`Thái Âm` `5/5` trên `Thìn–Tuất`** (`p = 0,00076`, qua `α₁₂` nhưng **chưa qua `α₇₂ = 0,000694`**), giao thoa `Dương(i) == Âm(i+6)` (`9/12`, `p = 0,0011`, chưa qua `α₇₂`), và mô tả `Liêm Trinh` (`1/36` bảng sao–sách đạt `exact_klein4 = True`, chưa kèm `p` riêng từng sao).
   - Liệu cấu trúc `Z₂ × Z₂` riêng của *Tân Biên* xuất phát từ nguồn biên tập Việt Nam thế kỷ XX (làm phẳng bảng cho dễ nhớ) hay từ một bản khắc Hán khác? Kiểm tra sơ bộ thêm `2` bảng phái sinh (`TT_Q3` và `LGCT`) sẽ tách rõ nhánh nguồn ở chuyên khảo kế tiếp.
   - Cặp `Sửu–Mùi` vs `Thìn–Tuất` ở *Toàn Thư* (`10/21`, `p_raw = 0,00112`, sát ngưỡng `α₉₀ = 0,000556` do phép đếm thô bảo thủ khi `Mùi` khuyết `3` ô).
3. **Bác bỏ:**
   - **Bác bỏ** giả thuyết tồn tại phép quay `d ∈ {1, 2, 3, 4, 5}` (như đối xứng vuông góc `90°` `d = 3` hay tam hợp `120°` `d = 4`) chi phối nguyên bậc độ sáng ở bất kỳ sách nào trong `3` sách.
   - **Bác bỏ** giả thuyết trục `k = 2` (`Sửu–Mùi`) của *Tân Biên* là quy luật chung của cổ thư (*Toàn Thư* `p₅ = 0,296094`, *Trung Châu* `p₅ = 0,732485`).
