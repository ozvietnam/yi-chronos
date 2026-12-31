# Chuyên khảo 32 — Thiên Lệch Độ Dài Ghi Chép, Cắt Cụt Sống Sót & Thứ Tự Lời Bình Trên `386` Dòng *Trích Thiên Tủy*

> **Đợt 143 (`TN71–TN72`)** · Kiểm toán cấu trúc viết sách trong bộ `386` lời bình *Trích Thiên Tủy Xiển Vi* (`219` lá): số trụ Đại Vận ghi đầy đủ (`n_full = 0, 1, 2, 3`), số mốc (`n_moc`), tỷ lệ từ mất mát (`亡/死/卒/不禄`), phân tầng `CMH`, tính đồng nhất `5` hành *Nạp Âm*, kiểm tra bỏ-từng-hành và thiên lệch thứ tự câu đầu tiên trong mỗi lá (`MC = 20.000` hoán vị, `SEED = 20261231`) · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN71` — Thiên lệch độ dài chuỗi Đại Vận (hiệu ứng *cắt cụt khi kể chuyện*)

### 1.1. Càng ghi nhiều trụ đầy đủ trong một câu, càng ít từ mất mát và càng nhiều vận tốt!

| Số trụ Đại Vận đủ Can–Chi trong câu (`n_full`) | Số dòng | Vận tốt | Tỷ lệ vận tốt | Có từ mất mát | Tỷ lệ mất mát |
|---|---:|---:|---:|---:|---:|
| `0` trụ (chỉ ghi `chi` hoặc `can` lẻ) | `117` | `51` | **`43,59%`** | `39` | **`33,33%`** |
| `1` trụ đầy đủ | `199` | `97` | `48,74%` | `54` | `27,14%` |
| **`2` trụ đầy đủ** | **`67`** | **`49`** | **`73,13%`** | **`2`** | **`2,99%`** |
| **`3` trụ đầy đủ** | **`3`** | **`3`** | **`100,00%`** | **`0`** | **`0,00%`** |

- **Xu hướng `Spearman` (`MC = 20.000`):**
  - `n_full` vs vận tốt: **`r = +0,1871`**, `MC p = 0,000400` *(mốc `n_moc`: `r = +0,2140`, `MC p = 0,000050`)*.
  - `n_full` vs từ mất mát: **`r = −0,2171`**, `MC p = 0,000050`.
  - So sánh gộp **`n_full >= 2`** (`52/70 = 74,29%`) vs **`n_full <= 1`** (`148/316 = 46,84%`): chênh **`+27,45` điểm `%`**, **`Fisher p = 0,000034`**.
- **Theo loại mốc ghi chép:** chỉ *Thiên can* lẻ (`14/33 = 42,42%`, mất mát `30,30%`); chỉ *Địa chi* lẻ (`37/84 = 44,05%`, mất mát `34,52%`); có ít nhất `1` trụ đầy đủ (`149/269 = 55,39%`, mất mát `20,82%`).
- **Cơ chế ngôn ngữ học:** khi tác giả kể một giai đoạn hưng thịnh kéo dài (*"vận X rồi vận Y liên tiếp phát đạt"*), câu văn thường liệt kê `2–3` trụ liên tiếp; ngược lại, khi đương số gặp nạn hoặc qua đời, chuỗi lời bình bị **cắt cụt** ở `0` hoặc `1` trụ.

### 1.2. *Lục Xung* và *Nạp Âm* sống sót thế nào sau khi phân tầng theo `n_full` & `n_moc`?

| Tầng dữ liệu (`n_full`) | *Lục Xung*: Có vs Không (`Fisher p` thô) | *Nạp Âm Năm – Đại Vận*: Có vs Không (`Fisher p` thô) |
|---|---|---|
| `n_full = 0` (`84` dòng chỉ có *Địa chi*) | **`4/33` (`12,12%`) vs `33/51` (`64,71%`)**, **`−52,58` điểm `%`**, `p = 0,000002` | — |
| `n_full = 1` (`199` dòng đơn trụ) | `20/55` (`36,36%`) vs `77/144` (`53,47%`), `−17,11` điểm `%`, `p = 0,039090` | `27/72` (`37,50%`) vs `70/127` (`55,12%`), `−17,62` điểm `%`, `p = 0,018743` |
| **`n_full >= 2` (`70` dòng đa trụ)** | **`26/35` (`74,29%`) vs `26/35` (`74,29%`)**, **`0,00` điểm `%`**, **`p = 1,000000`** | `21/31` (`67,74%`) vs `31/39` (`79,49%`), `−11,75` điểm `%`, `p = 0,285476` |

- **Kiểm định phân tầng `CMH` toàn cục vẫn giữ ý nghĩa:**
  - *Lục Xung* (`353` dòng): phân tầng `n_full` cho **`χ² = 16,3657`, `OR = 0,3866`, `p = 0,000052`**; phân tầng `n_moc` cho `χ² = 17,9496`, `OR = 0,3592`, `p = 0,000023`.
  - *Nạp Âm Năm – Đại Vận* (`269` dòng): phân tầng `n_full` cho **`χ² = 6,8858`, `OR = 0,5002`, `p = 0,008688`**; phân tầng `n_moc` cho `χ² = 7,0051`, `OR = 0,4963`, `p = 0,008128`.
- **Phát hiện phụ sắc nét:** hiệu ứng cực mạnh của *Lục Xung* tập trung **mạnh nhất ở nhóm câu chỉ ghi `Địa chi` lẻ (`−52,58` điểm `%`)** và **biến mất hoàn toàn (`0,00` điểm `%`) ở nhóm `n_full >= 2`** (nơi cả hai nhánh đều đạt trần `74,29%` do thiên lệch kể chuyện nhiều vận hưng thịnh!). Tương tự, trên `70` dòng đa trụ, nếu chỉ xét **trụ đầy đủ đầu tiên** thì cả *Nạp Âm* (`18/25 = 72,00%` vs `34/45 = 75,56%`, `p = 0,780420`) lẫn *Lục Xung* (`13/18 = 72,22%` vs `39/52 = 75,00%`, `p = 1,000000`) đều phẳng lặng.

---

## 2. Kết quả `TN72` — Thiên lệch thứ tự lời bình trong lá & độ bền bỏ-từng-hành *Nạp Âm*

### 2.1. Câu đầu tiên của mỗi lá luôn *"tốt"* hơn câu sau tới **`+18,50` điểm `%`**!

- **Câu đầu tiên mỗi lá (`219` dòng):** **`131/219` (`59,82%`)** vận tốt.
- **Các câu tiếp theo trong cùng lá (`167` dòng):** **`69/167` (`41,32%`)** vận tốt (**`−18,50` điểm `%`**, **`Fisher p = 0,000330`**).
- **Nếu chỉ giữ ĐÚNG `1` câu đầu tiên mỗi lá (`0` tương quan cụm lá!):**
  - *Lục Xung* (`202` dòng có *Địa chi*): `28/58` (**`48,28%`**) vs `96/144` (**`66,67%`**), chênh **`−18,39` điểm `%`**, **`Fisher p = 0,017202`** *(thô chưa hiệu chỉnh, giữ nguyên dấu âm rõ)*.
  - *Nạp Âm Năm – Đại Vận* (`109` dòng đơn trụ đầu tiên): `18/36` (**`50,00%`**) vs `45/73` (**`61,64%`**), chênh `−11,64` điểm `%`, **`Fisher p = 0,303825`** *(không đạt ý nghĩa thống kê)*.

### 2.2. Tính đồng nhất `5` hành *Nạp Âm* & kiểm tra bỏ-từng-hành (`199` dòng đơn trụ)

- **Kiểm định đồng nhất `χ²` trên `386` dòng:**
  - *Nạp Âm trụ Năm:* *Mộc* `46,36%`, *Hỏa* `46,94%`, *Thổ* `52,38%`, *Kim* `53,85%`, *Thủy* `60,27%` (`χ² = 4,0265`, `p = 0,402428` — không lệch hệ thống).
  - *Nạp Âm trụ Ngày:* *Thổ* `39,22%`, *Hỏa* `51,85%`, *Thủy* `52,78%`, *Mộc* `55,17%`, *Kim* `55,93%` (`χ² = 4,0761`, `p = 0,395801` — không lệch hệ thống).
- **Bỏ lần lượt từng hành *Nạp Âm* trụ Năm (`199` dòng):**

| Hành bị loại | Có khắc → vận tốt | Không khắc → vận tốt | Chênh lệch | `Fisher p` thô |
|---|---:|---:|---:|---:|
| Bỏ *Mộc* | `19/49` (`38,78%`) | `49/89` (`55,06%`) | `−16,28` điểm `%` | `0,077053` |
| Bỏ *Hỏa* | `23/61` (`37,70%`) | `64/114` (`56,14%`) | `−18,44` điểm `%` | `0,026189` |
| Bỏ *Thổ* | `25/58` (`43,10%`) | `62/109` (`56,88%`) | `−13,78` điểm `%` | `0,104877` |
| Bỏ *Kim* | `23/59` (`38,98%`) | `47/89` (`52,81%`) | `−13,83` điểm `%` | `0,130117` |
| Bỏ *Thủy* | `18/61` (`29,51%`) | `58/107` (`54,21%`) | **`−24,70` điểm `%`** | `0,002234` |

Cả `5/5` lần bỏ đều giữ hướng âm (`−13,78` đến `−24,70` điểm `%`), tức chênh lệch giữa các lá **không** do một hành cá biệt nào tạo ra; đáng chú ý khi bỏ *Thủy* thì chênh lệch còn mạnh hơn (`−24,70` điểm `%`).

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Bộ `386` lời bình *Trích Thiên Tủy* có **hai thiên lệch cấu trúc rất lớn**: **(1)** *cắt cụt độ dài* (`n_full >= 2`: `74,29%` tốt, `2/70 = 2,86%` mất mát vs `n_full <= 1`: `46,84%` tốt, `p = 0,000034`; `Spearman` mất mát **`r = −0,2171, MC p = 0,000050`** ở cấp dòng); **(2)** *thứ tự kể chuyện* (câu đầu `59,82%` vs câu sau `41,32%`, `p = 0,000330`) | Mọi phân tích thống kê tiếp theo trên bộ cổ thư này **bắt buộc phân tầng theo `n_full` và kiểm chứng riêng trên `219` câu đầu tiên mỗi lá** để loại bỏ tương quan cụm và cắt cụt (lưu ý `MC Spearman`, `CMH`, `χ²` ở mục này tính ở cấp dòng nên luôn đối chiếu kèm phép kiểm `219` câu đầu) | Gộp chung `n_full = 0, 1, 2, 3` rồi kết luận nguyên nhân thuần mệnh lý (thực tế chỉ riêng việc câu ghi `2` trụ đã đẩy xác suất *"vận tốt"* lên `73,13%`–`74,29%` và xóa sạch hiệu ứng *Lục Xung* về `0,00` điểm `%`!) |
| Sau khi phân tầng `CMH` theo `n_full`, *Lục Xung* vẫn giữ hiệu ứng mạnh (**`p = 0,000052`**, và vẫn âm `−18,39` điểm `%` trên `202` câu đầu tiên mỗi lá, `p thô = 0,017202`) | Tiếp tục giữ *Nạp Âm Năm – Đại Vận* ở trạng thái **giả thuyết mở**: dù `CMH n_full p = 0,008688` và cả `5/5` phép bỏ hành đều âm, nó đã trượt trên **câu đầu tiên mỗi lá** (`109` dòng, `p = 0,303825`), trượt trên **dấu nội lá** (`17 vs 17`, Chuyên khảo 31), và phẳng trên `70` dòng đa trụ (`p = 0,780420`) | Dùng riêng các dòng *đa trụ* hoặc *câu không ghi đủ Can* để khái quát hóa ra ngoài *Trích Thiên Tủy* (đặc biệt `n_full = 0` chiếm tới `33,33%` từ mất mát và đẩy *Lục Xung* xuống `12,12%`!) |
| Phân bố vận tốt theo `5` hành *Nạp Âm* trụ Năm (`p = 0,4024`) và trụ Ngày (`p = 0,3958`) **không** lệch hệ thống | Cập nhật ấn bản `v12.0` cùng Chuyên khảo 31 (đồng thời áp dụng luôn các ghi chú nhỏ P3 của Chuyên khảo 31) | Đổ lỗi cho một hành *Nạp Âm* cá biệt (như *Thủy* hay *Mộc*) gây ra khác biệt giữa các lá trong bộ sách cổ |
