# 29. Kiểm Toán Liên Tệp Q4: *Chiếu Đởm Kinh* & *Nhập Cốt Tiên Kinh* (`18` Phi Tinh)

Nghiên cứu **Đợt 51** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** kiểm toán tính toàn vẹn và nhất quán tên gọi giữa `4` tệp dữ liệu Quyển 4 thuộc dòng `18` Phi Tinh (hệ thống song song với `14` chính tinh Tử Vi chính thống):

1. `data/tu_vi/chieu_dom_kinh_18_phi_tinh.json` (`9` Dương + `9` Âm Phi Tinh)
2. `data/tu_vi/chieu_dom_kinh_12cung_x_18sao.json` (`203` câu phú theo cung)
3. `data/tu_vi/chieu_dom_kinh_cach_cuc.json` (`6` cách cục riêng)
4. `data/tu_vi/nhap_cot_tien_kinh_tong_doan.json` (`18` mục tổng đoán tứ ngôn + `4` luật phối hợp)

Mọi số liệu gốc tái lập hoàn toàn bằng `scripts/tu_vi_lab/kiem_chung_dot_51_chieu_dom_nhap_cot.py` và lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-51-chieu-dom-nhap-cot.json`.

---

## 1. Tổng quan toàn vẹn `4` tệp Q4

| Tệp / Mảng | Số lượng | Kiểm toàn vẹn |
| --- | ---: | --- |
| Danh mục `18` Phi Tinh (`9` Dương + `9` Âm) | `18` | `6` cung Dương (`Tý, Dần, Thìn, Ngọ, Thân, Tuất`) + `6` cung Âm (`Sửu, Mão, Tỵ, Mùi, Dậu, Hợi`); có mục đối chiếu `Loan = Hồng` và `Thiên Không` là sao thứ `19` |
| Phú theo cung (`chieu_dom_kinh_12cung_x_18sao.json`) | **`203` câu / `10` cung** | Dải trang **`279–286`**; **`0`** câu khuyết chữ Hán-Việt (`hv`) hay lời giảng (`lg`); **`0`** cặp `(page, line_id)` trùng |
| Cách cục riêng (`chieu_dom_kinh_cach_cuc.json`) | **`6`** | Phân cực `cát: 1`, `hung: 3`, `kỳ_cách: 1`, `trung_tính: 1`; **`0`** mục thiếu tên hoặc nguyên văn |
| Tổng đoán tứ ngôn (`nhap_cot_tien_kinh_tong_doan.json`) | **`18` mục + `4` luật phối hợp** | **`0`** mục thiếu câu trích Hán-Việt; toàn bộ `18` tên rút gọn của *Chiếu Đởm Kinh* đều xuất hiện (`unmatched_cd18_tokens = []`) |

---

## 2. Phân bố `203` câu phú qua `10 / 12` cung (`p279–p286`)

| Cung | Số câu | Dải trang |
| --- | ---: | --- |
| `Tướng Mạo` *(thay vị trí trình bày đầu/cuối cung)* | **`38`** | `285–286` |
| `Huynh Đệ` | `34` | `279–280` |
| `Tử Tức` | `26` | `280–281` |
| `Phu Thê` | `22` | `282–283` |
| `Quan Lộc` | `20` | `284–285` |
| `Thiên Di` | `19` | `283–284` |
| `Tật Ách` | `16` | `283` |
| `Phúc Đức` | `13` | `285` |
| `Nô Bộc` | `9` | `281–282` |
| `Điền Trạch` | **`6`** | `280` |

- Trong `10` cung có chi tiết câu phú, khuyết `2` cung chuẩn `Mệnh` và `Tài Bạch` (phần `paradigm_note` ghi chú hai phần mở đầu ở đầu trang `279` còn ngắn), đồng thời có `Tướng Mạo` (`38` câu). Độ chênh lệch giữa cung dày nhất (`Tướng Mạo`: `38`) và cung mỏng nhất (`Điền Trạch`: `6`) là hơn `6` lần.

---

## 3. Hai điểm không đồng nhất lược đồ ở `nhap_cot_tien_kinh_tong_doan.json`

1. **Trộn `2` trục phân loại vào chung trường `category`:**
   - Trục cát/hung (`10` mục): `hung` = **`7`**, `cát` = **`3`**.
   - Trục âm/dương (`8` mục): `dương` = **`5`**, `âm` = **`3`**.
   - Nếu giao diện hoặc bộ lọc sau này muốn lọc riêng sao cát/hung hoặc sao âm/dương, cần tách thành hai trường độc lập (`polarity` và `auspiciousness`) thay vì để chung một chuỗi `category`.
2. **Đặt tên gộp & chồng chuỗi con so với `18` tên ngắn của *Chiếu Đởm Kinh*:**
   - Toàn bộ `18` tên ngắn của *Chiếu Đởm Kinh* đều xuất hiện (`unmatched_cd18_tokens = []`), **nhưng** *Nhập Cốt Tiên Kinh* gộp `Phúc + Lộc` thành một mục **`Phúc Lộc`**, đồng thời có cả **`Khố Quán`** đứng riêng cạnh **`Thiên Khố`** và **`Thiên Quán`**.
   - Khi đối chiếu bằng chuỗi con đơn giản, **`Khố`** khớp `3` mục (`Khố Quán`, `Thiên Khốc`, `Thiên Khố` — trùng âm chữ `Khốc`!), còn **`Quán`** khớp `2` mục (`Khố Quán`, `Thiên Quán`). Do đó không nên nối hai tệp này bằng phép tìm chuỗi con không ranh giới từ.

> Ghi chú phương pháp: Giữ nguyên dữ liệu cổ tịch đã chép từ Q4 (`p271–p299`); mọi kiến nghị đều dừng ở chuẩn hóa lược đồ kỹ thuật, không sửa đổi nội dung văn bản cổ.
