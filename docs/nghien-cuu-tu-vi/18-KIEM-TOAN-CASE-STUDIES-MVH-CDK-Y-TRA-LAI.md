# 18. Kiểm Toán Thực Chứng `case_studies.json`, `mieu_vuong_ham.py`, `cdk_cach_cuc_matcher.py` & `y_tra_lai_toan_thu.json` (Đợt 23)

- **Nguyên tắc:** 100% tái lập bằng Python (`scripts/tu_vi_lab/kiem_chung_dot_23_case_mvh_cdk.py`), không dùng mô hình ngôn ngữ (Zero-LLM), không dữ liệu đời tư (Zero-PII), chỉ đọc cơ sở dữ liệu ở chế độ chỉ-đọc (`?mode=ro`).
- **Tệp số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-23-case-mvh-cdk.json`.
- **Phạm vi:** Kiểm toán thực chứng thuần đọc (không sửa trực tiếp dữ liệu hoặc hàm lõi đang chạy trên `main` trong Đợt 23 — làm bằng chứng định lượng cho đợt sửa lỗi tiếp theo).

## 1. Bốn lỗi thật trong `case_studies.json` & `engine/tu_vi/case_matcher.py`

Quét **43.200 lá số** (`10` thiên can × `12` tháng × `30` ngày × `12` giờ, `gender=nam`; lưu ý hiện tại `case_matcher.py` và `mieu_vuong_ham.py` cho kết quả giống hệt giữa `nam` và `nữ`, nhưng `Tướng Quân` trong `bac_si_belt` sẽ đảo vị trí theo giới tính khi sửa ở Đợt 24):

| Mẫu lịch sử (`id`) | Khớp / Tổng | Tỷ lệ | Khớp sao trợ (`support_hit`) | Ghi chú kỹ thuật |
| --- | ---: | ---: | ---: | --- |
| `tu_phu_dan` | 360 / 43.200 | 0,83% | 360 (100,0%) | `Tả Phụ` lệch khóa với `Tả Phù` trong `cast_la_so`; quét sao trợ trên toàn 12 cung. |
| `tu_pha_thin_tuat` | 600 / 43.200 | 1,39% | 0 (0,0%) | Trên lưới 43.200 chỉ đồng cung tại {'Mùi': 312, 'Sửu': 288} (0 lần tại Thìn/Tuất; mẫu `Giáp Tý` 360 lá: {'Mùi': 30, 'Sửu': 30}). |
| `khong_tu_thien_di` | 7.200 / 43.200 | 16,67% | 7.200 (100,0%) | Không yêu cầu chính tinh → cứ Mệnh Tý/Ngọ (1/6 dân số!) là khớp + 100% có sao trợ. |
| `tu_lo_dung_manh` | 3.600 / 43.200 | 8,33% | 0 (0,0%) | `Tướng Quân` nằm ở `bac_si_belt`, trong khi `supporting_stars_any` (dòng 118) chỉ đọc `chinh_tinh | phu_tinh` → `support_hit = 0`! |

### Kiểm chứng 2 lá số cổ điển ghi trong `case_studies.json`
- **Khổng Tử (`Canh Tuất 11/01 Tý nam`):** Tệp ghi `Thổ ngũ cục (5)`, nhưng `cast_la_so` tính ra **`Hỏa Lục Cục (6)`**, Mệnh `Tý`, Thân `Tý`, Thiên Di `Ngọ`. Cần kiểm lại bản ảnh Q4 gốc xem lệch Nạp Âm hay lệch chi cung Mệnh.
- **Tử Lộ (`Quý Sửu 9/09 Dần nam`):** Tệp ghi `Mộc nhị cục (2 — bất khả thi trong Tử Vi)`, nhưng hệ Ngũ Cục Tử Vi chỉ có `Thủy 2, Mộc 3, Kim 4, Thổ 5, Hỏa 6` (**không tồn tại Mộc nhị cục**). `cast_la_so` tính đúng **`Mộc Tam Cục (3)`**, Mệnh `Thân`, `Liêm Trinh` (`vượng` theo Tân Biên mặc định; là `miếu` theo Toàn Thư & Trung Châu) tại `Thân` **và `Tướng Quân` tại `Thân`** (`bac_si_belt`; lưu ý với `gender=nữ` thì vòng Bác Sĩ đảo chiều khiến `Tướng Quân` dời cung). Tức đồng cung thật ở `nam`, nhưng `case_matcher.py` dòng 118 bỏ sót vì chỉ đọc `chinh_tinh | phu_tinh` (riêng `_stars_at_palace()` dòng 42 đọc `chinh/phu/sat`).
- **Lệch tên sao trong `case_matcher.py`:** {"tu_phu_dan": {"missing_required_in_chinh_phu_sat": [], "missing_supporting_in_chinh_phu_sat": ["Tả Phụ"], "in_bac_si_belt": []}, "tu_lo_dung_manh": {"missing_required_in_chinh_phu_sat": [], "missing_supporting_in_chinh_phu_sat": ["Tướng Quân"], "in_bac_si_belt": ["Tướng Quân"]}}.
- **Sót câu chữ xưng hô cá nhân trong JSON dữ liệu:** ['em từng nghi', 'Em không claim'].

## 2. Lệch dương tính hệ thống (Positive Skew) trong `mieu_vuong_ham.py` & `palace_weights.json`

Tổng điểm thô `chart_strength().total_score` của 14 chính tinh **chỉ phụ thuộc duy nhất vào vị trí cung của `Tử Vi` (`12` trạng thái trên toàn không gian `518.400` lá số)**:

| Cung của `Tử Vi` | Điểm thô 14 chính tinh | Số sao Hãm |
| --- | ---: | ---: |
| Tý | -3 | 9 |
| Sửu | +12 | 5 |
| Dần | +25 | 4 |
| Mão | -4 | 8 |
| Thìn | +36 | 1 |
| Tỵ | +31 | 3 |
| Ngọ | +21 | 5 |
| Mùi | +23 | 3 |
| Thân | +45 | 0 |
| Dậu | +12 | 5 |
| Tuất | +36 | 1 |
| Hợi | +12 | 6 |

- **Trung bình 12 vị trí `Tử Vi`:** **`+20,50`** (trung bình có trọng số mật độ trên `43.200` lá số là **`+21,39`**; điểm có trọng số cung trung bình **`+23,48`**). Miền giá trị tuyệt đối `[-4, 45]`; điểm có trọng số cung `[-11,76, 53,38]`.
- **Phân phối 5 nhãn `verdict` trên `43.200` lá số:**
  - `rất yếu`: **0** (`0,00%`)
  - `yếu`: **6.336** (`14,67%`)
  - `bình`: **9.216** (`21,33%`)
  - `vượng`: **12.672** (`29,33%`)
  - `rất vượng`: **14.976** (`34,67%`)
- **Kết luận thực chứng (bẫy nịnh lá số / positive skew):** Hai nhãn **`vượng` + `rất vượng` chiếm `64,00%`**, trong khi nhãn **`rất yếu` (`total < -15`) có tỷ lệ `0,00%` — bất khả thi về mặt toán học** (tối thiểu thực tế là `-4`).
- **Sai lệch `palace_weights.json`:** ghi chú nói `"7 tiers"` nhưng thực tế chỉ có **`6` khóa** (phủ đủ `12` cung). Quy tắc đặc biệt `Tật Ách/Thiên Di` khi `miếu` nhân `× 1,3` thực chất biến `0,7 → 0,91` (vẫn **`< 1,0`**, chưa vượt mức trung tính!).

## 3. Quét vét cạn 6 cách cục *Chiếu Đởm Kinh* (`cdk_cach_cuc_matcher.py`)

Đã xác minh `gender` **không đổi sao trên toàn bộ `8.640` cấu hình** (`gender_diffs_across_all_8640 = 0`), `year_branch` **có đổi sao** (`True`), không có `than_branch` riêng (`False`). Quét vét cạn **`8.640` cấu hình** (`60` Hoa Giáp × `12` tháng × `12` giờ):

| Cách cục (`id`) | Khớp / 8.640 | Tỷ lệ |
| --- | ---: | ---: |
| `than_nich_giang_ho` | 1.030 / 8.640 | 11,92% |
| `tu_dau_la_vong` | 2.880 / 8.640 | 33,33% |
| `than_nhap_ban_dan` | 720 / 8.640 | 8,33% |
| `ma_chuc_vi_menh` | 720 / 8.640 | 8,33% |
| `menh_toa_phu_mon` | 10 / 8.640 | 0,12% |
| `xa_nhap_long_cung` | 60 / 8.640 | 0,69% |
- **`xa_nhap_long_cung` (`Mão giờ + Mão cung`):** chỉ xảy ra tại cặp `(tháng, giờ) = [[1, 'Mão']]` (`60/8.640 = 0,69%`), khớp toán học.
- **Đối soát tên sao `NAME_MAP` (`19` sao xuất ra):** khóa dư không dùng `['Hồng']`; thiếu ánh xạ `[]`; thiếu trong *Nhập Cốt* `[]`.

## 4. `rectification_rules.json`, `10_buoc_luan.json` & `y_tra_lai_toan_thu.json`

- **Ánh xạ giờ sinh `rectification_rules.json`:** `method_1_daily_activity` song ánh `12/12` (`True`); `method_2_infant_skull` song ánh `12/12` (`True`).
- **Lệch chữ Hán–Việt trong `rectification_rules.json`:** Tỵ: câu Hán ghi 烛中巳 (lệch OCR với 隅中), bảng ánh xạ tự sửa thành 中巳/隅中.; Hợi: câu Hán ghi 睡烛亥, bảng ánh xạ ghi 睡时.; Thân: phiên âm ghi 'bộ thời' (bô thời 晡时)..
- **Độ phủ nạp tệp trong `engine/` và `api/`:** `{'rectification_rules.json': [], '10_buoc_luan.json': [], 'y_tra_lai_toan_thu.json': []}` (tệp JSON gốc lưu đối chiếu — phần định giờ sinh thực tế đã cài thẳng trong `engine/gio_sinh/tim_gio.py`, không nạp tệp JSON này lúc chạy).
- **`y_tra_lai_toan_thu.json` (`555` mục):** đối chiếu chỉ-đọc `wiki.sqlite3` đạt **`555/555` khớp tuyệt đối SHA-1 (10 hex đầu)**; phân bổ quyển `{'Q1': 7, 'Q3': 548}`; lý do lọc cũ `{'chunk_rong_bia_100pct': 555}`.

## 5. Đề xuất sửa lỗi định lượng cho Đợt 24

1. Vá `engine/tu_vi/case_matcher.py` và `data/tu_vi/case_studies.json`: sửa `Tả Phụ → Tả Phù`, bổ sung tra `bac_si_belt` cho `Tướng Quân` (lưu ý `gender` đảo chiều vòng Bác Sĩ!), giới hạn `supporting_stars_any` vào Mệnh/tam hợp, sửa `Mộc nhị cục → Mộc tam cục`, tách rõ `Tử Phá` chỉ đồng cung ở `Sửu/Mùi` (đối cung tại `Thìn/Tuất`), ghi chú lại Nạp Âm `Khổng Tử`, và xóa chữ xưng hô `em`.
2. Ghi rõ giới hạn phân phối trong `mieu_vuong_ham.py` / `palace_weights.json`: sửa `"7 tiers" → "6 tầng"` và nêu minh bạch ngưỡng `"rất yếu" (< -15)` không thể chạm tới trên thang điểm gốc `[-4, +45]`.
