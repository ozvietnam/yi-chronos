# 55. Phả Hệ Nhóm Đối Xứng `D₁₂` (`Z₂ × Z₂` vs `Tứ Mộ`) Trên Đủ `5` Bảng Chính Tinh & `46` Ô Phụ Tinh *Tân Biên*

Mở rộng Chuyên khảo `54` từ `3` bảng lên đủ **`5` bảng chính tinh trích từ `4` đầu sách** (`TT_Q2`, `TT_Q3`, `TC`, `TB`, `LGCT` — nối tiếp cây phả hệ Chuyên khảo `23`), đồng thời kiểm tra cấu trúc đối xứng `180°` của **`11` phụ tinh (`46` ô)** trong *Tân Biên* (`data/tu_dien_co_nguon/do_sang.json`).

- **Tệp tái lập:** `scripts/tu_vi_lab/kiem_chung_dot_118.py` (`seed = 118`, `N = 50.000` phép hoán vị *permutation* — xáo ngẫu nhiên, chạy hết `10,39 s`).
- **Số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-118.json`.
- **Ngưỡng hiệu chỉnh đa giả thuyết `Bonferroni` (hạ ngưỡng khi kiểm nhiều phép đồng thời):**
  - `180°` trên `5` bảng (`5` phép): `α₅ = 0,05 / 5 = 0,01`.
  - `12` phản xạ × `5` bảng (`60` phép): `α₆₀ = 0,05 / 60 = 0,000833`.
  - `15` cặp trục × `2` chiều × `5` bảng (`150` phép): `α₁₅₀ = 0,05 / 150 = 0,000333`.
  - Họ kiểm chứng nội dòng (`2` bảng bổ sung `TT_Q3, LGCT` × `3` kiểm định: `k = 2`, *Tứ Mộ* `same`, *Tứ Mộ* `flip` = **`6` phép**): **`α₆ = 0,05 / 6 = 0,008333`** (không áp `α₆` ngược lại cho tập khám phá `TT_Q2, TC, TB`). Ghi chú thống kê: với `TT_Q2` khuyết ô (`Mùi`), tỷ lệ `rate = match/total` cho `p_rate` thấp hơn ~2–3× so với `p_raw` và `p_cond(pt=obs)` do hiệu ứng làm tròn rời rạc (`10/21` vs `11/22`), vì vậy luôn nêu song song cả `p_rate` lẫn `p_raw` (đều chưa qua `α₁₅₀`).

> **Phụ thuộc & độc lập nguồn:** Chuyên khảo này nối tiếp Chuyên khảo `54` (PR `#529`, nên gộp `#529` trước `#532`). `TB` và `LGCT` trùng `146/147` (`99,32%`, cùng dòng *Tân Biên* Việt Nam thế kỷ XX); `TT_Q2` và `TT_Q3` là hai quyển cùng bộ *Toàn Thư*. Do đó `TT_Q3` và `LGCT` là phép kiểm **nhất quán nội dòng**, không phải `5` mẫu độc lập.

---

## 1. Chia đôi phả hệ `5` bảng chính tinh: **`Tứ Mộ` (Trung Hoa) vs `Z₂ × Z₂` (*Tân Biên*)**

