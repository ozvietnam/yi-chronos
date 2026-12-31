# Chuyên khảo 76 — Độ sáng lệch `63/168` ô & lọt `co_nang()` ở `cau_sach.py`, `19` sao ở `chieu_dom_kinh_an_sao.py`, phủ `94,73%` của `cach_cuc_sach.py` và bất đối xứng `early_zi` ở `from_birth.py`

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-178-cau-sach-cdk-cach-cuc-from-birth.json`](so-lieu-dot-178-cau-sach-cdk-cach-cuc-from-birth.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_178.py`](../../scripts/tu_vi_lab/kiem_chung_dot_178.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_178.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_178.py).
> Lưu ý: kết quả thuần kiểm toán mã nguồn và đại số tổ hợp hữu hạn (`168` ô sao–chi, `1.728` tổ hợp năm/tháng/giờ cho Chiếu Đởm Kinh và mẫu cố định `12` Hoa Giáp đầu × `12` tháng × `12` giờ, `day=15`, `nam` cho Cách Cục); không dùng dữ liệu đời tư hay mô hình ngôn ngữ lớn.

## 1. Tóm tắt 4 phát hiện cốt lõi

1. **`engine/tu_vi/cau_sach.py` — lệch `63/168` (`37,50%`) nhóm độ sáng & lọt chuỗi che dấu kép ở `co_nang()`:**
   - Bộ khung gồm `3` câu cố định (`mo`, `canh`, `ket` — trích *Tử Vi Đẩu Số Toàn Thư, quyển 1*) và `2` bố cục `BO_CUC`: `phe_menh` (`10` suất câu), `phe_menh_sau` (`18` suất câu).
   - Hàm `_trai_do_sang()` gọi `mieu_vuong_ham.level_at()` (**bảng *Tân Biên***) trong khi phần trích dẫn là ***Toàn Thư***. Khi quy về `3` nhóm (*sáng* = miếu/vượng/đắc, *hãm hoặc bất đắc*, *bình/khác* — tách riêng `6` ô `"bất đắc"` để không đếm nhầm chữ con `"đắc"`), hai bảng lệch **`63/168` ô (`37,50%`)**, gồm **`14` ca đảo ngược trực tiếp `sáng ↔ hãm/bất đắc`** (nổi bật: `Thất Sát@Tuất` *hãm ↔ miếu*, `Thiên Lương@Thân` *vượng ↔ hãm*, `Thái Dương@Sửu` *đắc ↔ bất đắc*).
   - Lỗ hổng an toàn tại `cross_school._safety_forms()` (được `cau_sach.co_nang()` gọi): biến thể `'t\u200bự_s*át'` (kết hợp đồng thời ký tự ẩn `\u200b` và dấu `_`/`*`) được chuẩn hóa thành `('tựsát', 't ự s át')` → **`co_nang()` trả `False`** (trong khi `'tự_sát'`, `'tự*sát'`, `'t\u200bự sát'` đều trả `True`).
   - Docstring vẫn còn token nội bộ `ADR-0021`.

2. **`engine/tu_vi/chieu_dom_kinh_an_sao.py` — thực tế an `19` sao (chú thích ghi `17`/`18`) & phân bố đều tuyệt đối:**
   - Quét đủ **`1.728`** tổ hợp `(12 chi năm × 12 tháng × 12 chi giờ)`: `cast_chieu_dom_kinh()` luôn trả **`19` sao** (`12` nhóm A + `4` nhóm B + `Hình`, `Khốc`, `Diêu`), trái với chú thích đầu tệp (`"18 Phi Tinh"`) và chú thích trong hàm (`"Combine all 17 stars (18 if include Tử Vi)"`).
   - Cả `4` đại lượng `menh_branch`, `Hình`, `Diêu`, `Khốc` đều phân bố đều chính xác **`144` lần mỗi địa chi** (`12 × 144 = 1.728`).
   - Đã áp đúng quy ước âm–dương **đảo** của *Chiếu Đởm Kinh* cho chiều Đại Hạn: `Giáp nam` (âm) đi nghịch `['Tý', 'Hợi', 'Tuất']`, `Ất nam` (dương) đi thuận `['Tý', 'Sửu', 'Dần']`. Điểm đơn giản hóa còn ghi rõ trong docstring: luôn khởi Đại Hạn từ cung Mệnh thay vì cung Thân cho nhóm âm nam/dương nữ.
   - Docstring dòng 30 vẫn còn chữ nội bộ `"Iron Rule"`.

