# Đợt 1 — Tết Đinh Mùi 2027: Xuất Hành · Khai Trương · Mở Hàng · Gieo Quẻ Đầu Xuân

- **Nhánh:** `agy/tet-2027-gieo-que-xuat-hanh-dot1` (nền `origin/main @ 4dbc331fc`)
- **Mô-đun:** [`engine/phong_thuy/tet_xuat_hanh.py`](../../engine/phong_thuy/tet_xuat_hanh.py) · **Kiểm thử:** [`tests/test_tet_xuat_hanh.py`](../../tests/test_tet_xuat_hanh.py)
- **Nguồn `PUBLIC-DOMAIN`:** *Hiệp Kỷ Biện Phương Thư* & *Ngọc Hạp Ký* (`trach_nhat.py`), *Mai Hoa Dịch Số* (`engine/yi_wiki/cast.py`), *Bát Trạch Minh Cảnh* & *Lạc Thư Phi Tinh* (`engine/phong_thuy/`). **0-LLM · Zero-PII · `ADR-0002` / `ADR-0040`.**

## 1. Ngày Đẹp Mùa Tết Đinh Mùi 2027 (`2027-02-06` → `2027-02-20`)

Tỷ lệ nền tháng Giêng (`n = 30`, Wilson 95%): **19/30 = 63,33%** `[45,51% – 78,13%]` ngày sạch cờ kỵ dân gian (`Tam Nương`, `Nguyệt Kỵ`, `Nguyệt Phá`, `Dương Công Kỵ Nhật`).

| Mục đích | Top ngày tham khảo | Âm lịch | Can Chi | Trực / Hoàng Hắc | Hướng ưu tiên | Giờ Hoàng Đạo đầu | Điểm |
|---|---|---|---|---|---|---|---|
| Xuất hành | `2027-02-06` | `01/01` | Bính Thìn | Mãn / Kim Quỹ | Tây Nam (Hỷ Thần) | `03:00–04:59` | 3 |
| Xuất hành | `2027-02-14` | `09/01` | Giáp Tý | Khai / Thanh Long | Đông Bắc (Hỷ Thần) | `23:00–00:59` | 3 |
| Khai trương | `2027-02-06` | `01/01` | Bính Thìn | Mãn / Kim Quỹ | Chính Đông (Tài Thần) | `03:00–04:59` | 3 |
| Khai trương | `2027-02-14` | `09/01` | Giáp Tý | Khai / Thanh Long | Đông Nam (Tài Thần) | `23:00–00:59` | 3 |
| Khai trương | `2027-02-20` | `15/01` | Canh Ngọ | Định / Bạch Hổ | Tây Nam (Tài Thần) | `23:00–00:59` | 3 |
| Mở hàng | `2027-02-06` | `01/01` | Bính Thìn | Mãn / Kim Quỹ | Chính Đông (Tài Thần) | `03:00–04:59` | 3 |
| Mở hàng | `2027-02-14` | `09/01` | Giáp Tý | Khai / Thanh Long | Đông Nam (Tài Thần) | `23:00–00:59` | 3 |
| Mở hàng (hạng 3) | `2027-02-07` | `02/01` | Đinh Tỵ | Bình / Thiên Đức | Chính Đông (Tài Thần) | `01:00–02:59` | 2 |

> Lưu ý `ADR-0002`: mọi canh giờ Hoàng Đạo luôn đúng **6/12 = 50%**. Ngày `2027-02-08` (`03/01`) rơi vào `Tam Nương` nên tự xếp sau các ngày sạch cờ kỵ.

## 2. Gieo Quẻ Đầu Xuân (*Mai Hoa* — Mùng 1, Giờ Thìn)
- **Chính quái:** `Đoài / Cấn` (động hào `3`) → **Hỗ quái:** `Càn / Tốn` → **Biến quái:** `Đoài / Khôn`.
- **Quan hệ Thể–Dụng:** **`DUNG_SINH_THE`** (`Cấn` Thổ sinh `Đoài` Kim) — cả quẻ chính lẫn quẻ biến đều thuận lực hỗ trợ.
- **Đọc đúng tinh thần:** khung tự soi kế hoạch đầu năm, **không phải lời tiên tri chắc chắn**.

## 3. Phong Thủy Năm Đinh Mùi 2027 (Vận 9)
- **Trung cung năm:** sao `9` · **Trung cung tháng Giêng:** sao `5`.
- **Thái Tuế:** cung `2` (Tây Nam — `Mùi`) · **Tuế Phá:** cung `8` (Đông Bắc — `Sửu`) · **Tam Sát:** cung `7` (Tây).
- **Hướng ngày Mùng 1 (`Bính Thìn`):** Hỷ Thần `Tây Nam` (*Hiệp Kỷ*), Tài Thần `Chính Đông` (dị bản *Lịch Vạn Sự* Việt Nam). *Lưu ý:* `Hạc Thần` an theo chu kỳ 60 Hoa Giáp nên không gộp vào bảng 10 Thiên Can.
