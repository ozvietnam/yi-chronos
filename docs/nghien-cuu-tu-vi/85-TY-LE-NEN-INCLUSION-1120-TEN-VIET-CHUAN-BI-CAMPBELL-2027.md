# 85. Tỷ Lệ Nền *Inclusion Table* (`1–9`) Trên `1.120` Tổ Hợp Họ Tên Việt Nam Mô Phỏng — Gói Chuẩn Bị Chống *Barnum* Trước Mốc `2027-01-01`

> **Cảnh báo bản quyền & dữ liệu:** Tác phẩm *Your Days Are Numbered* (Florence Campbell, `1931`) **vẫn đang khóa cứng** cho đến đúng **`2027-01-01T00:00:00Z`**. Chuyên khảo này **không** trích dẫn nguyên văn ấn phẩm đang khóa và **không** chứa họ tên cá nhân thật (`Zero-PII`). Toàn bộ số liệu được đo trực tiếp bằng hàm `engine.than_so.extended.inclusion_table()` trên **`1.120` tổ hợp mô phỏng** từ `14` họ phổ biến công khai (`VN_TOP14_SURNAMES_NORTH`, tổng thô `89,1%`, chuẩn hóa nội bộ về `100%`) ghép với tên đệm truyền thống (`Văn` / `Thị` / không đệm) và `40` từ vựng tên gọi truyền thống (`20` nam, `20` nữ).

---

## 1. Tại sao phải đo trước mốc `2027-01-01`?

Hàm `inclusion_table()` đang chạy so sánh tần suất mỗi chữ số `1..9` với **mốc trung bình đều `L/9`** (`engine/than_so/extended.py:127`) và gắn nhãn các số có tần suất bằng `0` là *"Bài Học Nghiệp (số thiếu)"*. Khi kết hợp trực tiếp với cấu trúc chính tả Việt Nam, cả hai mốc *"thiếu số"* lẫn *"trên trung bình"* đều bị lệch hệ thống rất mạnh. Chuyên khảo này tiếp nối bộ ba Chuyên khảo `81` (văn xuôi Việt/Anh), `82` (14 họ phổ biến) và `83` (tên đệm `Văn`/`Thị`) để cung cấp **bảng tỷ lệ nền đầy đủ** trước khi mở khóa ấn phẩm năm `1931`.

## 2. Xác suất thiếu chữ số (*"Karmic Lesson"* base rate) — `97,49%` đến `100,00%`

| Nhóm tổ hợp (`280` tên/nhóm) | Độ dài TB (`L`) | Mốc đều `L/9` | Số chữ số thiếu TB | Thiếu `>= 1` số | Đủ cả `9` số |
| --- | ---: | ---: | ---: | ---: | ---: |
| `Họ + Văn + Tên nam` | `11,32` | `1,258` | `2,63` | **`99,42%`** | `0,58%` |
| `Họ + Thị + Tên nữ` | `11,22` | `1,247` | `2,09` | **`97,49%`** | `2,51%` |
| `Họ + Tên nam` (không đệm) | `8,32` | `0,925` | `3,71` | **`99,94%`** | `0,06%` |
| `Họ + Tên nữ` (không đệm) | `8,22` | `0,913` | `3,89` | **`100,00%`** | `0,00%` |

### Phân bố số lượng chữ số bị thiếu (%)

