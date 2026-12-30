# 29. Kiểm Toán Liên Tệp Q4: *Chiếu Đởm Kinh* & *Nhập Cốt Tiên Kinh* (`18` Phi Tinh)

Nghiên cứu **Đợt 51** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** kiểm toán tính toàn vẹn và nhất quán tên gọi giữa `4` tệp dữ liệu Quyển 4 thuộc dòng `18` Phi Tinh (hệ thống song song với `14` chính tinh Tử Vi chính thống):

1. `data/tu_vi/chieu_dom_kinh_18_phi_tinh.json` (`9` Dương + `9` Âm Phi Tinh)
2. `data/tu_vi/chieu_dom_kinh_12cung_x_18sao.json` (`203` dòng thô theo cung)
3. `data/tu_vi/chieu_dom_kinh_cach_cuc.json` (`6` cách cục riêng)
4. `data/tu_vi/nhap_cot_tien_kinh_tong_doan.json` (`18` mục tổng đoán tứ ngôn + `4` luật phối hợp)

Mọi số liệu gốc tái lập hoàn toàn bằng `scripts/tu_vi_lab/kiem_chung_dot_51_chieu_dom_nhap_cot.py` và lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-51-chieu-dom-nhap-cot.json`.

---

## 1. Tổng quan toàn vẹn `4` tệp Q4

| Tệp / Mảng | Số lượng | Kiểm toàn vẹn |
| --- | ---: | --- |
| Danh mục `18` Phi Tinh (`9` Dương + `9` Âm) | `18` | `6` cung Dương (`Tý, Dần, Thìn, Ngọ, Thân, Tuất`) + `6` cung Âm (`Sửu, Mão, Tỵ, Mùi, Dậu, Hợi`); có mục đối chiếu `Loan = Hồng` và `Thiên Không` là sao thứ `19` |
| Phú theo cung (`chieu_dom_kinh_12cung_x_18sao.json`) | **`203` dòng thô / `10` cung** | Dải trang **`279–286`**; **`0`** dòng khuyết `hv` hay `lg`; **`0`** cặp `(page, line_id)` trùng. Tách thực chất: **`167` dòng nội dung cung thuần + `20` dòng luận riêng sao `Tử Vi` cuối `Tướng Mạo` (chứa `2` nhãn `Lục nhật:`) + `16` dòng nhãn/tiêu đề/số trang ngoài đoạn `Tử Vi`** (`18` nhãn/tiêu đề/số trang toàn tệp) |
| Cách cục riêng (`chieu_dom_kinh_cach_cuc.json`) | **`6`** | Phân cực `cát: 1`, `hung: 3`, `kỳ_cách: 1`, `trung_tính: 1`; **`0`** mục thiếu tên hoặc nguyên văn |
| Tổng đoán tứ ngôn (`nhap_cot_tien_kinh_tong_doan.json`) | **`18` mục + `4` luật phối hợp** | **`0`** mục thiếu câu trích Hán-Việt; toàn bộ `18` tên rút gọn của *Chiếu Đởm Kinh* đều xuất hiện (`unmatched_cd18_tokens = []`) |

---

## 2. Phân bố `203` dòng thô qua `10 / 12` cung (`p279–p286`)

Cung **`Tướng Mạo`** là **cổ danh của cung `Phụ Mẫu`** (chính nguồn `chieu_dom_kinh_12cung_x_18sao.json:1104` ghi `"Cung Tướng Mạo (Phụ Mẫu)"`). Do đó `10` cung hiện diện (`9` cung tên chuẩn + `Tướng Mạo = Phụ Mẫu`) cộng `2` cung khuyết (`Mệnh`, `Tài Bạch`) khớp đủ `12` cung chuẩn.

| Cung | Dòng thô | Tạp âm (tiêu đề / nhãn / số trang) | Tràn mục sao `Tử Vi` | Nội dung cung thuần | Dải trang |
| --- | ---: | ---: | ---: | ---: | --- |
| `Huynh Đệ` | `34` | `2` | `0` | **`32`** | `279–280` |
| `Tử Tức` | `26` | `3` | `0` | `23` | `280–281` |
| `Phu Thê` | `22` | `0` | `0` | `22` | `282–283` |
| `Quan Lộc` | `20` | `1` | `0` | `19` | `284–285` |
| `Thiên Di` | `19` | `3` | `0` | `16` | `283–284` |
| `Tật Ách` | `16` | `0` | `0` | `16` | `283` |
| `Phúc Đức` | `13` | `1` | `0` | `12` | `285` |
| `Tướng Mạo` *(Phụ Mẫu)* | `38` | `8` *(gồm `2` trong đoạn `Tử Vi`)* | **`20`** | **`12`** | `285–286` |
| `Nô Bộc` | `9` | `0` | `0` | `9` | `281–282` |
| `Điền Trạch` | `6` | `0` | `0` | **`6`** | `280` |
| **Tổng** | **`203`** | **`18`** *(`16` ngoài tràn)* | **`20`** | **`167`** | `279–286` |

- **`18` dòng nhãn/tiêu đề/số trang** gồm: `Tử Vi Đẩu Số` (×4 biến thể), `Khang thị thuyết mạn kim thư.`, `Tương tiết thuyết Dịch kim thư ③`, `Ca viết:` (×3), `Thi viết:` (×3), `Lục viết:` (×3), `Lục nhật:` (×2 — nằm trong đoạn `Tử Vi`), và số trang `27`.
- **Phát hiện tràn mục ở `Tướng Mạo` (`p286 r007–r024`, `20` dòng):** `chieu_dom_kinh_18_phi_tinh.json:37` trích trực tiếp `p0286 r010` cho riêng sao **`Tử Vi`**. Khi tách đúng `20` dòng luận riêng sao `Tử Vi` và `6` dòng nhãn/tiêu đề/số trang còn lại, cung `Tướng Mạo (Phụ Mẫu)` thực chất chỉ có **`12` dòng nội dung cung thuần** (bằng `Phúc Đức`), không phải dày nhất (`38` dòng) như đếm thô; cung dày nhất thực tế là **`Huynh Đệ` (`32` dòng thuần)**.

---

## 3. Các điểm không đồng nhất lược đồ ở `nhap_cot_tien_kinh_tong_doan.json`

1. **Trộn `2` trục phân loại vào chung trường `category`:**
   - Trục cát/hung (`10` mục): `hung` = **`7`**, `cát` = **`3`**.
   - Trục âm/dương (`8` mục): `dương` = **`5`**, `âm` = **`3`**.
   - Khi lọc hiển thị, cần tách thành hai trường độc lập (`polarity` và `auspiciousness`).
2. **Đặt tên gộp & chồng chuỗi con ký tự so với `18` tên ngắn của *Chiếu Đởm Kinh*:**
   - Toàn bộ `18` tên ngắn của *Chiếu Đởm Kinh* đều xuất hiện (`unmatched_cd18_tokens = []`), **nhưng** *Nhập Cốt Tiên Kinh* gộp `Phúc + Lộc` thành **`Phúc Lộc`**, đồng thời có cả **`Khố Quán`** đứng riêng cạnh **`Thiên Khố`** và **`Thiên Quán`**.
   - Khi dò bằng chuỗi con không có ranh giới từ, **`Khố`** khớp `3` mục (`Khố Quán`, `Thiên Khốc`, `Thiên Khố` — **do chứa chuỗi con ký tự** `"Khố"` trong `"Khốc"`, không phải trùng âm hay đồng chữ vì `庫` ≠ `哭`!), còn **`Quán`** khớp `2` mục (`Khố Quán`, `Thiên Quán`).
3. **Danh mục cát tinh & luật phối hợp chưa đồng nhất tên sao:**
   - `phi_tinh_summary.cat_tinh_classification` có `11` mục và chứa **`Nhật (Thái Dương)`** (nằm ngoài danh mục `18` Phi Tinh, thế chỗ `Thiên Hư`).
   - `combination_rules` trộn tên rút gọn (`Diêu`, `Dị`, `Hình`, `Mao`, `Trượng`) với tên đầy đủ (`Thiên Diêu`, `Thiên Khốc`, `Thiên Nhận (Kình Dương)`).

> Ghi chú phương pháp: Giữ nguyên dữ liệu cổ tịch đã chép từ Q4 (`p271–p299`); mọi kiến nghị đều dừng ở chuẩn hóa lược đồ kỹ thuật, không sửa đổi nội dung văn bản cổ.
