# Chuyên khảo 71 — Đối sánh `3` lối an Hỏa–Linh (`288` tổ hợp), hình học `chu_de.py`, lỗi `birth='1990'` ở `loi_han.py` và hợp đồng nền `doc_sau_nen.py`

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-167-hoa-linh-chu-de-loi-han-doc-sau.json`](so-lieu-dot-167-hoa-linh-chu-de-loi-han-doc-sau.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_167.py`](../../scripts/tu_vi_lab/kiem_chung_dot_167.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_167.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_167.py).
> Lưu ý: kết quả thuần đại số tổ hợp hữu hạn và kiểm toán hợp đồng mã nguồn (không gọi mô hình ngôn ngữ lớn, không dùng dữ liệu đời tư hay đường dẫn cục bộ).

## 1. Tóm tắt 4 phát hiện cốt lõi

1. **Tỷ lệ đồng thuận thấp giữa `3` lối an Hỏa Tinh / Linh Tinh trong `engine/tu_vi/hoa_linh_phai.py` (`288` tổ hợp = `12` chi × `12` giờ × `2` cực tính):**
   - Lối *Trung Châu* (máy đang dùng) luôn đếm thuận cả hai sao (`hoa + gio, linh + gio`); lối *Toàn Thư* cố định theo chi năm (không đếm giờ); lối *Phần lớn sách Việt* đếm ngược chiều theo âm dương nam nữ (`hoa + thuan*gio, linh - thuan*gio`).
   - So với *Phần lớn sách Việt*, *Trung Châu* chỉ trùng **Hỏa** ở **`168/288` (`58,33%`)**, trùng **Linh** ở **`168/288` (`58,33%`)**, và **trùng ĐỒNG THỜI cả hai sao ở đúng `48/288` (`16,67%`)** — xảy ra duy nhất ở giờ **Tý** (`24` tổ hợp, `gio=0`) và giờ **Ngọ** (`24` tổ hợp, `+6 ≡ -6 mod 12`).
   - Cả **`3` lối** (*Trung Châu*, *Toàn Thư*, *Phần lớn sách Việt*) chỉ trùng đồng thời cả hai sao ở đúng **`24/288` (`8,33%`)** (duy nhất giờ **Tý**). Các cặp *Trung Châu = Toàn Thư* và *Toàn Thư = Phần lớn sách Việt* đều là **`24/288` (`8,33%`)** cho từng sao lẫn cả cặp.

2. **Độ lệch hình học `5/5` chủ đề và vòng lặp `set` không cố định thứ tự trong `engine/tu_vi/chu_de.py`:**
   - Cả **`5/5`** chủ đề trong `CHU_DE` (`chu_de.py:19`) có danh sách `cung_lien_quan` chọn tay **không khớp** `tam phương tứ chính` thật của `cung_chinh` (điều mà hàm `doc_doi_tam()` ở nửa dưới tệp đã phải tự khắc phục bằng `_tam_phuong()`).
   - Ở `gom_chu_de_sau()` (`chu_de.py:183`: `for code in TRU_CHINH:`) và `gom_gia_vi()` (`chu_de.py:251`: `for code in GIA_VI:`), mô-đun duyệt trực tiếp trên tập hợp **`set`** không có thứ tự cố định → thứ tự trích dẫn / cắt `max_cau` có thể dao động giữa các lần khởi động tiến trình Python.

