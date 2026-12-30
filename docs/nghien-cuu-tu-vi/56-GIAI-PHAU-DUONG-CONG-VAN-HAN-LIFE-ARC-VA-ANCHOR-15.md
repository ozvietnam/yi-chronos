# 56. Giải Phẫu Đường Cong Vận Hạn (`life_arc` / `_arc_point`): Bão `điểm quay` `100%` & Nhảy Cóc Tháng Âm `anchor_day = 15`

Kiểm toán trực tiếp động cơ vận hạn sống **`engine/tu_vi/van_han.py`** (`_arc_point()` dòng `898`, `_solar_month_to_lunar()` dòng `488`) trên đoàn hệ giả lập **`60` Hoa Giáp** (`birth_year` gán đều `1950–2009` để phủ đủ tuổi `dai_van`; can–chi truyền tường minh nên không phụ thuộc năm dương) × `4` tháng âm (`1, 4, 7, 10`) × `4` giờ (`Tý, Mão, Ngọ, Dậu`), giới tính `nam`: tổng cộng **`17.280` điểm thời gian** (`4.800` *Đại Vận* `2` tầng với `cycle_index 1..5` + `9.600` *Lưu Niên* `3` tầng giai đoạn `2020–2029` + `2.880` *Lưu Nguyệt* `4` tầng năm `2026`, lọc giờ `Ngọ`), kèm quét lịch **`100` năm (`1950–2049`)**.

