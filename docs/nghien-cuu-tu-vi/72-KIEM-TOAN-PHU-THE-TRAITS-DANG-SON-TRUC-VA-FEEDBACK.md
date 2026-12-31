# Chuyên khảo 72 — Khớp nhầm `*_X_single` & `28/104` mục khuyết ở `phu_the_partner_traits.py`, cân bằng `144` cặp `dang_son_truc.py`, tín hiệu `phu_the_signals.py` và hợp đồng `feedback_store.py`

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-168-phu-the-traits-dang-son-truc-feedback.json`](so-lieu-dot-168-phu-the-traits-dang-son-truc-feedback.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_168.py`](../../scripts/tu_vi_lab/kiem_chung_dot_168.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_168.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_168.py).
> Lưu ý: kết quả thuần kiểm toán mã nguồn và đại số tổ hợp hữu hạn (`144` cặp tháng–giờ cho trục Đằng Sơn; mẫu cố định `12` Hoa Giáp đầu × `12` tháng × `12` giờ, `day=15`, `nam` = `1.728` lá cho nhóm Phu Thê); không dùng dữ liệu đời tư hay mô hình ngôn ngữ lớn.

## 1. Tóm tắt 4 phát hiện cốt lõi

1. **Khuyết `"trait"`, khớp nhầm `*_X_single` trên cung `2` sao và `48` ca có chính tinh vẫn rỗng ở `engine/tu_vi/phu_the_partner_traits.py`:**
   - Gồm **`14`** bảng sao, **`37`** khóa, **`104`** mục mô tả, **`0/104`** cụm từ tự hại.
   - **`28/104` (`26,92%`)** mục mô tả chỉ có `warning` mà **thiếu hoặc rỗng `"trait"`** → hàm trả `"trait": ""` trong danh sách kết quả.
   - Hàm `_match_traits_key()` (`phu_the_partner_traits.py:756, 763`) **không kiểm `len(chinh_tinh) == 1`** ở nhánh `if "single" in parts:`. Do đó **`12`** khóa `*_X_single` (ví dụ `Tử Vi_X_single`, ghi chú "độc tọa") vẫn bắn kèm khi cung Phu Thê có **`2` chính tinh** (như *Tử–Phá, Tử–Phủ, Tử–Tham, Tử–Tướng, Tử–Thất*), kéo **`468/1.728` (`27,08%`)** lá mẫu khớp `>= 2` khóa cùng lúc.
   - Có **`276/1.728` (`15,97%`)** lá mẫu nhận `traits` rỗng: `228` lá *Vô chính diệu* và **`48` (`2,78%`) lá có chính tinh nhưng chưa có khóa khớp** (`Thái Dương@Tỵ`: `24`, `Vũ Khúc@Thìn`: `24`).

2. **Phân bố gần `1:1:1` trên toàn bộ `144` cặp `(tháng âm, chi giờ)` của `engine/tu_vi/dang_son_truc.py`:**
   - `8` sao trục Đằng Sơn (*Tả, Hữu, Hình, Diêu* theo tháng; *Xương, Khúc, Không, Kiếp* theo giờ) độc lập với năm sinh và giới tính (`year_or_gender_changes_balance = false`).
   - Trên **`144`** cặp `(tháng, giờ)` khả dĩ:
     - `thiên âm`: **`49/144` (`34,03%`)**
     - `thiên dương`: **`47/144` (`32,64%`)**
     - `lưỡng cực giao`: **`45/144` (`31,25%`)**
     - `tĩnh`: **`3/144` (`2,08%`)**
   - Ghi chú tài liệu `dang_son_truc.py:16` vẫn còn chữ nội bộ `"Iron Rule #4/#6 + #8"`.

3. **Tỷ lệ nền `3` tín hiệu `engine/tu_vi/phu_the_signals.py` (`1.728` lá mẫu):**
   - `dao_hoa_field`: `none = 1.533 (88,72%)` · `vừa = 81 (4,69%)` · `mạnh = 114 (6,60%)` (tổng có tín hiệu: **`195/1.728 = 11,28%`**).
   - `doc_than_risk` (cộng dồn `0..3` yếu tố): `0 = 722 (41,78%)` · `1 = 778 (45,02%)` · `2 = 226 (13,08%)` · `3 = 2 (0,12%)` (ngưỡng `>= 2` yếu tố: **`228/1.728 = 13,19%`**).
   - `duyen_xa`: **`408/1.728` (`23,61%`)**.

4. **Hợp đồng riêng tư rõ ràng ở `engine/tu_vi/feedback_store.py`:**
   - Kho SQLite riêng (`user_feedback.sqlite3`), tập nhãn chuẩn `["chua", "dung", "khong"]`.
   - `save_feedback()` (`:44, 48`) từ chối `user_id` rỗng bằng `ValueError: save_feedback yêu cầu user_id (privacy)`; `get_feedback("")` (`:64, 66`) trả `[]`; `khau_vi()` (`:109`) giới hạn `trai_nghiem[:20]`.
   - Ghi chú tài liệu `feedback_store.py:6` vẫn còn chữ nội bộ `"Iron Rule"`.

## 2. Top khóa `*_X_single` bắn nhầm trên cung `2` sao (`1.728` lá mẫu)

| Khóa `*_X_single` | Số lần bắn nhầm trên cung `2` sao |
| --- | ---: |
| `Tử Vi_X_single` | 120 |
| `Thiên Tướng_X_single` | 120 |
| `Thiên Phủ_X_single` | 108 |
| `Cự Môn_X_single` | 84 |
| `Liêm Trinh_X_single` | 72 |
| `Thiên Lương_X_single` | 72 |
| `Thiên Cơ_X_single` | 60 |
| `Thiên Đồng_X_single` | 60 |
| `Thái Âm_X_single` | 60 |
| `Phá Quân_X_single` | 36 |
| `Thất Sát_X_single` | 36 |
| `Tham Lang_X_single` | 24 |

> **Ghi chú khoa học:** Các cấu hình trên phản ánh **kinh nghiệm cổ nhân** trích từ *Trung Châu Tử Vi Đẩu Số Q2* (Vương Đình Chi) và *Nguyệt Đồ Số Mệnh*, chỉ dùng để đối chiếu xu hướng giao tiếp / cấu trúc lá số, không dùng để phán định nhân phẩm hay số phận hôn nhân.

## 3. Khuyến nghị sửa lỗi kế tiếp (ngoài phạm vi PR tài liệu này)

- **`phu_the_partner_traits.py:763`:** Kiểm tra rõ `len(chinh_tinh) == 1` đối với khóa `*_single` (hoặc đổi nhãn nếu chủ ý dùng làm đặc điểm chung từng sao đơn lẻ), lọc bỏ hiển thị `"trait": ""` cho `28` mục chỉ có `warning`, và bổ sung mô tả cho `Thái Dương@Tỵ` / `Vũ Khúc@Thìn` (nếu có trích nguồn rõ ràng).
- **Dọn chú thích nội bộ:** Bỏ cụm `"Iron Rule"` khỏi `docstring` của `dang_son_truc.py:16` và `feedback_store.py:6`.
