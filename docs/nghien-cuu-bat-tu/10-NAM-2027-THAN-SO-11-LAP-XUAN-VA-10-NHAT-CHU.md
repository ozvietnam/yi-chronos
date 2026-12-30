# Đợt 10 — Ma Trận Năm 2027: Thần Số Chủ `11/2`, Biên Lập Xuân 2020–2030 & `10` Nhật Chủ × `30` Ngày Tháng Giêng

- **Tệp tái lập:** `scripts/bat_tu_lab/kiem_chung_bat_tu_dot_10.py`
- **Dữ liệu số:** `docs/nghien-cuu-bat-tu/so-lieu-dot-10.json` (`12.146 B`, tất định khớp từng byte qua 2 lần chạy)
- **Kiểm thử:** `tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_10.py`
- **Phạm vi:** `0` dữ liệu người thật, `0` mô hình ngôn ngữ trả phí; gọi trực tiếp các mô-đun sống của kho (`engine/than_so/cycles.py`, `core/tiet_khi.py`, `engine/phong_thuy/tet_xuat_hanh.py`, `engine/bat_tu/thap_than.py`).

---

## 1. Thần Số Học Năm Thế Giới `2027` (`11` vs `2`) — Độ ẩn Số Chủ trong Năm Cá Nhân

Năm dương lịch **`2027`** có tổng chữ số **`2 + 0 + 2 + 7 = 11`**: đây là **Số Chủ (`Master Number`)** khi giữ nguyên (`reduce_number(2027, keep_master=True) == 11`), nhưng rút gọn về **`2`** theo chế độ số đơn (`keep_master=False`).

Hàm `personal_year(day, month, 2027)` hiện tính `raw = reduce_number(month) + reduce_number(day) + reduce_number(2027)` (vẫn giữ `11` ở đầu vào) rồi ép kết quả hiển thị bằng `reduce_number(raw, keep_master=False)`.

| Tập đo | Tổng mẫu | Số mẫu đạt `11/22/33` nếu giữ Số Chủ | Tỷ lệ bị ẩn về số đơn | Phân rã `11 / 22 / 33` |
|---|---|---|---|---|
| Toàn bộ `(tháng, ngày)` sinh (gồm `29/02`) | `366` | **`38`** | **`10,38%`** | `9` ngày `11` · **`27` ngày `22`** · `2` ngày `33` |
| Một thế kỷ dương lịch `1900–1999` (`1900` không nhuận) | `36.524` | **`3.800`** | **`10,40%`** | Đồng nhất với tổ hợp `366` ngày |

Phân bố `366` tổ hợp khi **rút về số đơn** (`1..9`) gần như đều tuyệt đối (`39–42` ngày mỗi số):
`1: 39`, `2: 40`, `3: 39`, `4: 41`, `5: 42`, `6: 42`, `7: 42`, `8: 40`, `9: 41`.
Khi **giữ Số Chủ** (`11, 22, 33`): số `4` tụt mạnh từ **`41 → 14`** (nhường `27` ngày cho `22`), số `2` tụt từ **`40 → 31`** (nhường `9` ngày cho `11`), số `6` tụt từ **`42 → 40`** (nhường `2` ngày cho `33`).

> **Ý nghĩa cho người dùng:** Nếu có người hỏi vì sao ứng dụng hiện Năm Cá Nhân `2027` là số `4` (thay vì `22/4`), khác biệt nằm hoàn toàn ở quy ước hiển thị có giữ Số Chủ hay không — giá trị `raw` vẫn được bảo toàn.

---

## 2. Biên Lịch `Lập Xuân` vs `Mùng 1 Tết Âm Lịch` (`2020–2030`)

Trên `11` năm liên tiếp **`2020–2030`**, có **`5/11` năm** (`2021`, `2024`, `2026`, `2027`, `2029`) tiết **Lập Xuân** (kinh độ Mặt Trời `315°`, quy đổi từ giờ Bắc Kinh `+08:00` trong `core/tiet_khi.py` về giờ Việt Nam `+07:00` bằng cách trừ 1 giờ) đến **trước** Mùng 1 Tết âm lịch:

