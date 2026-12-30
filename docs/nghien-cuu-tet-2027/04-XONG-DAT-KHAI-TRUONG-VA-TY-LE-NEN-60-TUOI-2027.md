# Đợt 9–11 — Xông Đất, Khai Trương, Mở Hàng Tết Đinh Mùi 2027 & Tỷ Lệ Nền Chống Barnum

- **Mã nguồn:** [`engine/phong_thuy/xong_dat.py`](../../engine/phong_thuy/xong_dat.py) · **Kiểm thử:** [`tests/test_xong_dat.py`](../../tests/test_xong_dat.py) (`0-LLM`, `Zero-PII`, `PUBLIC-DOMAIN`, `TIER_C_HERITAGE_CONSENSUS`).

## 1. Đợt 9 — Xông Đất / Mở Hàng: Tỷ Lệ Nền Trên Toàn Bộ `60 × 60 = 3.600` Cặp Hoa Giáp (`2027 Đinh Mùi`)

Quét trọn `60` tuổi chủ nhà × `60` tuổi khách (`1964–2023`, mỗi trụ xuất hiện đúng 1 lần):

| Dải đánh giá | Số cặp / `3.600` | Tỷ lệ (Wilson 95%) | Ý nghĩa thực chứng chống `Barnum` |
|---|---|---|---|
| **Không dính Lục Xung (`no_clash`)** | **`3.025 / 3.600`** | **`84,03%`** `[82,79% – 85,19%]` | Khớp giải tích `(55/60)² = 121/144 = 84,03%` |
| Ưu tiên cao (`uu_tien_cao`, tổng `>= 5`) | `548 / 3.600` | **`15,22%`** `[14,09% – 16,43%]` | Tương đối chọn lọc (~1/7 cặp) |
| Khả hòa (`kha_hoa`, tổng `1..4`) | `1.417 / 3.600` | **`39,36%`** `[37,78% – 40,97%]` | Rất phổ biến (~2/5 cặp) |
| Trung bình / lưu ý (`<= 0`, không xung) | `1.060 / 3.600` | **`29,44%`** `[27,98% – 30,95%]` | Gần 1/3 cặp |
| Nên tránh Lục Xung (`nen_tranh_xung`) | `575 / 3.600` | **`15,97%`** `[14,81% – 17,21%]` | Chủ yếu tuổi Sửu xung Thái Tuế Mùi + xung chủ nhà |

## 2. Đợt 10 — Top Ngày Đẹp Trọn Tháng Giêng Đinh Mùi 2027 (`days = 30`, `2027-02-06 → 2027-03-07`)

Nền chung tháng Giêng (`2027-02-06` → `2027-03-07`, `n = 30`): sạch cờ kỵ **`19/30 = 63,33%`** `[45,51% – 78,13%]`, Hoàng Đạo **`16/30 = 53,33%`** `[36,14% – 69,77%]`.

| Mục đích | Top 3 ngày trên trọn `30` ngày (`score`) |
|---|---|
| **Xuất hành** | **`2027-02-24`** (`19/01` Giáp Tuất · Thành · Tư Mệnh · Đông Bắc · điểm `5`) · `2027-02-06` (`01/01` Bính Thìn · Mãn · Kim Quỹ · Tây Nam · điểm `3`) · `2027-02-14` (`09/01` Giáp Tý · Khai · Thanh Long · Đông Bắc · điểm `3`) |
| **Khai trương** | **`2027-02-24`** (`19/01` Giáp Tuất · Thành · Tư Mệnh · Đông Nam · điểm `5`) · `2027-02-06` (`01/01` Bính Thìn · Mãn · Kim Quỹ · Chính Đông · điểm `3`) · `2027-02-14` (`09/01` Giáp Tý · Khai · Thanh Long · Đông Nam · điểm `3`) |
| **Mở hàng** | **`2027-02-24`** (`19/01` Giáp Tuất · Thành · Tư Mệnh · Đông Nam · điểm `5`) · `2027-02-06` (`01/01` Bính Thìn · Mãn · Kim Quỹ · Chính Đông · điểm `3`) · `2027-02-14` (`09/01` Giáp Tý · Khai · Thanh Long · Đông Nam · điểm `3`) |

> *Phạm vi chưa xét ở bản đầu:* chưa chấm `Tam Hình` (`Sửu–Mùi–Tuất`), `Tự Hình`, hoặc trọng số riêng cho `Thiên Khắc Địa Xung`. *(Lưu ý: `2027-02-06` là ngày đẹp nhất trong 15 ngày đầu Tết; nếu mở rộng trọn tháng Giêng `30` ngày thì `2027-02-24` đứng #1 với điểm `5`.)*

## 3. Đợt 11 — Hạng Mục Nối Tiếp Tự Động
1. Nối `hac_than_for_date()` (từ PR `#247`) vào `tet_xuat_hanh.py` sau khi `#247` gộp `main` (lưu ý Mùng 1 Tết `2027-02-06` `Bính Thìn`: Tài Thần dị bản VN `Chính Đông` trùng phương Hạc Thần `震 / Chính Đông` — cần hiện song song 2 dòng để người đọc cân nhắc!).
2. Đồng bộ 4 mã thẻ `card-tet27-*` (từ `#242`) vào `base_rate_empirical.json` (`measure_monograph_base_rates.py`) sau khi chốt ổn định nhánh nền.
3. Gắn API + giao diện gọn cho `recommend_xong_dat_for_host()` sau khi PR này và `#249` gộp `main`.

> *Lưu ý nhận thức:* Toàn bộ gợi ý ở đây là quy ước văn hóa tham khảo (`TIER_C`), không phán định tốt/xấu tuyệt đối.
