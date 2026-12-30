# Báo cáo Đợt 1 Đón Tết: Lưu Niên & Vận 12 Tháng Âm Lịch (Trích nguồn · Tháng nhuận · Chống Barnum)

- **Mô-đun:** [`engine/tu_vi/luu_nien_12_thang.py`](../../engine/tu_vi/luu_nien_12_thang.py) (`0-LLM`, `Zero-PII`).
- **Kiểm thử:** [`tests/test_tu_vi_luu_nien_12_thang.py`](../../tests/test_tu_vi_luu_nien_12_thang.py) (`4 passed in 0.14s`).

## 1. Kiểm định chống Barnum (Độ trùng lặp `Jaccard` trên `24` hồ sơ · `276` cặp)

| Năm âm lịch | `n_profiles` | `n_pairs` | `mean_jaccard` *(độ trùng trung bình)* | `min_jaccard` | `max_jaccard` |
|---|---:|---:|---:|---:|---:|
| **Đinh Mùi `2027`** (mùng 1 Tết: `2027-02-06`, `0` tháng nhuận) | `24` | `276` | **`0,0586` (`5,86%`)** | `0,0000` | `0,9024` |
| **Ất Tỵ `2025`** (nhuận tháng `6`, song phương án trước/sau) | `24` | `276` | **`0,0621` (`6,21%`)** | `0,0000` | `0,8571` |

- Trùng lặp trung bình chỉ **`5,86%–6,21%`** (so với bẫy Dual-Barnum `95,92%` ghi nhận ở báo cáo `05`!). Cặp gần trùng hiếm hoi là hệ quả toán học khi hai lá số ngẫu nhiên trùng bất biến `(menh + lunar_m − 1 − hour) mod 12` kèm trùng Cục và vị trí sao chính.

## 2. Xử lý tháng nhuận & đa phái Tứ Hóa

- **Năm không nhuận (`Đinh Mùi 2027`):** `co_thang_nhuan = False`, tháng Giêng đúng `Nhâm Dần` (Ngũ Hổ Độn can Đinh), đủ `12` tháng.
- **Năm có nhuận (`Ất Tỵ 2025`):** `thang_nhuan = 6`, xuất song song hai phương án gắn tháng `6` / tháng `7` theo cổ pháp *Tử Vi Đẩu Số Đằng Sơn* (Tập 1, Chương 2).
- **Chọn phái Tứ Hóa (`tu_hoa_phai`):** Năm `Mậu Thân 2028` tách minh bạch Hóa Khoa mặc định (`Hữu Bật`) và Trung Châu (`Thái Dương`).

## 3. Tỷ lệ nền & Ranh giới nhận thức (`ADR-0002`)

- **Tỷ lệ nền toán học:** mỗi cung chức đón Lưu Nguyệt đúng **`1/12 = 8,33%`/tháng**; `4` Tứ Hóa tháng rọi tối đa **`4/12 = 33,33%`** cung.
- **Giọng văn tôn trọng cổ nhân:** trích rõ `4` nguồn (*Toàn Thư*, *Tân Biên*, *Trung Châu*, *Đằng Sơn*); đọc như lịch nhắc chú ý chủ động — không phán định số phận.
