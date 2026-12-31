# Chuyên khảo 77 — Hoàn tất 100% mô-đun gốc `engine/tu_vi/*.py`: `chinh_tinh.py`, `toan_thu_q1.py`, `toan_thu_q3_sau.py`, `tan_bien.py` & `_data_path.py`

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-180-5-mo-dun-goc-cuoi.json`](so-lieu-dot-180-5-mo-dun-goc-cuoi.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_180.py`](../../scripts/tu_vi_lab/kiem_chung_dot_180.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_180.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_180.py).
> Lưu ý: kết quả thuần kiểm toán chỉ-đọc mã nguồn và kho dữ liệu JSON đóng gói; không sửa dữ liệu gốc sách cổ, không dùng dữ liệu đời tư hay mô hình ngôn ngữ lớn. Khép lại **100%** các mô-đun gốc không bị khóa của `engine/tu_vi/*.py` (`78/80` tệp; `2` tệp giữ nguyên chỉ-đọc ngoài phạm vi sửa là `psychological_safety.py` và `report_pdf.py`).

## 1. Tóm tắt 5 phát hiện cốt lõi

1. **`engine/tu_vi/chinh_tinh.py` (`14` chính tinh):**
   - Phân bố âm–dương: **`âm: 8`**, **`dương: 6`**; `0/14` sao thiếu `dac_dia`, nhưng **`12/14` sao để trống `lac_dia`** (chỉ `Thái Dương` và `Thái Âm` có dữ liệu `lac_dia`).
   - Ngũ hành: `thủy: 4`, `thổ: 3`, `hỏa: 2`, `mộc: 1`, `kim: 1`, `mộc / thủy: 1`, `thủy / thổ: 1`, `kim / hỏa: 1`.
   - Còn import `pathlib.Path` không dùng (`uses_path_name = 0`).

2. **`engine/tu_vi/toan_thu_q1.py` (`289` mục `y`, `4` `khong_the_co`):**
   - Phủ đủ `12/12` cung, nhưng **`menh` chiếm `181/289` (`62,63%`)**, các cung còn lại từ `5` (`no_boc`) đến `18` (`quan_loc`).
   - **`289/289` (`100%`)** có `trich` nguyên văn; **`200/289` (`69,20%`)** có liên kết chéo `dong`; **`0`** cụm tự hại theo bộ lọc regex kiểm toán.
   - Còn import `pathlib.Path` không dùng và token `ADR-0038` trong docstring.

3. **`engine/tu_vi/toan_thu_q3_sau.py` (`60` `the`, `100` `nam`):**
   - `100` dòng `nam` phủ đủ `12/12` địa chi, trong đó **`75/100`** gắn điều kiện thiên can (`can`).
   - **`0`** cụm tự hại trên cả `the` và `nam`.
   - Tự viết lặp logic chọn `embedded_data/tu_vi/` → `data/tu_vi/` thay vì dùng chung `_data_path.resolve_tu_vi_data()`; còn `ADR-0030` trong docstring.

4. **`engine/tu_vi/tan_bien.py` (`767` mục `y`, `11` cung ngoài Mệnh):**
   - Không có `menh` (`has_menh = false`); phân bố từ `18` (`no_boc`) đến `120` (`phu_mau`).
   - **`0`** mục chứa chuỗi `"tuần"`/`"triệt"` trực tiếp trong trường `khi` (đúng nguyên trạng dữ liệu chỉ-đọc, không chỉnh sửa `tan_bien_cung.json`), **`0`** cụm tự hại theo regex kiểm toán.
   - Còn import `pathlib.Path` không dùng và token `ADR-0030` trong docstring.

5. **`engine/tu_vi/_data_path.py` (bộ giải đường dẫn dùng chung):**
   - Trả `2` ứng viên theo đúng thứ tự: ưu tiên **`embedded_data`** (đóng gói cùng ảnh ứng dụng), rơi về **`data`** (máy phát triển / kiểm thử).

## 2. Phân bố cung của `toan_thu_q1.json` (`289`) vs `tan_bien_cung.json` (`767`)

| Cung | `Toàn Thư Q1` (`y`) | `Tân Biên` (`y`) |
| --- | ---: | ---: |
| `menh` | 181 | — |
| `phu_mau` | 9 | 120 |
| `phuc_duc` | 9 | 93 |
| `thien_di` | 10 | 90 |
| `phu_the` | 10 | 80 |
| `dien_trach` | 12 | 78 |
| `quan_loc` | 18 | 72 |
| `tu_tuc` | 8 | 64 |
| `tai_bach` | 12 | 60 |
| `huynh_de` | 7 | 56 |
| `tat_ach` | 8 | 36 |
| `no_boc` | 5 | 18 |
| **Tổng** | **289** | **767** |

> **Ghi chú khoa học:** Chuyên khảo này chỉ đo độ phủ, tính nguyên vẹn trích dẫn và vệ sinh mã; không sửa bất kỳ câu trích sách cổ nào trong `data/tu_vi/*.json`.

## 3. Khuyến nghị vệ sinh mã nhỏ (ngoài phạm vi PR tài liệu này)

- Gỡ `from pathlib import Path` thừa ở `chinh_tinh.py`, `toan_thu_q1.py`, `tan_bien.py`.
- Chuyển `toan_thu_q3_sau.py` sang dùng chung `resolve_tu_vi_data("toan_thu_q3_sau.json")`.
