# Chuyên khảo 70 — Lỗi rơi `Khoa` năm Nhâm trong `do_nam_svg.py`, độ phủ `provenance.py`/`danh_muc.py` và đại số `1.728` lá Chiếu Đởm Kinh (`cdk_cach_cuc_matcher.py`)

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-165-do-nam-xuat-xu-danh-muc-cdk.json`](so-lieu-dot-165-do-nam-xuat-xu-danh-muc-cdk.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_165.py`](../../scripts/tu_vi_lab/kiem_chung_dot_165.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_165.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_165.py).
> Lưu ý: kết quả thuần kiểm toán mã nguồn, đại số tổ hợp hữu hạn và truy vấn cơ sở dữ liệu tri thức ở chế độ chỉ-đọc (`?mode=ro`); không dùng dữ liệu đời tư hay mô hình ngôn ngữ lớn.

## 1. Tóm tắt 4 phát hiện cốt lõi

1. **Lỗi rơi im lặng `Khoa Tả Phụ → ?` trên mọi năm Can Nhâm (`1/10 = 10%` tổng số năm) ở `engine/tu_vi/do_nam_svg.py`**:
   - Bảng `TU_HOA` ghi cứng trong `do_nam_svg.py:15-26` (phục vụ điểm cuối `/do-nam.svg` tại `api/hoang_cuc.py:60-71`) liệt kê `15` tên sao duy nhất, trong đó `do_nam_svg.py:23` ghi **`"Tả Phụ"`** (dấu nặng) cho `Nhâm – Khoa`, còn `an_sao.cast_la_so()` (`an_sao.TU_HOA_TABLE`) ghi **`"Tả Phù"`** (dấu huyền).
   - Vì `do_nam_svg.py:55-57` tra `sb.get(star)` không qua lớp chuẩn hóa tên, quét `10` năm liên tiếp `2020–2029` cho thấy **năm `2022` (Nhâm Dần)** bị rơi nhãn **`▸ Khoa`** khỏi lưới `12` cung và hiện **`Khoa Tả Phụ → ?`** ở ô tâm. (Lỗi tương tự lặp lại ở mọi năm Can Nhâm: `1992, 2002, 2012, 2022, 2032...`.)
   - So sánh bảng cứng `do_nam_svg.TU_HOA` với `5` phái trong `engine/tu_vi/tu_hoa_phai.py`:
     - `mac_dinh`: lệch `1/10` can (`Nhâm – Khoa`: `Tả Phụ` ≠ `Tả Phù`).
     - `toan_thu_ban_dich`: lệch `1/10` can (`Nhâm – Khoa`: `Tả Phụ` ≠ `Thiên Phủ`).
     - `toan_thu_gian_the` và `thien_luong`: lệch `2/10` can (đảo `Canh – Khoa/Kỵ` giữa `Thái Âm` và `Thiên Đồng`, và `Nhâm – Khoa`: `Thiên Phủ` / `Tả Phù`).
     - `trung_chau`: lệch `3/10` can (`Mậu – Khoa`: `Hữu Bật` ≠ `Thái Dương`; `Canh – Khoa`: `Thái Âm` ≠ `Thiên Phủ`; `Nhâm – Khoa`: `Tả Phụ` ≠ `Thiên Phủ`).
   - Ghi chú tài liệu `do_nam_svg.py:5` vẫn còn cụm chữ nội bộ `"Iron Rule #4/#6/#8"` trong `docstring`.