- **Tệp tái lập:** `scripts/tu_vi_lab/kiem_chung_dot_120.py` (chạy hết `5,9 s`).
- **Số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-120.json`.

> **Lưu ý trung thực:** đây là **bài toán kiến trúc xác định & nghịch lý ngày sinh (*birthday paradox*)** trong cách đặt ngưỡng `diem_quay` và lấy mẫu lịch dương — **không sửa `engine/tu_vi/van_han.py`** trong chuyên khảo này.

---

## 1. Bão `điểm quay` theo số tầng Tứ Hóa — **`TĨNH` bị xóa sổ (`0,00%`) ở `Lưu Nguyệt`**

Tại `van_han.py:918`, `diem_quay` bật bất cứ khi nào **có ít nhất `1` trùng phùng chứa `Kỵ`** (`any("Kỵ" in ... for t in tp)`), và `van_han.py:943–952` ép nhãn **`CẨN`** (*"chớ khởi sự lớn"*) nếu `diem_quay == True` và `khi ≤ 0,15`:

| Tầng | `n` | Trùng phùng `≥ 1` | **`diem_quay`** | `Song Kỵ` | `Lộc–Kỵ` | Chỉ `Quyền/Khoa–Kỵ` | **`DÙNG / CẨN / TĨNH` (hiện tại)** | **`mean khi` `[min, max]`** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Đại Vận (`2` tầng)** | `4.800` | `73,00%` | **`49,50%`** | `10,00%` | `17,50%` | `22,00%` | `31,5% / 35,0% / 33,5%` | `+0,0082` `[-0,7, 0,688]` |
| **Lưu Niên (`3` tầng)** | `9.600` | `98,92%` | **`91,42%`** | `25,42%` | `40,54%` | `27,88%` | `35,54% / 59,25% / 5,21%` | `-0,0531` `[-0,912, 0,875]` |
| **Lưu Nguyệt (`4` tầng)** | `2.880` | **`100,00%`** | **`100,00%`** | `38,19%` | `73,58%` | `6,28%` | **`37,5% / 62,5% / 0,0%`** | `-0,0447` `[-0,73, 0,875]` |

*(Lưu ý: `Lộc–Kỵ` và `Song Kỵ` có thể cùng xuất hiện trên cùng một điểm khi có `≥ 2` sao trùng phùng khác nhau, do đó tổng các cột con không cộng đúng bằng `diem_quay`.)*

### Ba hệ quả thực nghiệm nghiêm trọng
1. **Nhãn `TĨNH` gần như chết ở `Lưu Niên` (`500 / 9.600 = 5,21%`) và chết hoàn toàn ở `Lưu Nguyệt` (`0 / 2.880 = 0,0%`):** do nghịch lý tổ hợp `4` bộ Tứ Hóa (`4` sao × `4` tầng = `16` lượt trên `14` chính tinh + `Xương/Khúc/Tả/Hữu`), `100,00%` tháng đều vướng `Kỵ` chồng tầng.
2. **Thiên lệch khuyên *"chớ khởi sự lớn"* (`CẨN`):** `59,25%` số năm (`5.688 / 9.600`) và **`62,5%` số tháng (`1.800 / 2.880`)** gắn nhãn `CẨN`, đẩy trung vị `khi` xuống `-0,15` ở cả hai tầng.
3. **Thử nghiệm phản thực tế (*counterfactual* — siết định nghĩa `diem_quay`):**

| Tầng | `diem_quay = Lộc–Kỵ ∪ Song Kỵ` (`DÙNG / CẨN / TĨNH`) | `diem_quay = chỉ Song Kỵ` (`DÙNG / CẨN / TĨNH`) |
| --- | --- | --- |
| **Đại Vận (`2` tầng)** | `32,0% / 20,0% / 48,0%` | `34,0% / 7,0% / 59,0%` |
| **Lưu Niên (`3` tầng)** | `36,75% / 41,46% / 21,79%` | `38,96% / 16,62% / 44,42%` |
| **Lưu Nguyệt (`4` tầng)** | `37,64% / 57,6% / 4,76%` | **`40,52% / 22,33% / 37,15%`** |

→ Nếu nâng ngưỡng `diem_quay` của `Lưu Nguyệt`/`Lưu Niên` lên **`Song Kỵ`** (giữ `Lộc–Kỵ` như nhãn phụ thông tin), phân phối `DÙNG / CẨN / TĨNH` hồi phục cân đối từ `37,5% / 62,5% / 0,0%` về **`40,52% / 22,33% / 37,15%`** (và `Lưu Niên` từ `35,54% / 59,25% / 5,21%` về **`38,96% / 16,62% / 44,42%`**).

---

## 2. Lỗi lấy mẫu lịch dương `anchor_day = 15` (`1950–2049`)

Vì một tháng âm trung bình dài `29,53` ngày còn tháng dương dài `30–31` ngày, hàm `_solar_month_to_lunar(year, month, anchor_day=15)` (`van_han.py:488`) tạo ra `3` lỗi hệ thống trên **`100` năm (`1950–2049`)**:

- **`4 / 100` năm dương lặp trùng tháng `1` âm hai lần:** **`1961, 1991, 2010, 2037`** — trong đó `1961, 1991, 2010` mất tháng **`2`** âm ngay kế tiếp (ví dụ năm `2010`: `2010-02-15` và `2010-03-15` đều là `(2010, 1, False)`, nhảy sang `2010-04-15 → (2010, 3, False)`), còn riêng **`2037` giữ tháng `2` (`2037-04-15`) và mất tháng `3`** (`2037-05-15 → (2037, 4, False)`).
- **`41 / 100` năm âm bị nhảy cóc mất hẳn `1` tháng âm thường** khỏi toàn bộ chuỗi mốc ngày `15` dương (ngay cả khi quét dải mở rộng `±2` tháng để tránh tính nhầm tháng `11/12` vắt sang năm mới) — **ví dụ ngay trong năm `2026`:** `2026-05-15 → (2026, 3, False)` và `2026-06-15 → (2026, 5, False)` → **mất trọn tháng `4` âm năm `2026`!**
- **`36 / 100` năm dương** có mốc ngày `15` rơi vào **tháng nhuận**.

**Ghi chú nhỏ về `luu_tinh_5_sao`:** cả `5/5` sao lưu niên (`Kình Dương, Đà La, Lộc Tồn, Thiên Khôi, Thiên Việt`) đều tìm được vị trí bản mệnh trong `sat_tinh` / `phu_tinh` (lưu ý `Lộc Tồn` nằm trong khóa `sat_tinh` nhưng không ảnh hưởng kết quả kiểm trùng phùng).

---

## 3. Khuyến nghị kỹ thuật kế tiếp (`3` cột)

1. **Đã chứng minh chắc chắn:** `diem_quay` đạt `49,50%` (`2` tầng) → `91,42%` (`3` tầng) → **`100,00%` (`4` tầng)**, làm `TĨNH = 0,0%` ở `Lưu Nguyệt`; lấy mẫu `anchor_day = 15` làm **`4/100` năm trùng tháng `1` âm** và **`41/100` năm âm mất hẳn `1` tháng thường** (gồm tháng `4` âm năm `2026`).
2. **Đề xuất sửa (chờ chốt quy ước hiển thị):**
   - Trong `_arc_point()`, tách cờ *"có Kỵ chồng tầng"* (thông tin phụ) khỏi **`diem_quay` chính = `Song Kỵ`**, đưa phân phối `Lưu Nguyệt` về `40,52% / 22,33% / 37,15%`.
   - Trong `life_arc()` (`buoc = "thang"`), duyệt trực tiếp theo **từng tháng âm kế tiếp (`mồng 1` âm)** thay vì `anchor_day = 15` dương để đảm bảo `12`–`13` tháng âm không bao giờ bị mất hay lặp đôi.
3. **Bác bỏ:** bác bỏ giả định rằng nhãn `CẨN` xuất hiện `59,25%–62,5%` là dấu hiệu *"đa số thời điểm bất lợi"* — đó thuần túy là hệ quả tổ hợp của `4` bộ Tứ Hóa chồng lên `18` sao nhận hóa.
