# Chuyên khảo 74 — Kiểm toán `sua_cung.py`, `54` luật vận Trung Châu (`luat_van.py`) và từ điển `686` mục (`concept_dict.py`)

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-172-sua-cung-luat-van-concept-dict.json`](so-lieu-dot-172-sua-cung-luat-van-concept-dict.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_172.py`](../../scripts/tu_vi_lab/kiem_chung_dot_172.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_172.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_172.py).
> Lưu ý: kết quả thuần kiểm toán mã nguồn và mẫu tổ hợp hữu hạn (`12` Hoa Giáp đầu × `12` tháng, `day=15`, `giờ Mão`, `nam`, lưu niên `Giáp Tý` tại `mc=0` = `144` lá); không dùng dữ liệu đời tư hay mô hình ngôn ngữ lớn.

## 1. Tóm tắt 3 phát hiện cốt lõi

1. **`engine/tu_vi/sua_cung.py` (sửa gán cung lúc đọc cho *Tử Vi Hàm Số*):**
   - Bảng `sua_cung_ham_so.json` gồm **`7`** dòng `dong` (**`4`** đặt lại cung, **`3`** loại bỏ khỏi truy vấn) và **`13`** mục `y`. `ma_dong()` trả đủ **`7`** mã ID.
   - `sua_cung.py:6` còn lệnh `from pathlib import Path` chưa dùng (`F401`).

2. **`engine/tu_vi/luat_van.py` (`54` luật đại vận/lưu niên *Trung Châu quyển 2*):**
   - **`54/54`** mã `ma` duy nhất; phân theo tầng: `dai_van` = **`10`**, `luu_nien` = **`29`**, cả hai (`dai_van+luu_nien`) = **`15`**.
   - Phân loại an toàn: `52` luật thường (`""`), **`2`** luật `tang` (được `cho_khoi()` tách sang `cung_van_nang` ở dòng `:159`); **`3`** luật `hay_gap` (đẩy xuống cuối danh sách); **`0/54`** chứa từ khóa tự hại.
   - Kiểm chứng chéo **`5`** phái trong `tu_hoa_phai.py` với bảng `_hoa_theo_can()` (`luat_van.py:62`): **`0`** sao thiếu khóa ánh xạ.
   - Trên mẫu **`144`** lá (lưu niên *Giáp Tý* tại cung Tý `mc=0`): **`96/144` (`66,67%`)** lá khớp ít nhất `1` luật, **`12`** luật khác nhau kích hoạt (`top 5`: `50008`: `48`, `50044`: `36`, `50056`: `14`, `50009`: `12`, `50007`: `12`).
   - `luat_van.py:18` còn lệnh `from pathlib import Path` chưa dùng (`F401`).

3. **`engine/tu_vi/concept_dict.py` (`686` thuật ngữ thực tế so với chú thích `320`):**
   - Chú thích đầu tệp vẫn ghi `"320 thuật ngữ Tử Vi"`, nhưng `concepts_index.json` thực tế đã tăng lên **`686`** mục (`+114%`): `sao` = **`257`**, `bien_cach` = **`174`**, `the_loai` = **`159`**, `cung` = **`74`**, `hoa` = **`21`**, `cach_cuc` = **`1`**.
   - **`0/686`** mục chứa dấu vết nội bộ (`Iron Rule`, `paradigm`).
   - Chỉ **`1`** khóa khớp regex từ nhạy cảm là **`"Tự tử"`** — đã xác minh nguyên văn là thuật ngữ cổ lành tính: *"Con nuôi, thường là con nuôi để thay thế con ruột."*

## 2. Khuyến nghị dọn nhỏ (ngoài phạm vi PR tài liệu này)

- Cập nhật `docstring` `concept_dict.py` (`320` → `686` thuật ngữ) khi chạm tệp này.
- Dọn `from pathlib import Path` thừa ở `sua_cung.py:6` và `luat_van.py:18`.

> **Ghi chú khoa học:** Các luật `luat_van_han.json` là **kinh nghiệm cổ nhân** trích từ *Trung Châu Tử Vi Đẩu Số quyển 2*, trình bày tách bạch phần luật thường với phần `tang` để người đọc tự tham khảo, không dùng để phán định số phận.