2. **Độ phủ xuất xứ `engine/tu_vi/provenance.py` so với kho `wiki.sqlite3` (`23` bộ văn bản) và `data/tu_vi/thu_vien.json` (`59` bộ sách)**:
   - `CORPUS_PROVENANCE` khai báo **`10`** bộ, khớp tuyệt đối cờ `tru` với `TRU_CHINH` (`0` mục lệch). Tuy nhiên **`2/10`** bộ (`tam-hop-phai-quyen-1`, `tu-vi-dau-so-tan-bien`) **không có dòng nào trong `wiki.sqlite3`** vì nội dung nằm ở bảng JSON riêng.
   - `thu_vien.json` khai báo **`59`** bộ sách, trỏ tới **`15`** mã `bo_y` duy nhất (`13` có mặt trong `wiki.sqlite3`, `10` có trong `CORPUS_PROVENANCE`). Còn **`5` mã `bo_y` có dữ liệu SQLite (`9.399` câu tách ý)** chưa có metadata xuất xứ trong `CORPUS_PROVENANCE`:
     - `tuvidauso-zh-q1q3q4`: `7.056` ý (`1.196` đoạn, tr.`16..299`)
     - `tuvifull-tu-vi-dau-so-tuong-te`: `1.259` ý (`101` đoạn, tr.`1..103`)
     - `tu-vi-huy-tuan-tiktok`: `1.063` ý (`77` đoạn, video `1..77`)
     - `tuvi-toan-thu-lht-zh`: `15` ý (`1` đoạn, tr.`38`)
     - `tu_vi_tianji`: `6` ý (`169` đoạn, tr.`1..169`)
   - Có `2/10` mã phái (`tan_bien`, `nguyet_do_so_menh`) không thuộc cả `TRU_CHINH` lẫn `GIA_VI`.
   - Ngưỡng chia quyển `cho_trong("tu-vi-toan-thu-han", so)` (`<65`, `<127`, còn lại quyển 3) khớp gọn dữ liệu thực tế (`3.316` ý trên `126` đoạn): Quyển 1 (`17..64`) = `1.564` ý / `48` đoạn, Quyển 2 (`65..126`) = `1.388` ý / `62` đoạn, Quyển 3 (`127..142`) = `364` ý / `16` đoạn.

3. **Ảnh chụp sống `engine/tu_vi/danh_muc.py` trên `59` bộ sách và cách mở URI chỉ-đọc**:
   - Tổng hợp sống trên kho hiện tại: **`59` bộ sách**, **`11` bản chép**, phân bước: **`10` bộ** *đã vào bài luận* (`buoc=3`), **`2` bộ** *đã tách ý nhưng chưa vào bài* (`buoc=2`: `tu-vi-dau-so-tuong-te` `1.259` ý / `1.155` câu chờ duyệt và `tu_vi_tianji` `6` ý / `5` câu chờ duyệt), **`47` bộ** *đã đọc thành chữ* (`buoc=1`), **`0` bộ** *chưa đọc* (`buoc=0`).
   - Tổng số câu sách khác nhau trong kho: **`27.414`**, đã có cửa vào bài luận: **`8.264`** (`30,15%`). Riêng `tuvidauso-zh` có `2.053` câu vào bài nhưng trong SQLite vẫn là `duyet=0, cho=4.119, loai=1.738` (lấy qua cửa bản dịch/chép tay).
   - `danh_muc.py:59` mở kết nối bằng chuỗi thô `f"file:{cross_school.DB_PATH}?mode=ro"` thay vì `Path(...).resolve().as_uri() + "?mode=ro"` như `cung_sao_mapping.py:122` (dễ vỡ nếu đường dẫn có khoảng trắng hoặc ký tự đặc biệt).

4. **Đại số `1.728` tổ hợp và gộp nhầm tên sao trong `engine/tu_vi/cdk_cach_cuc_matcher.py`**:
   - `chieu_dom_kinh_an_sao.cast_chieu_dom_kinh()` trả về **`19` khóa sao** (`12` Nhóm A + `4` Nhóm B + `Hình`, `Khốc`, `Diêu`) — không phải `17`/`18` như ghi chú đầu hàm — và **không có trường `than_branch`** (matcher dùng `menh_branch` làm dự phòng cho Thân).
   - Quét đủ **`12 × 12 × 12 = 1.728`** tổ hợp `(chi năm, tháng âm, chi giờ)` cho thấy **thiên can năm và giới tính không làm thay đổi kết quả khớp cách cục**, và `menh_branch` phân bố đều tuyệt đối (`144` lá mỗi cung).
   - **Gộp nhầm sao không bao giờ đồng cung (`0/1.728`)**: theo `GROUP_A_STARS` an nghịch `1` sao/cung, **`Hư` và `Không` luôn cách nhau `4` cung (`hu_eq_khong = 0/1.728`)**, còn **`Phúc` và `Lộc` luôn cách nhau `1` cung (`phuc_eq_loc = 0/1.728`)**. Dù vậy:
     - `NAME_MAP` trong `cdk_cach_cuc_matcher.py:31-37` ánh xạ `"Không" → "Thiên Hư"` và gộp cả `"Phúc"` lẫn `"Lộc"` về `"Phúc Lộc"`.
     - Trong `data/tu_vi/nhap_cot_tien_kinh_tong_doan.json` (`18` mục), mục `"Khố Quán"` tách riêng không được `NAME_MAP` tham chiếu (mọi `19/19` khóa sao đều tìm thấy `3–5` cung hỷ, `0` sao rỗng).
     - Quy tắc `menh_toa_phu_mon` (theo `chieu_dom_kinh_cach_cuc.json` ghi `"Thiên Hư (Địa Không)"`) kiểm `has_hu = "Hư" in stars_at_mao or "Không" in stars_at_mao`, nên trúng **`2/1.728 (0,12%)`**: `(Sửu, tháng 7, giờ Dậu)` trúng nhờ **`Không` = Mão** (`Hư` ở Mùi), và `(Dậu, tháng 7, giờ Dậu)` trúng nhờ **`Hư` = Mão** (`Không` ở Hợi). Nếu chỉ tính `Hư`, tỷ lệ là **`1/1.728 (0,06%)`**.

