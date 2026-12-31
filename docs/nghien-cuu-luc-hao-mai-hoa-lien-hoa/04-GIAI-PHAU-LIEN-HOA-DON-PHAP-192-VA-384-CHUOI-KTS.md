# Giải Phẫu Liên Hoa Độn Pháp: `192` Trạng Thái Gieo Tay, `384` Bộ Toán Học & Thiên Lệch Tỷ Lệ Nền

- **Ngày đo:** `2026-12-31`
- **Bản nền:** `origin/main` (sau PR `#999`)
- **Nguồn số liệu tái lập:** [so-lieu-lien-hoa-192.json](so-lieu-lien-hoa-192.json) · Kịch bản: `scripts/luc_hao_lab/kiem_chung_lien_hoa_192.py` · Kiểm thử: `tests/test_dot194_lien_hoa_192.py`.
- **Ranh giới nhận thức:** Báo cáo chỉ đo các **bất biến toán học nội tại**, **nhánh mã chết**, và **tỷ lệ nền** (`base rate`) của động cơ `engine/lien_hoa/` đang gắn trên giao diện web (`LienHoaPanel.vue`); tuyệt đối không coi đây là bằng chứng thực nghiệm ngoài đời.

---

## 1. Định Lý Chẵn–Lẻ (`192 / 384 = 50,00%`) & Hoàn Thành Chuỗi `100%`

Quét trọn lưới **`24 × 24 = 576`** cặp số `(number_right_hand, number_left_hand)` (`lcm(8, 6) = 24`) qua `cast_lien_hoa(...)`:

1. **Chỉ đúng `192 / 384` (`50,00%`) bộ `(Thượng, Hạ, Hào)` đạt được bằng hai số gieo tay:** do bất biến chẵn–lẻ `(upper_num + lower_num) % 2 == hao % 2` đúng trên toàn bộ **`192/192`** hạt giống.
2. **Độ hoàn thành chuỗi `100,00%`:**
   - Trên `192` hạt giống gieo tay: **`192/192` (`completed = true`)**, chia đều tuyệt đối **`64` mỗi loại**: `1` đợt (`5` không–thời sự), `2` đợt (`9` không–thời sự), `3` đợt (`13` không–thời sự). Tổng **`1.728`** không–thời sự (**`1.536`** hậu đề, trung bình **`9,00`** không–thời sự/lần gieo).
   - Trên trọn `384` bộ toán học `(1..8) × (1..8) × (1..6)`: **`384/384` hoàn thành** (`128` đợt `1`, `128` đợt `2`, `128` đợt `3`).

---

## 2. Nhánh Chết `"Độc thân / tu hành"` (`0/192` & `0/384`)

Trong `engine/lien_hoa/luan_su.py:103`, nhánh:

- `if menh_lt == "TA" and truoc_menh == "TA":` trả nhãn `"Độc thân / tu hành"`.

Tuy nhiên `engine/lien_hoa/khong_thoi.py:124-135` **chỉ gán `"TA"`** cho nửa *Hổ Quái* cùng phía `ta_side`. Nửa đối diện (`truoc_menh`) **không bao giờ mang nhãn `"TA"`** (`0/192` gieo tay và `0/384` toán học), nên nhánh `"Độc thân / tu hành"` xuất hiện **`0` lần** trên cả hai giới `nam` / `nữ`.

---

## 3. Thiên Lệch Cấu Trúc `Mệnh Cung` (`Hổ Quái`): `6,20×` (`192`) và `5,00×` (`384`)