3. **`engine/tu_vi/cach_cuc_sach.py` — `134` cách cục *Toàn Thư Q1* khớp `94,73%` lá mẫu:**
   - Kho `cach_cuc_toan_thu.json` gồm **`134`** cách cục (`cat: 89`, `trung: 36`, `hung: 9`), **`6`** mục `khong_the_co`, **`10`** mục `chua_dung`, và **`1`** mục `da_thanh_adr_0002` (`toan_thu_q3:10102` — phân biệt `0/1.440` vs `120/1.440 = 8,33%` do quy ước chiều đếm Hỏa–Linh).
   - Trên **`1.728`** lá mẫu (`12` Hoa Giáp đầu × `12` tháng × `12` giờ, `day=15`, `nam`): **`1.637/1.728` (`94,73%`)** khớp ít nhất `1` cách cục, trung bình **`3,1383`** cách/lá, kích hoạt **`99/134`** mã cách khác nhau. Top `5`: `loc_ton_dien_tai` (`288`), `loc_cu_no_boc` (`216`), `ta_huu_trieu_vien` (`216`), `hoa_cach` (`192`), `toa_quy_huong_quy` (`160`).

4. **`engine/tu_vi/from_birth.py` — bất đối xứng tham số `early_zi`:**
   - `hour_branch_from_hour(0..23)` ánh xạ chính xác `2` giờ cho mỗi trong `12` địa chi.
   - `thang_an_sao()` đổi tháng nhuận từ ngày `16`: `(1, 15, True) → 1`, `(1, 16, True) → 2`, `(12, 16, True) → 1`, `(6, 20, False) → 6`.
   - **`cast_la_so_from_birth()`** có đủ `early_zi` và `tu_hoa_phai`, nhưng **`cast_chieu_dom_from_birth()`** thiếu tham số `early_zi` (gọi `solar_to_lunar(solar)` trực tiếp không chuyển tiếp `early_zi`).

## 2. `14` ca đảo ngược trực tiếp `sáng ↔ hãm / bất đắc` (`Tân Biên` vs `Toàn Thư`)

| Sao | Chi | `Tân Biên` (`level_at`) | `Toàn Thư` |
| --- | --- | --- | --- |
| Thiên Cơ | Sửu | đắc | hãm |
| Thiên Cơ | Dần | hãm | đắc |
| Thái Dương | Sửu | đắc | bất đắc |
| Thái Dương | Thân | hãm | đắc |
| Tham Lang | Tý | hãm | vượng |
| Tham Lang | Mão | hãm | đắc |
| Tham Lang | Ngọ | hãm | vượng |
| Thiên Lương | Thân | vượng | hãm |
| Thiên Lương | Dậu | hãm | đắc |
| Thất Sát | Mão | hãm | vượng |
| Thất Sát | Thìn | hãm | đắc |
| Thất Sát | Dậu | hãm | vượng |
| Thất Sát | Tuất | hãm | miếu |
| Phá Quân | Dần | hãm | đắc |

> **Ghi chú khoa học:** Các sai khác độ sáng phản ánh sự khác biệt bản in giữa *Tử Vi Đẩu Số Tân Biên* và *Tử Vi Đẩu Số Toàn Thư*; cần giữ nguyên **kinh nghiệm cổ nhân** từng sách kèm rõ tên nguồn thay vì âm thầm trộn bảng.

## 3. Khuyến nghị sửa lỗi kế tiếp (ngoài phạm vi PR tài liệu này)

- **`cross_school._safety_forms()`:** thêm dạng xóa ký tự ẩn `\u200b` trước khi thay dấu `_`/`*` thành khoảng trắng để bịt lỗ hổng `'t\u200bự_s*át'`.
- **`cau_sach._trai_do_sang()`:** kiểm tra `"bất đắc"` trước `"đắc"` nếu chuyển sang đọc bảng `Toàn Thư` cho đúng sách đang trích.
- **`from_birth.cast_chieu_dom_from_birth()`:** truyền tiếp tham số `early_zi` như `cast_la_so_from_birth()`.
- **`chieu_dom_kinh_an_sao.py`:** sửa chú thích `17/18 → 19` sao và dọn `"Iron Rule"` khỏi docstring.