| Bảng | Số ô | Khớp `180°` (`p_free_rate`) | `k = 2` (`Sửu–Mùi`, `p_rate`) | `k = 8` (`Thìn–Tuất`, `p_rate`) | `k = 2` bỏ `Thìn–Tuất` (`p_rate`) | *Tứ Mộ* `same` (`p_rate`) | *Tứ Mộ* `flip` (`p_rate`) | `Liêm Trinh` `k = 2` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| **`TT_Q2`** | `161` | `46/66` (`69,7%`, `0,00002`) | `18/57` (`31,58%`, `0,156917`) | `15/54` (`27,78%`, `0,392272`) | `8/45` (`17,78%`, `0,293774`) | `10/21` (`47,62%`, `0,00058`) | `10/21` (`47,62%`, `0,00052`) | `2/5` |
| **`TT_Q3`** | `130` | `40/52` (`76,92%`, `0,00002`) | `12/33` (`36,36%`, `0,388672`) | `16/37` (`43,24%`, `0,135757`) | `6/26` (`23,08%`, `0,293094`) | **`8/15` (`53,33%`, `0,00974`)** | **`8/15` (`53,33%`, `0,00964`)** | `1/1` |
| **`TC`** | `168` | `44/72` (`61,11%`, `0,00002`) | `14/60` (`23,33%`, `0,676266`) | `15/60` (`25,0%`, `0,554169`) | `6/48` (`12,5%`, `0,735745`) | **`12/24` (`50,0%`, `0,00026`)** | **`13/24` (`54,17%`, `0,0001`)** | `1/5` |
| **`TB`** | `168` | `61/72` (`84,72%`, `0,00002`) | **`32/60` (`53,33%`, `0,00028`)** | **`31/60` (`51,67%`, `0,00068`)** | **`20/48` (`41,67%`, `0,00052`)** | `6/24` (`25,0%`, `0,244835`) | `6/24` (`25,0%`, `0,245095`) | `5/5` |
| **`LGCT`** | `147` | `55/66` (`83,33%`, `0,00002`) | **`29/55` (`52,73%`, `0,00034`)** | `28/55` (`50,91%`, `0,00096`) | `18/44` (`40,91%`, `0,0016`) | `4/22` (`18,18%`, `0,49803`) | `4/22` (`18,18%`, `0,49943`) | `5/5` |

### Đọc bảng bằng chuẩn kiểm định nghiêm ngặt
1. **Bất biến chung `5/5` bảng:** đối xứng nguyên bậc `180°` vượt xa `α₅ = 0,01` trên cả `5` bảng (`61,11%–84,72%`, đều `p = 0,00002`).
2. **Dòng Trung Hoa (`TT_Q2`, `TT_Q3`, `TC`):**
   - **Không bảng nào có `k = 2` (`Sửu–Mùi`)**: `p_rate = 0,156917 / 0,388672 / 0,676266`.
   - **Cả `3` bảng đều nổi trội cặp *Tứ Mộ* (`Sửu–Mùi` vs `Thìn–Tuất`):** `TC` vượt `α₁₅₀ = 0,000333` ở cả `same` (`0,00026`) và `flip` (`0,0001`); tập khám phá `TT_Q2` (`p_rate = 0,00058 / 0,00052`, `p_raw = 0,00144 / 0,00132`) sát nhưng chưa qua `α₁₅₀` (không áp `α₆` cho tập khám phá); **`TT_Q3` (`8/15 = 53,33%`, `p_rate = 0,00974 / 0,00964`, `p_raw = 0,01026 / 0,01024`) cùng chiều nhưng CHƯA vượt `α₆ = 0,008333`** (không qua `α₁₅₀`).
3. **Dòng *Tân Biên* (`TB`, `LGCT`):**
   - **Cả `2` bảng vượt `α₆₀ = 0,000833` ở `k = 2`** (`TB`: `0,00028`, `LGCT`: `0,00034` — `LGCT` cũng vượt `α₆ = 0,008333`) và đều đạt `Liêm Trinh k = 2 = 5/5` (mô tả).
   - Ở `LGCT`, `k = 8` (`p = 0,00096`) và `k = 2` bỏ `Thìn–Tuất` (`p = 0,0016`) **chưa qua `α₆₀ = 0,000833`** do thiếu trọn `12` ô `Vũ Khúc` (mẫu còn `11` sao thay vì `12`; lưu ý trên `4` cặp trục còn lại thì `k = 8` bỏ `Sửu–Mùi` cũng cho đúng `20/48` ở `TB` và `18/44` ở `LGCT`).
   - **Không bảng nào có *Tứ Mộ***: `TB` `6/24` (`25,0%`, `p_rate = 0,244835`), `LGCT` `4/22` (`18,18%`, `p_rate = 0,49803`).

---

## 2. Cấu trúc `11` phụ tinh (`46` ô) trong *Tân Biên* (`do_sang.json`)

Kiểm tra các ô `đắc địa` của `11` phụ tinh được trích từ `tu-vi-dau-so-tan-bienphan2`: **`8/11` sao (`36/46` ô = `78,26%`) đối xứng `180°` hoàn hảo**:

