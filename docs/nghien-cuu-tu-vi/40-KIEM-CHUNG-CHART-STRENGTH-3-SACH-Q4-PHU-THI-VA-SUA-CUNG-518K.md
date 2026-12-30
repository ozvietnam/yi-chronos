# 40. Kiểm Chứng `chart_strength()` Trên `518.400` Lá (`3` Bảng Độ Sáng), Vệ Sinh `q4_phu_thi_corpus.json` & `sua_cung_ham_so.json`

Chuyên khảo này vét cạn (`exhaustive sweep`) đủ **`518.400` lá số hợp lệ** để đo phân phối điểm thật của hàm `chart_strength()` (`engine/tu_vi/mieu_vuong_ham.py`) và trọng số cung `palace_weights.json`, đối chiếu sang hai bảng *Toàn Thư* và *Trung Châu* dưới cùng thang điểm, đồng thời kiểm toán `q4_phu_thi_corpus.json` (`786` dòng) và `sua_cung_ham_so.json` (`13` mục `y`) bằng đúng hàm băm `engine.tinh_hoa.loi_de.van_tay()`.

Mọi số liệu trích trực tiếp từ [`so-lieu-dot-77-strength-corpora-518k.json`](so-lieu-dot-77-strength-corpora-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_77_strength_corpora_518k.py --wiki-db <đường-dẫn-chỉ-đọc>` (**`0,09 s`**, mở `wiki.sqlite3` theo chế độ chỉ-đọc `?mode=ro`).

> Lưu ý cách đọc: `chart_strength()` là **chỉ số tổng hợp cộng tuyến tính** trên bảng miếu–hãm truyền thống; kết quả lệch dương lớn là **hệ quả của thang điểm và phân phối `Tử Vi(ngày, cục)`**, không phải kết luận phán định số phận.

---

## 1. Phân phối điểm `chart_strength()` trên `518.400` lá (`3` bảng độ sáng)

Thang điểm mặc định của `mieu_vuong_ham.json`: `miếu = +4`, `vượng = +3`, `đắc = +2`, `bình = +1`, `hãm = −2`. Trong `168` ô (`14 × 12`) của *Tân Biên*, có tới **`111 / 168` (`66,07%`)** ô mang điểm dương mạnh (`40` miếu, `37` vượng, `34` đắc), `7` ô bình (`+1`) và chỉ `50` ô hãm (`−2`).

| Bảng độ sáng (chưa nhân trọng số cung) | Nhỏ nhất | Lớn nhất | Trung bình | `rất vượng` (`≥30`) | `vượng` (`15..29`) | `bình` (`0..14`) | `yếu` (`−15..−1`) | `rất yếu` (`<−15`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`Tân Biên`** *(mặc định)* | **`−4`** | **`45`** | **`21,3933`** | **`179.712` (`34,67%`)** | `152.064` (`29,33%`) | `110.592` (`21,33%`) | `76.032` (`14,67%`) | **`0` (`0,0%`)** |
| **`Trung Châu`** *(cùng thang)* | **`13`** | `39` | **`26,3667`** | `148.608` (`28,67%`) | **`304.128` (`58,67%`)** | `65.664` (`12,67%`) | **`0` (`0,0%`)** | **`0` (`0,0%`)** |
| **`Toàn Thư`** *(cùng thang)* | **`16`** | `39` | **`26,6000`** | `152.064` (`29,33%`) | **`366.336` (`70,67%`)** | **`0` (`0,0%`)** | **`0` (`0,0%`)** | **`0` (`0,0%`)** |

*(Tỉ lệ phần trăm trong bảng làm tròn `2` chữ số thập phân từ giá trị `4` chữ số trong JSON, nên tổng hàng `Trung Châu` là `100,01%` do làm tròn.)*

### Hệ quả cốt lõi
1. **Lệch dương hệ thống (hiệu ứng "trên trung bình toàn phần"):**
   - Với bảng mặc định *Tân Biên*, **`64,0000%` (`331.776 / 518.400`)** lá nhận nhãn **`vượng` hoặc `rất vượng`**, trung bình **`+21,3933`** (cao hơn cả trung bình đều `12` cung `Tử Vi` là **`+20,50`** do phân phối phép chia Cục dồn về các vị trí điểm cao!). Nhãn `rất yếu` (`< −15`) **bất khả (`0 / 518.400`)**.
   - Nếu lắp nguyên thang điểm này lên *Trung Châu* (`14/14` sao đủ ô): **`87,3333%`** là `vượng / rất vượng`, **`0%` `yếu`**. Với *Toàn Thư* (lưu ý `6/12` thế chỉ chấm `12–13/14` sao vì hình gốc bỏ trống): **`100,0000%` (`518.400 / 518.400`)** rơi vào `vượng` hoặc `rất vượng` (`min = +16`).
2. **Đảo cực mạnh theo trường phái ở `Tý` và `Mão`:**
   - **`Tử Vi` tại `Mão` (`51.840` lá):** *Tân Biên* chấm **`−4` (`yếu`)**, *Toàn Thư* chấm **`+17`** (`13/14` sao), *Trung Châu* chấm **`+25`** (`14/14` sao — **lệch `+29` điểm**).
   - **`Tử Vi` tại `Tý` (`24.192` lá):** *Tân Biên* chấm **`−3` (`yếu`)**, *Toàn Thư* chấm **`+23`** (`14/14` sao — **lệch `+26` điểm**), *Trung Châu* chấm **`+14`**.
   - **`Tử Vi` tại `Thân` (`38.016` lá):** đỉnh tuyệt đối ở cả `3` sách (*Tân Biên* **`+45`**, *Toàn Thư* `+39` với `12/14` sao, *Trung Châu* `+39`).
3. **Điểm có trọng số (`palace_weights.json`):**
   - Nằm trong **`[−11,76, +53,38]`**, trung bình **`+23,4757`** (còn cao hơn điểm thô `+21,3933`); chỉ **`59.328 / 518.400` (`11,4444%`)** lá mang điểm âm.
   - Quy tắc *"đảo ngược ác sát thành quý"* (`Tật Ách` / `Thiên Di` + `miếu`: nhân hệ số `× 1,3`) kích hoạt trên **`217.728 / 518.400` (`42,0000%`)** lá (`294.912` lượt sao), nhưng vì trọng số gốc là `0,7` nên `0,7 × 1,3 = 0,91 < 1,0` (vẫn là chiết trừ nhẹ so với trung tính `1,0`).

---

## 2. Kiểm toán vệ sinh `q4_phu_thi_corpus.json` (`p257..p300`)

- Có **`786` dòng**, **`0` dòng rỗng `hv`/`lg`**, **`15` tên sao khác `null`**.
- **`786 / 786` (`100%`)** dòng mắc cùng lỗi lặp tiền tố `line_id` dạng `r001-r001-l001` như `chieu_dom_kinh_12cung_x_18sao.json` (Chuyên khảo `39`) — khẳng định đây là lỗi ghép chuỗi ở bộ bóc tách chung của quyển `4`.
- **`545 / 786` (`69,34%`)** dòng chưa gắn sao (`star = null`); **`14`** dòng `hv` dư (lặp câu).

---

## 3. Đối chiếu `sua_cung_ham_so.json` (`13` mục `y`) với `nhan_cau_sach.json`

Kiểm tra trực tiếp bằng hàm băm thật `engine.tinh_hoa.loi_de.van_tay()` và `sua_chu_in_sai()`:
- `sua_cung_ham_so.json` có **`7`** mục `dong` và **`13`** mục `y`.
- Trong **`13`** mục `y`:
  - **`8 / 13`** chưa có trong `nhan_cau_sach.json` (`missing_nhan`).
  - **`2 / 13`** (`5906`, `17814`, đều `"Ở HẠN"`, `sua_chu_in_sai()` không đổi chữ) khớp cả bản gốc lẫn bản sau sửa (`match_both`).
  - **`3 / 13`** (`5834`, `5903`, `17760`, đều `ve = "nguoi"`) đang giữ **vân tay bản gốc chưa qua `sua_chu_in_sai()`** (`match_raw_only_drift`): đây là `3` điểm trôi vân tay cần lưu ý khi đồng bộ lại nhãn câu sách (tuyệt đối không ghi đè đại trà vì hợp đồng câu `"nhân cung"` là sau `sua_chu_in_sai()`).