3. **Lỗi văng ngoại lệ `ValueError` với đầu vào năm 4 chữ số trong `engine/tu_vi/loi_han.py`:**
   - Bảng `data/tu_vi/ham_so_han.json` gồm **`122`** dòng, phủ **`43`** tên sao duy nhất: `77` dòng thường (`""`), **`44`** dòng `benh_nang`, **`1`** dòng `loi_che`; **`0/122`** dòng chứa từ khóa tự hại.
   - Tuy nhiên, ở `loi_han.cho_khoi()` (`loi_han.py:71-73`), dù dòng `72` đã chủ động chặn trường hợp năm sinh 4 chữ số (`_by = int(_bstr) if (len(_bstr) == 4 and _bstr.isdigit()) else nam_am_lich(_bstr)`), dòng `73` vẫn gọi thẳng **`tuoi_mu(birth)`** nên với `birth="1990"` hàm văng ngay **`ValueError: Invalid isoformat string: '1990'`**. Chữ ký hàm hiện tại `(la_so: 'dict', gender: 'str', birth: 'str', i: 'int', tang: 'str') -> 'dict[str, list[dict]]'` cũng chưa truyền `timezone`.

4. **Hợp đồng an toàn tiền và điểm lưu ý `Person(**d["nguoi"])` ở `engine/tu_vi/doc_sau_nen.py`:**
   - Hằng số nhịp tim nhất quán: `NHIP = 20s` (`:25`), `MAT_NHIP = 150s` (`:26`, gấp `7,5×` nhịp báo), `CHO_LAU = 1800s` (`:27`, gấp `12×` `MAT_NHIP`).
   - Đầy đủ 3 chốt chống mất tiền / tranh chấp ghi tệp: khóa tiến trình `fcntl.flock` (`:43`), ghi nguyên tử `os.replace(` (`:61`), và trừ xu lũy đẳng `idempotent=True` (`:176`).
   - Lưu ý bảo trì: `doc_sau_nen.py:160` giải nén trực tiếp `A.Person(**d["nguoi"])` (`Person` hiện có `8` trường). Nếu sau này thêm hoặc đổi tên trường trong `Person`, phiếu cũ đang xếp hàng khi triển khai bản mới có thể báo `TypeError`.

## 2. Bảng lệch hình học `CHU_DE.cung_lien_quan` so với `tam phương tứ chính` thật

| Chủ đề | `cung_chinh` | Ngoài chòm thật | Thiếu khỏi chòm thật |
| --- | --- | --- | --- |
| `su_nghiep` | `quan_loc` | `thien_di` | `phu_the` |
| `tinh_duyen` | `phu_the` | `menh` | `quan_loc`, `thien_di` |
| `tai_loc` | `tai_bach` | `dien_trach` | `menh` |
| `suc_khoe` | `tat_ach` | `menh`, `phuc_duc` | `dien_trach`, `huynh_de`, `phu_mau` |
| `gia_dao` | `phu_mau` | `huynh_de`, `phu_the` | `tat_ach` |

> **Ghi chú khoa học:** Việc chọn thêm cung đời sống (như Mệnh/Phúc Đức trong sức khỏe hay Phu Thê/Huynh Đệ trong gia đạo) là lựa chọn chủ đề thực dụng của sản phẩm; bảng trên chỉ giúp tách rõ **chòm hình học tam phương tứ chính** (kinh nghiệm cổ nhân) khỏi **nhóm cung đời sống gom tay** để người đọc không nhầm lẫn hai khái niệm.

## 3. Khuyến nghị sửa lỗi kế tiếp (ngoài phạm vi PR tài liệu này)

- **Ưu tiên cao (`loi_han.py:73`):** Tính tuổi mụ nhất quán cho trường hợp năm 4 chữ số (hoặc truyền ngày đại diện / nhánh rẽ tương ứng với dòng `72`) để loại bỏ lỗi `ValueError: Invalid isoformat string: '1990'`.
- **Cố định thứ tự (`chu_de.py:183, 251`):** Thay `for code in TRU_CHINH:` và `for code in GIA_VI:` bằng `sorted(...)` (hoặc bộ thứ tự cố định `tuple`) để đầu ra tái lập 100% giữa mọi phiên chạy.
- **Tương thích phiếu nền (`doc_sau_nen.py:160`):** Lọc khóa hợp lệ của `dataclasses.fields(A.Person)` trước khi gọi `A.Person(**...)` để an toàn khi mở rộng cấu trúc `Person`.