| Năm | Lập Xuân (giờ VN, `UTC+7`) | Mùng 1 Tết | Độ lệch (`Tết − Lập Xuân`) | Lập Xuân trước Tết? |
|---|---|---|---|---|
| 2020 | `2020-02-04 16:03:12` | `2020-01-25` | `-10` ngày | Không |
| 2021 | `2021-02-03 21:58:39` | `2021-02-12` | `+9` ngày | Có |
| 2022 | `2022-02-04 03:50:35` | `2022-02-01` | `-3` ngày | Không |
| 2023 | `2023-02-04 09:42:20` | `2023-01-22` | `-13` ngày | Không |
| 2024 | `2024-02-04 15:26:53` | `2024-02-10` | `+6` ngày | Có |
| 2025 | `2025-02-03 21:10:13` | `2025-01-29` | `-5` ngày | Không |
| 2026 | `2026-02-04 03:01:51` | `2026-02-17` | `+13` ngày | Có |
| **2027** | **`2027-02-04 08:45:59`** | **`2027-02-06`** | **`+2` ngày** | **Có** |
| 2028 | `2028-02-04 14:30:53` | `2028-01-26` | `-9` ngày | Không |
| 2029 | `2029-02-03 20:20:25` | `2029-02-13` | `+10` ngày | Có |
| 2030 | `2030-02-04 02:08:04` | `2030-02-03` | `-1` ngày | Không |

> **Lưu ý thực tế cho Tết Đinh Mùi 2027:** Khoảng **`08:46` sáng ngày `04/02/2027` đến hết ngày `05/02/2027` (giờ VN)** là **2 ngày giao thời**: theo Lịch Âm vẫn là cuối năm **Bính Ngọ**, nhưng theo Bát Tự tiết khí đã sang năm **Đinh Mùi**! (Chi tiết `lap_xuan_iso` gốc `+08:00` lưu trong `so-lieu-dot-10.json` là `2027-02-04T09:45:59.933853+08:00`.)

---

## 3. Ma Trận `10` Nhật Chủ × `30` Ngày Tháng Giêng Đinh Mùi 2027 (`2027-02-06..2027-03-07`)

- **Đối xứng chính xác:** `30` ngày liên tiếp phủ đúng `3` chu kỳ `10` Thiên Can, nên **mỗi trong `10` Nhật Chủ (`Giáp..Quý`) nhận đúng `3` ngày cho mỗi loại Thập Thần** (`10 × 3 = 30`).
- **Phân bố Hoàng/Hắc Đạo & cờ kỵ:** **`16/30` (`53,33%`) ngày Hoàng Đạo**, **`11/30` (`36,67%`) ngày dính cờ kỵ**.
- **Kiểm định chi-bình phương (`χ²`, `df = 4`) giữa Ngũ Hành Thiên Can ngày và trạng thái Hoàng Đạo:**

| Ngũ hành Thiên Can ngày | Tổng số ngày | Số ngày Hoàng Đạo | Kỳ vọng theo độc lập |
|---|---|---|---|
| Mộc | `6` | `4` | `3,20` |
| Hỏa | `6` | `4` | `3,20` |
| Thổ | `6` | `3` | `3,20` |
| Kim | `6` | `3` | `3,20` |
| Thủy | `6` | `2` | `3,20` |

Kết quả: **`χ² = 1,875`**, **`p = 0,7587`** (phép tính chính xác cho `df = 4`: `p = e^(-χ²/2) × (1 + χ²/2)`). **Không bác bỏ giả thuyết độc lập (`H0`)** — tức là lịch Hoàng/Hắc Đạo (phụ thuộc Địa Chi và tháng) vận hành độc lập với Thập Thần Thiên Can ngày. Người tra lịch không nên hiểu lầm rằng có một hành nào tự động «tốt hơn» trong Tháng Giêng 2027.

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở tiếp theo | Mê lầm / ngộ nhận cần tránh |
|---|---|---|
| Năm `2027` có `38/366` (`10,38%`) ngày sinh và `3.800/36.524` (`10,40%`) ngày thế kỷ `1900–1999` đạt Số Chủ `11/22/33` nếu không rút gọn | Bổ sung chú thích `22/4`, `11/2`, `33/6` tùy chọn trên thẻ Năm Cá Nhân `2027` khi `raw` khớp Số Chủ | Khẳng định «người sinh năm 2027 trước Mùng 1 Tết đều là tuổi Bính Ngọ trong Bát Tự» (sai ở `04–05/02/2027` sau `08:46` sáng VN) |
| Giai đoạn `2020–2030` có `5/11` năm Lập Xuân đến trước Mùng 1 Tết (2027 lệch `+2` ngày) | Đánh dấu tự động ngày giao thời Lập Xuân–Tết trên biểu mẫu nhập ngày sinh | Tin rằng hành Mộc hay Hỏa tự động có tỷ lệ ngày Hoàng Đạo vượt trội trong Tháng Giêng 2027 (`χ² = 1,875`, `p = 0,7587`) |
