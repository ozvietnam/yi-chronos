# Báo cáo Đợt 8A: Kiểm Định Thực Nghiệm Tổng Hợp Sau Tết (`Đinh Mùi 2027`, `N = 120`)

- **Kịch bản tái lập:** [`scripts/tu_vi_lab/kiem_chung_dot_8_tong_hop.py`](../../scripts/tu_vi_lab/kiem_chung_dot_8_tong_hop.py) (`seed = 20270801`, `0-LLM`, `Zero-PII`).
- **Số liệu gốc:** [`so-lieu-dot-8.json`](so-lieu-dot-8.json) · **Kiểm thử:** [`tests/tu_vi_lab/test_kiem_chung_dot_8_tong_hop.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_8_tong_hop.py) (`1 passed in 0.49s`).

## 1. Độ phân hóa từ vựng `Jaccard` của Lưu Niên 12 tháng (`7.140` cặp hồ sơ)

| Năm âm lịch | `n_profiles` | `n_pairs` | `mean_jaccard` | `min` | `max` |
|---|---:|---:|---:|---:|---:|
| **Đinh Mùi 2027** (12 tháng thường) | `120` | `7.140` | **`0,0691`** | `0,0` | `1,0` |
| **Ất Tỵ 2025** (nhuận tháng 6) | `120` | `7.140` | **`0,0689`** | `0,0` | `1,0` |

- Trung bình cả hai năm đều **thấp hơn xa ngưỡng `0,15`** (chống văn mẫu *Barnum*).
- Trường hợp hiếm đạt `max = 1,0` (`2/7.140` cặp ở `seed = 20270801`) xảy ra khi hai hồ sơ ngẫu nhiên trùng `(tháng âm, giờ)` **và** cặp `(ngày âm, Cục)` ánh xạ vào cùng vị trí sao `Tử Vi`, nên toàn bộ `14` chính tinh trùng nhau.

## 2. Chu kỳ *Meton* `19` năm (`2014–2032`)
- Đúng **`7` năm có tháng nhuận âm lịch**: `2014 (9)`, `2017 (6)`, `2020 (4)`, `2023 (2)`, `2025 (6)`, `2028 (5)`, `2031 (3)`.
- Mùng 1 Tết `Đinh Mùi 2027`: **`2027-02-06`**.

## 3. Đối xứng `Hợp Tuổi` (`3.600` Hoa Giáp) & Độ sáng `TT_161`
- `asymmetry_violations = 0 / 3.600`; `chi_144`: `trung_tinh 72 (50,00%)`, `tam_hop 24 (16,67%)`, `dong_chi/luc_hop/luc_xung/luc_hai 12 (8,33% mỗi loại)`.
- `hoa_giap_3600`: `can_bang_trung_tinh 1.950 (54,17%)`, `tuong_tro_cao 1.160 (32,22%)`, `can_giao_tiep_kheo 490 (13,61%)`.
- Ma trận `TT_161`: `tan_bien ↔ toan_thu_zh = 54/161 (33,54%)`, `tan_bien ↔ trung_chau = 61/168 (36,31%)`, `toan_thu_zh ↔ trung_chau = 102/161 (63,35%)`.
