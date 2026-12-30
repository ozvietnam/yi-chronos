# Chuyên khảo 67 — Đại số Đẩu Quân (`dau_quan.py`), thiên lệch `luu_y` trong `vong_doi.py`, tần suất nền `gia_dao.py` và độ phủ `than_cu.py`

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-157-dau-quan-vong-doi-gia-dao.json`](so-lieu-dot-157-dau-quan-vong-doi-gia-dao.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_157.py`](../../scripts/tu_vi_lab/kiem_chung_dot_157.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_157.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_157.py).
> Lưu ý nguồn: đọc `wiki.sqlite3` ở chế độ chỉ-đọc (`?mode=ro`, *read-only*); các khái niệm cổ học và dân gian được trình bày tôn trọng như kinh nghiệm cổ nhân kèm tỷ lệ nền (*base rate* — tần suất xảy ra tự nhiên) tính chính xác.

## 1. Tóm tắt 4 phát hiện cốt lõi

1. **Định lý rút gọn Đẩu Quân (`engine/tu_vi/dau_quan.py`)**:
   - Kiểm chứng vét cạn trên **1.728 / 1.728 bộ ba** (`12 chi lưu niên × 12 tháng × 12 giờ`):
     `dau_quan_index(luu_nien, tháng, giờ) ≡ (luu_nien + 2 − Mệnh) mod 12`.
   - Khi truyền chi năm sinh làm `luu_nien`, công thức trùng khớp **1.728 / 1.728 (100%)** với `an_sao.cast_la_so()["dau_quan_index"]`.
   - Hệ quả đại số: Đẩu Quân không phụ thuộc riêng lẻ vào cặp (tháng, giờ) — nó chính là **ảnh phản xạ của cung Mệnh qua trục Sửu–Mùi**, tịnh tiến theo chi lưu niên.
2. **Độ lệch sắc thái `luu_y` so với lời hứa cân bằng trong `engine/tu_vi/vong_doi.py`**:
   - Chú thích đầu mô-đun nêu *"luôn cặp 1 tín hiệu tích cực để đồng cảm, không hù dọa"*, nhưng khi tính chính xác trên trọn chu kỳ **`lcm(12, 9) = 36` tuổi mụ × `12` chi năm sinh = `432` trạng thái/giới**:
     - **Nam:** có `luu_y` ở **`156/432 = 36,11%`**, có `tich_cuc` (`hop_thai_tue`) chỉ **`72/432 = 16,67%`**, và **`132/432 = 30,56%`** năm có `luu_y` **không có bất kỳ tín hiệu tích cực nào đi kèm** (`132/156 = 84,62%` số năm mang nhãn `luu_y`).
     - **Nữ:** thêm `kim_lau` (`192/432 = 44,44%`), đẩy tỷ lệ `luu_y` lên **`284/432 = 65,74%`**, `tich_cuc` vẫn **`72/432 = 16,67%`**, và **`236/432 = 54,63%`** năm (hơn nửa đời người) nhận toàn nhãn `luu_y` mà không kèm tích cực (`236/284 = 83,10%`).
   - Ngoài ra, `buoc_ngoat_dai_van()` kích hoạt ở **`3/10 = 30,00%`** số năm (mọi năm thứ `0, 1, 2` sau đầu đại vận đều được gắn nhãn *"bước ngoặt"*), và `giai_doan_song(201, "M")` trả `{}` rỗng.
3. **Tần suất nền `gia_dao.py` trên toàn không gian `518.400` lá số hợp lệ**:
   - `nam_sinh_con()` (sao hỉ `Hồng Loan`/`Thiên Hỷ` chiếu `Tử Tức` hoặc `Mệnh`): trong chu kỳ `12` năm, **12/12 vị trí Mệnh đều có đúng `4/12` năm (33,33%)** (cùng cấu trúc đối xứng như `dao_hoa_van` ở Chuyên khảo 65); trong cửa sổ mặc định `10` năm (`2026–2035`), có `3` năm ở `8/12` vị trí Mệnh và `4` năm ở `4/12` vị trí Mệnh.
   - `gia_quy_an_o()` (phân loại trục `cương/nhu` từ chính tinh tại Mệnh trên `518.400` lá): **`cương = 202.176 (39,00%)`**, **`nhu = 158.976 (30,67%)`**, **`cân = 157.248 (30,33%)`**.
   - Nếu ghép đôi độc lập hai lá số: `cương–nhu = 23,92%`, `cùng cương = 15,21%`, `cùng nhu = 9,40%`, còn **`51,47%` cặp** có ít nhất một người mang nhãn `"cân"` (không kích hoạt 3 nhánh `gia_quy` chuyên biệt cương/nhu).
