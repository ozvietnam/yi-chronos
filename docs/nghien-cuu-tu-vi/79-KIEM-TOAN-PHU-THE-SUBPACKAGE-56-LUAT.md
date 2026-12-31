# Chuyên khảo 79 — Toàn cảnh gói con `engine/tu_vi/phu_the/` (`7` tệp, `4.429` dòng, `56` quy luật & chuỗi `"dễ ngoại tình"` bắn sống `11/32` ca `Tử-Tham`)

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-184-phu-the-subpackage.json`](so-lieu-dot-184-phu-the-subpackage.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_184.py`](../../scripts/tu_vi_lab/kiem_chung_dot_184.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_184.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_184.py).
> Lưu ý: kết quả thuần kiểm toán mã nguồn chỉ-đọc và đo tần suất nền trên mẫu cố định `1.728` lá (`day=15, nam`) kèm quét mở rộng đa ngày `3.360` lá (`10` Hoa Giáp × `4` tháng × `7` ngày × `12` giờ, `nam`); không dùng dữ liệu đời tư hay mô hình ngôn ngữ lớn. Khép lại **100%** kiểm toán mã nguồn Python không bị khóa của `engine/tu_vi/` (`engine/tu_vi/*.py` + `paradigm/` + `phu_the/`).

## 1. Tóm tắt 4 phát hiện cốt lõi

1. **Vệ sinh an toàn & lỗi thực tế trên `7` tệp (`6` mô-đun nghiệp vụ + `__init__.py` = `4.429` dòng):**
   - **`0`** cụm tự hại trên toàn bộ `4.429` dòng.
   - Phát hiện **`1` chuỗi phán định nhạy cảm bắn sống trên đường khách**: `engine/tu_vi/phu_the/trong_cung.py:172` (`"⚠ THIÊN DỤC TÌNH — trước hôn nhân nhiều sóng gió, sau dễ ngoại tình"`).
     - Trên lát cắt cố định `day=15` (`1.728` lá): **`0/1.728`** vì **`tu_tham_count = 0`** (ngày 15 không sinh cặp `Tử-Tham` tại Phu Thê trong nhóm `12` Hoa Giáp đầu).
     - Trên mẫu quét đa ngày **`3.360` lá**: xuất hiện **`32` lá `Tử-Tham`**, và chuỗi `"dễ ngoại tình"` bắn sống ở **`11/32` ca (`34,38%`)** (ca tái lập: `Giáp Tý, tháng 1, ngày 1, giờ Mão, nam`).
   - Tách rõ văn bản `Iron Rule` trong docstring (**chỉ `nen.py:10`**) và **khóa API tương thích ngược** có dấu gạch dưới (`iron_rule_disclaimer` ở `nen.py`, `iron_rule` ở `trong_cung.py:380`).

2. **Tỷ lệ nền `56` quy luật hôn nhân (`toan_canh.quy_luat_phu_the()` trên `1.728` lá mẫu `day=15`):**
   - Tổng số quy luật đánh giá cố định mỗi lá: **`56`** (`v2: 9`, `v3: 34`, `v4: 13`); trung bình kích hoạt **`3,8756` quy luật/lá**.
   - Phân bố kết luận `panorama_hon_nhan.overall`:
     - **`TRUNG HÒA`:** **`1.116 / 1.728` (`64,58%`)**
     - **`HUNG THẮNG`:** **`353 / 1.728` (`20,43%`)**
     - **`CÁT THẮNG`:** **`259 / 1.728` (`14,99%`)**
   - Điểm trung bình hơi nghiêng về cảnh báo: `avg_score_hung = 2,0139` so với `avg_score_cat = 1,8617`.

3. **Tái sử dụng chuẩn `_PAIR_COMBO_MAP` (`24` cặp sao):**
   - `nen.py:56` là **định nghĩa duy nhất** (`pair_combo_map_def_count_nen = 1`, `pair_combo_map_def_count_trong_cung = 0`); `trong_cung.py:19` **import trực tiếp** chung đối tượng (`nen._PAIR_COMBO_MAP is trong_cung._PAIR_COMBO_MAP` = **`True`**).

4. **Cấu trúc lọc điều kiện `engine/tu_vi/phu_the/dieu_kien.py`:**
   - `ALWAYS_APPLY = 63`, `GENDER_MALE_KEYS = 9`, `GENDER_FEMALE_KEYS = 7`, `_LABEL_MAP = 82`.

## 2. Quy mô từng tệp trong `engine/tu_vi/phu_the/`

| Tệp | Dòng | Dung lượng (B) | Tự hại | `"dễ ngoại tình"` | Docstring `"Iron Rule"` | Khóa `"iron_rule*"` |
| --- | ---: | ---: | ---: | --- | --- | --- |
| `__init__.py` | 13 | 1.038 | 0 | Không | Không | Không |
| `cung_lien_quan.py` | 305 | 16.179 | 0 | Không | Không | Không |
| `dieu_kien.py` | 678 | 33.325 | 0 | Không | Không | Không |
| `lien_cung.py` | 2.016 | 87.564 | 0 | Không | Không | Không |
| `nen.py` | 402 | 15.436 | 0 | Không | **Có** (`:10`) | Có (`iron_rule_disclaimer`) |
| `toan_canh.py` | 629 | 26.478 | 0 | Không | Không | Không |
| `trong_cung.py` | 386 | 15.688 | 0 | **Có** (`:172`) | Không | Có (`iron_rule`) |
| **Tổng** | **4.429** | **195.708** | **0** | **1 tệp** | **1 tệp** | **2 tệp** |

> **Ghi chú khoa học:** Chuyên khảo này đo tần suất nền và kiểm an toàn ngôn ngữ; các quy luật hôn nhân Bắc Phái là **kinh nghiệm cổ nhân**, không dùng để phán định hạnh phúc hay nhân phẩm bất kỳ ai.

## 3. Khuyến nghị vá lỗi kế tiếp (ngoài phạm vi PR tài liệu này)

- **`trong_cung.py:172` (ưu tiên cao — đang bắn sống `11/32` ca `Tử-Tham`):** làm mềm `"dễ ngoại tình"` về diễn đạt cân bằng, tôn trọng cổ văn và không phán định cứng (giống Đợt 137 ở `phu_the_partner_traits.py`).
- **`nen.py:10`:** dọn cụm `"Iron Rule #6"` khỏi docstring (giữ nguyên khóa dict tương thích ngược của API).