| Phụ tinh | Số ô | Các cung | Đối xứng `180°` | Mẫu hình |
| --- | ---: | --- | :---: | --- |
| `Đà La` | `4` | Thìn, Tuất, Sửu, Mùi | Có | *Tứ Mộ* (`4` cung Thổ) |
| `Hóa Kỵ` | `4` | Thìn, Tuất, Sửu, Mùi | Có | *Tứ Mộ* (`4` cung Thổ) |
| `Văn Khúc` | `6` | Thìn, Tuất, Sửu, Mùi, Tỵ, Hợi | Có | *Tứ Mộ* + `Tỵ/Hợi` |
| `Địa Kiếp` | `4` | Dần, Thân, Tỵ, Hợi | Có | *Tứ Sinh* |
| `Bạch Hổ` | `4` | Dần, Thân, Mão, Dậu | Có | Đông–Tây (`Dần/Mão–Thân/Dậu`) |
| `Đại Hao` | `4` | Dần, Thân, Mão, Dậu | Có | Đông–Tây (`Dần/Mão–Thân/Dậu`) |
| `Thiên Hình` | `4` | Dần, Thân, Mão, Dậu | Có | Đông–Tây (`Dần/Mão–Thân/Dậu`) |
| `Thiên Khốc` | `6` | Tý, Ngọ, Mão, Dậu, Sửu, Mùi | Có | Đối xứng `6` cung |
| `Hỏa Tinh` | `5` | Dần, Mão, Thìn, Tỵ, Ngọ | Không | Cung liền tiếp phía Dương |
| `Thiên Mã` | `2` | Tỵ, Dần | Không | `2` cung *Tứ Sinh* |
| `Thiên Riêu` | `3` | Dần, Mão, Tuất | Không | Bất đối xứng `180°` |

> **Nhận xét nguồn:** tệp `do_sang.json` là bản rút tự động chưa duyệt tay (đã ghi rõ trong `_ghi_chu`), cả `46/46` ô đều mang `muc == "đắc"`. Riêng `Thiên Riêu` (trang `12`) có ghi chú `can_xem` chứa chữ lạ OCR `"− Đắc địa: Dần, Mão, Mậu, Tuất"` (`chu_la: ["Mậu"]`), ảnh hưởng trực tiếp đến số ô (`3` vs `4`) và tổng (`46` vs `47`). Vì vậy `3` sao bất đối xứng (`Hỏa Tinh`, `Thiên Mã`, `Thiên Riêu`) cần được đối chiếu trực tiếp trang in sách *Tân Biên* trước khi dùng làm quy tắc cố định.

---

## 3. Kết luận `3` cột

1. **Đã chứng minh chắc chắn:** `180°` đúng trên cả **`5/5`** bảng chính tinh (`61,11%–84,72%`, `p = 0,00002`, qua `α₅`); **`k = 2` (`Sửu–Mùi`)** lặp lại nhất quán trong dòng *Tân Biên* (`TB`: `0,00028`, `LGCT`: `0,00034`, đều qua `α₆₀` và `α₆`); ***Tứ Mộ*** vượt `α₁₅₀` ở `TC` (`0,00026 / 0,0001`), còn `TT_Q2` (`p_rate = 0,00058 / 0,00052`, `p_raw = 0,00144 / 0,00132`) sát `α₁₅₀` và `TT_Q3` (`8/15 = 53,33%`, `p_rate = 0,00974 / 0,00964`) **cùng chiều nhưng chưa qua `α₆ = 0,008333`**; `8/11` phụ tinh (`36/46` ô = `78,26%`) trong *Tân Biên* cũng đối xứng `180°`.
2. **Giả thuyết mở:** để xác định thời điểm xuất hiện phép phản xạ `k = 2` (`Z₂ × Z₂`) trước hay sau *Tân Biên* (1956), cần thêm một bảng độ sáng độc lập từ ấn phẩm *Toàn Tập* hoặc *Bắc Phái Đài Loan / Việt Nam trước 1956*; đồng thời kiểm chứng trang in cho `3` phụ tinh bất đối xứng trong `do_sang.json`.
3. **Bác bỏ:** bác bỏ giả thuyết `Z₂ × Z₂` có mặt trong *Toàn Thư* Q2/Q3 hoặc *Trung Châu*, và bác bỏ giả thuyết *Tứ Mộ* chi phối bảng *Tân Biên* / *LGCT*.