| Lục thân (`Mệnh cung` Tiên đề) | `192` gieo tay | Tỷ lệ (`192`) | `truoc_menh` (`192`) | `384` toán học | Tỷ lệ (`384`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Thê Tài (`T`)** | **`62`** | **`32,29%`** | `41` | **`120`** | **`31,25%`** |
| **Quan Quỷ (`Q`)** | **`62`** | **`32,29%`** | `41` | **`120`** | **`31,25%`** |
| **Huynh Đệ (`H`)** | `28` | `14,58%` | `52` | `48` | `12,50%` |
| **Quẻ Chủ (`TA`)** | `20` | `10,42%` | **`0`** | `48` | `12,50%` |
| **Phụ Mẫu (`P`)** | **`10`** | **`5,21%`** | `29` | **`24`** | **`6,25%`** |
| **Tử Tôn (`C`)** | **`10`** | **`5,21%`** | `29` | **`24`** | **`6,25%`** |

- Do phép trích *Hổ Quái* (hào `2-3-4` và `3-4-5`), **`T + Q = 124/192 (64,58%)`**, gấp **`6,20×`** cặp **`P + C = 20/192 (10,42%)`** (trên `384` bộ toán học là `240` vs `48`, đúng **`5,00×`**).
- Phân bố **`Chủ sự` trên `1.536` hậu đề** (tất cả `192` chuỗi) cũng lệch **`5,33×`**: `TA = 384` (đúng **`2,00`/chuỗi** hậu đề, **`3,00`/chuỗi** nếu tính cả Tiên đề = `576`), `T = 276`, `Q = 276`, `P = 264`, `C = 264`, `H = 72`.

---

## 4. Tỷ Lệ Nền Các Lĩnh Vực Hiển Thị Trên Web (`192` Hạt Giống)

Toàn bộ `10` lĩnh vực (`6` mục `luan_su` + `4` mục `luan_su_deeper`) cho **phân bố hoàn toàn giống hệt giữa `nam` và `nữ`** (kể cả `ls.marriage` do tính đối xứng `T = 62` và `Q = 62`).

| Lĩnh vực | Nhãn xuất hiện nhiều / đáng chú ý | Số lượng / `192` | Tỷ lệ |
| --- | --- | ---: | ---: |
| **Hôn nhân (`ls.marriage`)** | `Bất thành / bất thường` | **`101`** | **`52,60%`** |
| **Hôn nhân (`ls.marriage`)** | `Thành — hợp cách` / `có sự bất ngờ` | `62` / `29` | `32,29%` / `15,10%` |
| **Tài lộc (`ls.wealth`)** | `Có thu nhập nhưng có hao` | **`100`** | **`52,08%`** |
| **Tài lộc (`ls.wealth`)** | `Hao nhiều` + `Hao tổn / khốn cùng` | `18 + 14 = 32` | `16,67%` |
| **Con cái (`lsd.children`)** | `Hiếm con / muộn con` | **`62`** | **`32,29%`** |
| **Học vấn (`lsd.study`)** | `Học vấn hạn chế` / `Trung bình` / `Tốt` | `62` / `84` / `46` | `32,29%` / `43,75%` / `23,96%` |
| **Sức khỏe (`ls.health`)** | `Bệnh nặng, ít cơ may` / `Trung tính` | **`28`** / `147` | **`14,58%`** / `76,56%` |
| **Xuất hành (`ls.travel`)** | `Hiểm nguy` / `An toàn` / `Có lợi có hại` | `44` / `44` / `86` | `22,92%` / `22,92%` / `44,79%` |
| **Sự nghiệp (`lsd.career`)** | `Bình thường` / `Cùng tốt` | `104` / `28` | `54,17%` / `14,58%` |
| **Kiện tụng (`lsd.lawsuit`)** | `Có thể có kiện, quý nhân hỗ trợ` / `Rủi ro` | `86` / `28` | `44,79%` / `14,58%` |

---

## 5. Khuyến Nghị Thực Dụng Cho Sản Phẩm (Đợt Sau)

1. **Làm dịu câu chữ mang tính định mệnh trên `luan_su.py` / `luan_su_deeper.py`:** hơn một nửa lần gieo ngẫu nhiên (`52,60%`) bị gắn `"Bất thành / bất thường"`, gần `1/3` (`32,29%`) bị gắn `"Hiếm con / muộn con"` hay `"Học vấn hạn chế"`, và `14,58%` bị gắn `"Bệnh nặng, ít cơ may"` dù đây chỉ là tỷ lệ nền hình học của *Hổ Quái*.
2. **Xử lý nhánh chết `both_ta`:** ghi chú minh bạch hoặc tách rõ điều kiện kiểm định để tránh để quy tắc không bao giờ kích hoạt trong mã nguồn.
