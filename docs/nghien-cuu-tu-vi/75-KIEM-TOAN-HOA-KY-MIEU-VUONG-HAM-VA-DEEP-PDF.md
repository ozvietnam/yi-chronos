# Chuyên khảo 75 — Lệch nguồn trích dẫn `44/168` ô trong `hoa_ky.py`, ma trận `3` bảng độ sáng (`mieu_vuong_ham.py`) và thoát XSS `deep_reading_pdf.py`

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-174-hoa-ky-mieu-vuong-ham-deep-pdf.json`](so-lieu-dot-174-hoa-ky-mieu-vuong-ham-deep-pdf.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_174.py`](../../scripts/tu_vi_lab/kiem_chung_dot_174.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_174.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_174.py).
> Lưu ý: kết quả thuần đối chiếu toán học giữa `3` bảng sách đã số hóa (`Tân Biên`, `Toàn Thư`, `Trung Châu`) và kiểm thử hộp trắng XSS; không dùng dữ liệu đời tư hay mô hình ngôn ngữ lớn.

## 1. Tóm tắt 3 phát hiện cốt lõi

1. **Lệch nguồn trích dẫn `44/168` ô (`26,19%`) ở `engine/tu_vi/hoa_ky.py`:**
   - Cả `o_la_goc()` (`:33`) lẫn `o_van_han()` (`:44`) đều trích dẫn trực tiếp **`«Toàn Thư» quyển 2, tr. 124`**, nhưng hàm nội bộ `_muc(sao, chi)` (`:15`) lại gọi **`mieu_vuong_ham.level_at()`** (tức bảng mặc định **`Tân Biên`**, không phải `Toàn Thư`).
   - Trên **`168`** ô (`14` chính tinh × `12` cung) của điều kiện **`o_van_han()`** (*kỵ tinh nhập miếu phản vi giai*):
     - Cả *Tân Biên* lẫn *Toàn Thư* cùng ghi `miếu`: **`22`** ô.
     - **Chỉ *Tân Biên* ghi `miếu` (bắn thông điệp dẫn *Toàn Thư* nhưng *Toàn Thư* không ghi `miếu`):** **`18`** ô (gồm `2` ô *Toàn Thư* để trống: `Thái Dương@Tỵ`, `Thất Sát@Tý`).
     - **Chỉ *Toàn Thư* ghi `miếu` (bỏ im lặng dù *Toàn Thư* ghi `miếu`):** **`26`** ô — nổi bật nhất là **`Thất Sát@Tuất`**, nơi *Toàn Thư* ghi **`miếu`** còn *Tân Biên* ghi **`hãm`** (đảo cực hoàn toàn).
     - Tổng cộng: **`44/168` (`26,19%`)** ô lệch giữa lời trích dẫn *Toàn Thư* và bảng độ sáng thực tra.
   - Ở **`o_la_goc()`**, có **`4`** ô lệch điều kiện `hãm` giữa *Tân Biên* và *Toàn Thư*: `Thái Dương@Thân` (*Tân Biên* `hãm` ≠ *Toàn Thư* `đắc`), `Thái Dương@Dậu` (`hãm` ≠ `bình`), `Thái Dương@Tuất` (`hãm` ≠ `bất đắc`), `Thái Âm@Ngọ` (`hãm` ≠ `bất đắc`). Riêng `Liêm Trinh@Hợi` đồng thuận cả `3` sách đều là `hãm`.

2. **Ma trận `3` bảng độ sáng và độ phủ trọng số cung ở `engine/tu_vi/mieu_vuong_ham.py`:**
   - Bảng mặc định trùng tuyệt đối **`Tân Biên`** (`168/168`, `0` lệch, `0` đảo sáng–tối).
   - So với **`Toàn Thư`**: giống **`54/161` (`33,54%`)**, khác **`107`**, trống **`7`**, đảo hẳn sáng ↔ tối **`14`** ô (`hai_sach_giong_nhau() == (54, 161)`).
   - So với **`Trung Châu`**: giống **`61/168` (`36,31%`)**, khác **`107`**, trống **`0`**, đảo hẳn sáng ↔ tối **`11`** ô.
   - `palace_weights.json` gồm **`6`** bậc phủ đủ **`12/12`** cung (`0` cung sót). Nhánh chạy thử CLI (`mieu_vuong_ham.py:176`) còn chuỗi `"=== Founder chart strength ==="`.

3. **An toàn thoát HTML/XSS tốt ở `engine/tu_vi/deep_reading_pdf.py`:**
   - Đầy đủ **`25`** nhãn `_LABELS`. Kiểm thử chèn `<script>alert(1)</script>` vào `person_name`, `<b>"x"</b>` vào `birth_info`, và `**<img src=x onerror=alert(1)>**` vào nội dung chương xác nhận `_esc()` / `_bold_safe()` thoát 100% ký tự đặc biệt (`<script>` và `<img ` bị vô hiệu hóa, `<strong>&lt;img ...&gt;</strong>` kết xuất an toàn).
   - Chỉ còn ghi chú nội bộ `"Iron Rules #7/#9"` ở `deep_reading_pdf.py:3`.

## 2. Bảng `4` ô lệch nhãn `hãm` của `hoa_ky.o_la_goc()` (`Tân Biên` vs `Toàn Thư`)

| Sao | Cung | Bảng mặc định (`Tân Biên`) | Nguồn được trích (`Toàn Thư`) |
| --- | --- | --- | --- |
| Thái Dương | Thân | `hãm` | `đắc` |
| Thái Dương | Dậu | `hãm` | `bình` |
| Thái Dương | Tuất | `hãm` | `bất đắc` |
| Thái Âm | Ngọ | `hãm` | `bất đắc` |

> **Ghi chú khoa học:** Việc các sách cổ ghi khác nhau về miếu–vượng–hãm phản ánh **dị bản truyền thừa giữa các trường phái** (kinh nghiệm cổ nhân qua từng thời kỳ), không phải sai sót của người đọc — nhưng khi một hàm trích đích danh *Toàn Thư*, tra đúng bảng *Toàn Thư* (hoặc ghi rõ đang ghép với bảng *Tân Biên*) giúp minh bạch tuyệt đối nguồn dẫn.

## 3. Khuyến nghị sửa lỗi kế tiếp (ngoài phạm vi PR tài liệu này)

- **`hoa_ky.py:15`:** Cho `_muc(sao, chi, sach="toan_thu")` tra đúng bảng **`toan_thu`** (khớp trích dẫn *«Toàn Thư» quyển 2, tr. 124*), hoặc ghi chú minh bạch nguồn bảng độ sáng đang dùng khi ghép *Tân Biên*.
- **Dọn chữ nội bộ:** Bỏ `"Iron Rules #7/#9"` ở `deep_reading_pdf.py:3` và `"Founder chart strength"` ở `mieu_vuong_ham.py:176`.