| Nhóm tổ hợp | `0` số | `1` số | `2` số | `3` số | `4` số | `5+` số |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Họ + Văn + Tên nam` | `0,58%` | `13,37%` | `29,19%` | **`38,98%`** | `15,15%` | `2,73%` |
| `Họ + Thị + Tên nữ` | `2,51%` | `19,96%` | **`48,48%`** | `24,64%` | `4,30%` | `0,11%` |
| `Họ + Tên nam` | `0,06%` | `0,97%` | `14,25%` | `27,03%` | **`29,66%`** | `28,04%` |
| `Họ + Tên nữ` | `0,00%` | `1,35%` | `9,06%` | `20,89%` | **`40,22%`** | `28,48%` |

**Kết luận định lượng:** Thiếu `2–3` chữ số (khi có đệm `Văn`/`Thị`) hoặc `3–5+` chữ số (khi không đệm) là **trạng thái bình thường áp đảo** của tên người Việt, không phải dấu hiệu hiếm cá biệt.

## 3. Thiên lệch từng chữ số `1..9` do `VĂN` (`{1,4,5}`) và `THỊ` (`{2,8,9}`)

### 3.1. Xác suất vắng mặt `P(count[d] == 0)` (%)

| Nhóm | `1` | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Họ + Văn + Tên nam` | `0,00` | **`64,06`** | `17,07` | `0,00` | `0,00` | **`66,50`** | `19,60` | `35,91` | **`59,79`** |
| `Họ + Thị + Tên nữ` | `26,62` | `0,00` | `22,76` | **`70,21`** | `4,55` | **`66,50`** | `17,96` | `0,00` | `0,00` |
| `Họ + Tên nam` | `36,60` | `64,06` | `17,07` | `66,08` | `5,45` | `66,50` | `19,60` | `35,91` | `59,79` |
| `Họ + Tên nữ` | `26,62` | `76,87` | `22,76` | `70,21` | `4,55` | `66,50` | `17,96` | `39,90` | `64,06` |

### 3.2. Tỷ lệ số trội `P(d ∈ dominant)` và trên mốc đều `P(count[d] > L/9)` (%)

| Chỉ số | `1` | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `dominant` (`Họ + Văn + Tên nam`) | `28,23` | `0,56` | `9,84` | `13,39` | **`84,99`** | `0,89` | `4,07` | `3,87` | `0,67` |
| `above_avg` (`Họ + Văn + Tên nam`) | `65,26` | `3,76` | `43,21` | `36,64` | **`95,74`** | `4,44` | `53,91` | `13,12` | `5,42` |
| `dominant` (`Họ + Thị + Tên nữ`) | `11,85` | `13,66` | `7,26` | `3,31` | **`67,24`** | `1,50` | `15,13` | `33,95` | `19,97` |
| `above_avg` (`Họ + Thị + Tên nữ`) | `27,89` | `32,59` | `31,59` | `6,26` | **`78,27`** | `5,12` | `59,45` | `65,44` | `43,54` |

*(Ghi chú: Tổng hàng `dominant` vượt `100%` vì các chữ số hòa đỉnh đều được đưa vào `tbl["dominant"]`.)*

## 4. Quy tắc bắt buộc khi mở khóa gói *Campbell 1931* sau `2027-01-01T00:00:00Z`

1. **Mọi thẻ diễn giải `karmic_lessons` phải hiển thị tần suất nền** (ví dụ: thiếu số `6` xảy ra ở **`66,50%`** tổ hợp mô phỏng ở cả bốn nhóm; thiếu số `4` ở **`70,21%`** tên nữ có `Thị`; thiếu số `2` / `9` ở **`64,06%` / `59,79%`** tên nam có `Văn`).
2. **Mọi thẻ nhấn mạnh số `5` là *"đam mê tiềm ẩn / nổi trội"*** phải ghi chú rõ **chính tả họ `Nguyễn` (`N=5, E=5, N=5`) và tên đệm `Văn` (`N=5`)** đẩy số `5` lên mốc **`67,24%–84,99%` số trội** và **`78,27%–95,74%` trên trung bình đều `L/9`**.
3. **Thay mốc so sánh đơn thuần `L/9`** bằng đối chiếu song song với **tỷ lệ nền ngôn ngữ tiếng Việt** (từ Chuyên khảo `81–83` và `85`) khi trình bày trên giao diện học thuật.
4. **Giới hạn mẫu:** Tập `20` tên nam và `20` tên nữ dùng trong kiểm định là danh mục khái niệm cân bằng để tách cơ chế chính tả, không đại diện cho phân bố điều tra dân số toàn quốc (không gán trọng số tần suất tên gọi chưa kiểm chứng); `14` họ dùng biến thể Bắc `Hoàng`/`Vũ` (như ghi tại Chuyên khảo `82`, `Huỳnh` và `Hoàng` giữ nguyên một chữ `7`, còn `Võ`/`Vũ` đổi chữ `6 ↔ 3`).

---

*Mã tái lập: `scripts/tu_vi_lab/kiem_dinh_ten_viet_day_du_1_9.py` · Kiểm thử tự động: `tests/tu_vi_lab/test_dot260_vn_fullname_inclusion.py`.*