## 2. Xác suất nền `6` cách cục Chiếu Đởm Kinh (`1.728` tổ hợp)

| Mã cách cục | Số lá trúng / `1.728` | Tỷ lệ | Cơ chế toán học / ghi chú |
| --- | ---: | ---: | --- |
| `tu_dau_la_vong` | 576 | 33,33% | Đúng `4/12` cung Mệnh (`Thìn, Tỵ, Tuất, Hợi`) |
| `than_nich_giang_ho` | 206 | 11,92% | Trong `288` lá Hợi/Tý (`0` lá vô tinh): `206` có sao ngoài `hy_cung`, `82` lá đều nằm trong `hy_cung` |
| `than_nhap_ban_dan` | 144 | 8,33% | Đúng `1/12` cung Mệnh (`Tỵ`, dùng Mệnh thay Thân) |
| `ma_chuc_vi_menh` | 144 | 8,33% | Đúng `1/12` do `Nhận` và `Mệnh` cùng tịnh tiến đều |
| `xa_nhap_long_cung` | 12 | 0,69% | `Mệnh = Mão` và `giờ = Mão` (`1/144`) |
| `menh_toa_phu_mon` | 2 | 0,12% | `1` lá qua `Hư = Mão`, `1` lá qua `Không = Mão` |

> **Phân bố số cách cục trúng cùng lúc trên `1.728` lá:** `0` cách = **`930` (`53,82%`)** · `1` cách = **`536` (`31,02%`)** · `2` cách = **`238` (`13,77%`)** · `3` cách = **`24` (`1,39%`)** → có **`798/1.728` (`46,18%`)** lá trúng ít nhất `1` cách cục. Mọi quy tắc đều là **kinh nghiệm cổ nhân** trình bày kèm nguồn `Q4 p0275` để người đọc tự đối chiếu, không dùng để phán định số phận.

## 3. Khuyến nghị sửa lỗi kế tiếp (ngoài phạm vi PR tài liệu này)

- **Ưu tiên cao (`do_nam_svg.py:23`):** Sửa `"Tả Phụ"` → `"Tả Phù"` (hoặc đọc trực tiếp từ `tu_hoa_phai.bang_tu_hoa()` / `an_sao.TU_HOA_TABLE`) để mọi năm Can Nhâm hiển thị đủ nhãn `▸ Khoa` và tọa độ cung; đồng thời dọn cụm `"Iron Rule #4/#6/#8"` khỏi `docstring`.
- **Chuẩn hóa `danh_muc.py:59`:** Đổi sang `Path(cross_school.DB_PATH).resolve().as_uri() + "?mode=ro"` để đồng nhất với `cung_sao_mapping.py:122`.
- **Bổ sung `provenance.py`:** Cân nhắc khai báo metadata xuất xứ cho các bộ đã có mặt trong `thu_vien.json` và SQLite (ưu tiên `tuvidauso-zh-q1q3q4`, `tuvifull-tu-vi-dau-so-tuong-te`, `tu-vi-huy-tuan-tiktok`) và ghi chú rõ `tan_bien` / `nguyet_do_so_menh` không nằm trong `TRU_CHINH`/`GIA_VI`.
- **Đối chiếu văn bản gốc `chieu_dom_kinh_cach_cuc.json`:** Xác minh lại nguyên văn Hán–Việt chữ *Hư* (*Thiên Hư*) và *Không* (*Địa Không*) ở `Q4 p0275 r009-l007` trước khi quyết định có tách ánh xạ `"Không"` khỏi `"Thiên Hư"` trong `cdk_cach_cuc_matcher.py` hay giữ nguyên cách đọc của bản gốc.
