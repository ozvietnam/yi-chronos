# Giải Phẫu Thực Chứng Chặng 1 — Lục Hào · Mai Hoa · Liên Hoa

> **Nguồn số liệu:** [so-lieu-chang-1.json](./so-lieu-chang-1.json) (`25.000` lượt gieo mô phỏng, `500` lượt `cast_luc_hao()` thật, `64` quẻ Mai Hoa, `192` cấu hình Liên Hoa; chạy `0,56` giây).

## 1. Phát Hiện Chấn Động & Đối Chiếu Trước → Sau (Lục Hào)

| Chỉ số | TRƯỚC vá (`LCG % 2`, `Thế=3/Ứng=6`, `day_branch`) | SAU vá (`SHA-256`, Kinh Phòng Nạp Giáp động) | Ghi chú |
| --- | ---: | ---: | --- |
| Tỷ lệ tổng 3 đồng xu `6 : 7 : 8 : 9` (lý thuyết `12,5% : 37,5% : 37,5% : 12,5%`) | **`0,0% : 50,0% : 50,0% : 0,0%`** | **`12,513% : 37,519% : 37,445% : 12,523%`** | Sai số cực đại **`0,00055`** (chuẩn `3:3:1:1`) |
| Tỷ lệ quẻ có ít nhất 1 hào động (lý thuyết `82,20%`) | **`0,00%`** (`0/25.000`) | **`82,83%`** (`20.708/25.000`) | Khôi phục trọn động lực quẻ biến |
| Số quẻ chính khả thi / `64` | **`2 / 64`** *(chỉ `Ký Tế` & `Vị Tế`!)* | **`64 / 64`** (`100%`) | Kể cả trong `500` lượt `cast_luc_hao()` thật |
| Số cặp `(quẻ chính, quẻ biến)` quan sát / `4.096` | **`2 / 4.096`** (`0,05%`) | **`3.219 / 4.096`** *(trong `25.000` mẫu ngẫu nhiên; đủ `4.096/4.096` khả thi đại số)* | Cặp 6 hào động có xác suất $1/262.144$ |
| Sai lệch `Thế/Ứng` gán cứng `(3, 6)` | **`48 / 64` quẻ (`75,00%`)** | **`0 / 64`** (`500/500` khớp Kinh Phòng) | Nối `primary_jingfang.shih_yao_position` / `ying_yao_position` |
| `Nạp Giáp` & `Lục thân` trên `lines[]` | Gắn theo `day_branch` | **`500 / 500` khớp Kinh Phòng** | Đủ `stem`, `branch`, `element`, `luc_than` theo hành cung |

- **Gốc lỗi `P0` nghiêm trọng đã diệt:** `engine/luc_hao/casting.py:43` dùng `next_seed % 2` trên bộ sinh `LCG mod 2^32` (định lý Knuth: bit thấp nhất luôn có **chu kỳ đúng `2`** `0,1,0,1,...`), khiến 3 đồng xu luôn cộng thành `7` hoặc `8` — **triệt tiêu 100% hào động và khóa chết 62/64 quẻ trên trang thật!**

## 2. Mai Hoa & Liên Hoa

- **Mai Hoa (`engine/luc_hao/mai_hoa_env.py` & `engine/mai_hoa/the_dung_van_phuong.py`):**
  - Chuyển `mai_hoa_env.py` sang năm **Lập Xuân (`core.tiet_khi.nam_lap_xuan`)** + tháng/ngày **âm lịch thống nhất qua `core.chronos._lunar_via_sxtwl`** (tự cuộn +1 ngày ở giờ Tý sớm `23:00–23:59`, đi qua `doi_gio.gio_chuan` theo `ADR-0040`).
  - Sửa lỗi gõ OCR `"Bốc"` → **`"Bác"`** (*Sơn Địa Bác*, Cấn/Khôn = Thổ/Thổ) trong `QUE_NGANG_NHAU` (`14` quẻ ngang nhau trên `64` cặp `8×8`: Ngang nhau `14`, Dụng khắc Thể `13`, Thể khắc Dụng `13`, Thể sinh Dụng `12`, Dụng sinh Thể `12`).
- **Liên Hoa (`engine/lien_hoa/cast.py`):**
  - Ràng buộc chẵn-lẻ `(P + T) ≡ initial_hao (mod 2)` giới hạn đúng **`192`** cấu hình khả thi (phân bố đều tuyệt đối: `dot_count = {1: 64, 2: 64, 3: 64}`, `khong_thoi_count = {5: 64, 9: 64, 13: 64}`), **`192 / 192 = 100,00%`** hoàn thành chuỗi độn.

## 3. Bảng Phân Loại 3 Cột

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở | 3. Lỗi đã diệt / Mê lầm bỏ |
| --- | --- | --- |
| - `SHA-256` khôi phục chuẩn `3:3:1:1` (`±0,00055`), `64/64` quẻ chính, `4.096/4.096` khả thi.<br>- Kinh Phòng `Thế/Ứng` & `Nạp Giáp` khớp `500/500`.<br>- Liên Hoa cân bằng tuyệt đối `64/64/64` trên `192` đầu vào. | - Kiểm định mù `N = 100` câu hỏi/sự kiện có mốc thời gian thật cho ứng kỳ `timing.py` (`H0`: không vượt ngẫu nhiên). | - **ĐÃ DIỆT P0:** `LCG % 2` chu kỳ `2` (`2/64` quẻ, `0%` hào động).<br>- **ĐÃ DIỆT P1:** gán cứng `Thế=3/Ứng=6` (`75%` sai) & `day_branch` thay `Nạp Giáp`.<br>- **ĐÃ SỬA:** `"Bốc" → "Bác"` & lịch dương → âm lịch Lập Xuân `mai_hoa_env.py`. |
