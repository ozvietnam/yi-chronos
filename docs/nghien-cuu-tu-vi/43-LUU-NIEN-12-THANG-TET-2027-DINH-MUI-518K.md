# 43. Lưu Niên & Vận `12` Tháng Tết `2027` (*Đinh Mùi*) Trên `518.400` Lá & `5` Bảng Tứ Hóa

Chuyên khảo này vét cạn (`exhaustive sweep`) mô-đun chạy thật `engine/tu_vi/luu_nien_12_thang.py` cho năm âm lịch sắp tới **`2027` (Đinh Mùi)** trên toàn bộ **`518.400` lá số hợp lệ** × đủ **`5` bảng Tứ Hóa**.

Mọi số liệu trích trực tiếp từ [`so-lieu-dot-85-tet-2027-luu-nien-518k.json`](so-lieu-dot-85-tet-2027-luu-nien-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_85_tet_2027_luu_nien_518k.py` (**`0,37 s`**, đối chứng chéo **`0 / 144` sai lệch** trên `12` lá tổng hợp qua `tinh_luu_nien_12_thang_tet()` thật).

> Lưu ý cách đọc: tỷ lệ `"Lộc đồng cung"` và `"Kỵ đồng cung"` là **tỷ lệ nền xác suất** để người đọc không hiểu nhầm các điểm hội tụ theo tháng là hiếm có hay là lời phán vận hạn; giữ thái độ tôn trọng di sản cổ nhân.

---

## 1. Lịch pháp & Tứ Hóa năm `2027` (Đinh Mùi)

- **Mùng 1 Tết Đinh Mùi:** **`2027-02-06`** (không có tháng nhuận: `leap_month = null`).
- **`12` tháng âm lịch** (Ngũ Hổ Độn khởi `Nhâm Dần`): `Nhâm Dần`, `Quý Mão`, `Giáp Thìn`, `Ất Tỵ`, `Bính Ngọ`, `Đinh Mùi`, `Mậu Thân`, `Kỷ Dậu`, `Canh Tuất`, `Tân Hợi`, `Nhâm Tý`, `Quý Sửu`.
- **Tứ Hóa can năm `Đinh`** **giống hệt nhau `100%` trên cả `5` bảng Tứ Hóa** (thuộc nhóm `7` can bất biến: `Giáp, Ất, Bính, Đinh, Kỷ, Tân, Quý`; `3` can khác nhau là `Mậu, Canh, Nhâm`).
- **Khóa chẵn–lẻ tháng Giêng (`m = 1`):** vì `Mùi` là năm Âm chi (hệ quả Định lý *Đẩu Quân*, Chuyên khảo `41`), cung Lưu Nguyệt tháng Giêng **chỉ rơi vào `6` cung lẻ** (`Huynh Đệ`, `Tử Tức`, `Tật Ách`, `Nô Bộc`, `Điền Trạch`, `Phụ Mẫu` — đúng **`86.400` lá = `1/6` mỗi cung**). Có đúng **`0 / 518.400` (`0,0%`)** lá số mở tháng Giêng tại cung `Mệnh`.

---

## 2. Bẫy tỷ lệ nền (`base rate`) cho `"Lộc đồng cung"` & `"Kỵ đồng cung"` năm `2027`

| Bảng Tứ Hóa | `≥ 1` tháng **Lộc đồng cung** | Tỉ lệ (`518.400`) | `≥ 1` tháng **Kỵ đồng cung** | Tỉ lệ (`518.400`) |
| --- | ---: | ---: | ---: | ---: |
| `mac_dinh` | **`345.600`** | **`66,6667%`** (`2/3`) | **`353.832`** | **`68,2546%`** |
| `toan_thu_ban_dich` | `345.600` | `66,6667%` | `353.832` | `68,2546%` |
| `trung_chau` | `345.600` | `66,6667%` | `353.832` | `68,2546%` |
| `toan_thu_gian_the` | `345.600` | `66,6667%` | **`353.904`** | **`68,2685%`** |
| `thien_luong` | `345.600` | `66,6667%` | `353.904` | `68,2685%` |

- **Đúng `2/3` toàn bộ lá số** (`345.600 / 518.400`) có ít nhất `1` tháng `"Lộc đồng cung"` và hơn `68%` có ít nhất `1` tháng `"Kỵ đồng cung"` trong năm `2027`. Điều này khẳng định nhắc lịch chú ý là hữu ích, còn diễn giải như *"năm đặc biệt hiếm"* là rơi vào bẫy Barnum.
- **Lệch trường phái ở tháng `9` (`Canh Tuất`):** số lượt `"Kỵ đồng cung"` **riêng tháng `9` bằng nhau** giữa các bảng (`ky_diff_months_across_5_schools = []`), nhưng do đổi sao `Canh.Kỵ` (`Thiên Đồng` ↔ `Thái Âm`) nên phần giao với các tháng khác lệch đúng **`72` lá** (`353.832` vs `353.904`).

---

## 3. Độ phân hóa chống Barnum (`measure_jaccard_diversity`)

Trên **`36` hồ sơ tổng hợp** (`630` cặp so sánh chéo, `12` tháng × `3` giờ, không dùng ngày sinh cá nhân thật):
- **Jaccard trung bình:** **`0,062`** (độ trùng lặp rất thấp giữa các lá số khác nhau).
- **Nhỏ nhất:** **`0,0`** · **Lớn nhất:** **`0,9024`**.