4. **Độ phủ thực chứng `engine/tu_vi/than_cu.py` trên `wiki.sqlite3` chỉ-đọc (`?mode=ro`)**:
   - Phủ **`6/6` cung an Thân** (`chua_co_nguon = False`), và có mặt **`menh_than_axis`** (nguồn: *Nghiệm Lý Toàn Thư — Thiên Lương*).
   - Tuy nhiên mật độ còn mỏng: `4/6` cung (`Mệnh`, `Quan Lộc`, `Thiên Di`, `Tài Bạch`) chỉ có **`1` mẩu trích duy nhất** (đều từ *Tử Vi Bôn Ba*); chỉ `2/6` cung (`Phúc Đức`, `Phu Thê`) đạt `2` mẩu trích (tối đa `limit = 3`).

## 2. Bảng tỷ lệ tín hiệu dân gian `vong_doi.tin_hieu_nam_xem` (`432` trạng thái/giới)

| Chỉ báo | Nam (`n = 432`) | Nữ (`n = 432`) |
| --- | ---: | ---: |
| `nam_tuoi` (`luu_y`) | 36 (8,33%) | 36 (8,33%) |
| `xung_thai_tue` (`luu_y`) | 36 (8,33%) | 36 (8,33%) |
| `tam_tai` (`luu_y`) | 108 (25,00%) | 108 (25,00%) |
| `kim_lau` (`luu_y`, chỉ nữ) | 0 (0,00%) | 192 (44,44%) |
| `hop_thai_tue` (`tich_cuc`) | 72 (16,67%) | 72 (16,67%) |
| Có ≥ 1 nhãn `luu_y` | 156 (36,11%) | 284 (65,74%) |
| Có `luu_y` **nhưng không có `tich_cuc`** | **132 (30,56%)** | **236 (54,63%)** |
| Không phát tín hiệu nào (`empty`) | 228 (52,78%) | 124 (28,70%) |

> **Ý nghĩa khoa học:** Khi nhắc đến các tín hiệu dân gian (Tam Tai, Kim Lâu, năm tuổi), nếu chỉ liệt kê `luu_y` mà không đặt cạnh tần suất nền (`65,74%` số năm ở nữ có ít nhất một lưu ý) và không kèm tín hiệu cân bằng tích cực thật sự, người đọc dễ cảm thấy "năm nào cũng xấu" do hiệu ứng thiên lệch tiêu cực (*negativity bias*).

## 3. Phân bố độ phủ `than_cu.py` theo 6 cung an Thân (`limit = 3`)

| Cung an Thân | Số mẩu đã duyệt | Nguồn trả về |
| --- | ---: | --- |
| Mệnh | 1 | Tử Vi Bôn Ba |
| Phúc Đức | 2 | Huy Tuấn Tử Vi, Tử Vi Bôn Ba |
| Quan Lộc | 1 | Tử Vi Bôn Ba |
| Thiên Di | 1 | Tử Vi Bôn Ba |
| Tài Bạch | 1 | Tử Vi Bôn Ba |
| Phu Thê | 2 | Tử Vi Bôn Ba, Nguyệt Đồ Số Mệnh |

## 4. Gợi ý cải tiến kế tiếp (ngoài phạm vi PR tài liệu này)

- Đồng bộ chú thích `vong_doi.py` hoặc bổ sung nhắc cân bằng khi trả `luu_y` đơn lẻ (đặc biệt với `kim_lau` chiếm `44,44%` tuổi nữ), đồng thời hiển thị rõ tần suất `4/12` năm trong `gia_dao.nam_sinh_con`.
- Chú thích đẳng thức `dau_quan ≡ (luu_nien + 2 − Mệnh) mod 12` để người đọc mã thấy rõ cấu trúc phản xạ qua trục Sửu–Mùi.
- Tiếp tục bổ sung trích dẫn cổ thư (*Toàn Thư*, *Trung Châu*) đã duyệt cho `than_cu.py` ở 4 cung mới chỉ có 1 nguồn nói miệng (*Tử Vi Bôn Ba*).
