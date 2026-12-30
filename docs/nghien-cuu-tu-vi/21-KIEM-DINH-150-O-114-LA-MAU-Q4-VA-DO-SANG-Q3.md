# Đợt 36 — Kiểm định Tam Giác Nguồn Gốc *Toàn Thư*: 150 ô An Tử Vi, Độ Sáng Q2↔Q3 & 114 Lá Mẫu Quyển 4

> Dữ liệu tái lập: [`so-lieu-dot-36-q4-la-mau-q3-do-sang.json`](so-lieu-dot-36-q4-la-mau-q3-do-sang.json)  
> Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_36_q4_la_mau_q3_do_sang.py`](../../scripts/tu_vi_lab/kiem_chung_dot_36_q4_la_mau_q3_do_sang.py)  
> Phương pháp: kiểm chứng độc lập trên ba bảng nguyên bản `PUBLIC-DOMAIN` trích từ *Tử Vi Đẩu Số Toàn Thư* (bản Hán `tuvidauso-zh.pdf`), không phán định số phận, chỉ tách phần **tính toán đúng** khỏi **lỗi khắc ván / tam sao thất bản**.

---

## 1. Bảng 150 ô `Tử Vi(cục, ngày)` (Quyển 2, trang in 79–84 / trang tệp 95–100)

- Quét đủ `5` cục (`水二局`, `木三局`, `金四局`, `土五局`, `火六局`) × `30` ngày = **`150` ô**.
- Kết quả đối chiếu `engine/tu_vi/an_sao.tu_vi_position(cục, ngày)`: **`150 / 150` (`100,00%`) trùng khớp**, `0` sai lệch.
- Kết luận: hàm đại số đóng tính vị trí Tử Vi hoàn toàn đồng nhất với bảng khắc ván nhà Minh.

---

## 2. Mâu thuẫn Độ Sáng Nội Tại: *Toàn Thư* Quyển 2 ↔ Quyển 3 ↔ *Trung Châu* ↔ *Tân Biên*

Bảng Quyển 3 (`data/tu_dien_co_nguon/do_sang_toan_thu_zh_quyen3.json`, `卷之三`, trang in 163–178 / trang tệp 179–194) liệt kê `174` ô (`130` ô thuộc 14 chính tinh + `44` ô phụ tinh: `Linh Tinh` 11, `Văn Khúc` 10, `Văn Xương` 9, `Đà La` 8, `Hỏa Tinh` 6).

- **Bảng Quyển 2 (`161 / 168` ô phân xử được, khớp Đợt 29):** có `7` ô không phân xử được từ hình in (`6` ô `khong_ghi`: `Cự Môn@Tỵ`, `Phá Quân@Thân`, `Thiên Cơ@Mùi`, `Thái Dương@Tỵ`, `Thất Sát@Tý`, `Thất Sát@Mùi`; và `1` ô `ghi_hai_lan`: **`Phá Quân@Mùi`**, in chữ `破` cả ở hàng `庙` lẫn hàng `旺`). Bản sửa bỏ hẳn ô `ghi_hai_lan` thay vì để thứ tự khóa ghi đè âm thầm.
- **Đối chiếu Q3 với Q2 (`123` ô cùng có rõ ràng):** khớp **`105 / 123` (`85,37%`)**, mâu thuẫn trực tiếp **`18` ô (`14,63%`)** ngay trong *cùng một cuốn sách*.
- **Giải mã trọn `7 / 7` ô trống và in kép ở Q2:** cả `6` ô `khong_ghi` lẫn `1` ô `ghi_hai_lan` đều có mặt trong Q3 (riêng `Phá Quân@Mùi` Q3 ghi **`vượng`**, khớp `loi_quyen_2.bu` và *Tân Biên*, còn *Trung Châu* ghi `miếu`). So với `loi_quyen_2.bu`, Q3 trùng `5 / 7` ô (khác ở `Cự Môn@Tỵ`: `bình` vs `vượng`; `Phá Quân@Thân`: `hãm` vs `đắc`).
- **Tỷ lệ đồng thuận tổng thể của Q3:**
  - Với *Toàn Thư* Q2: **`105 / 123` (`85,37%`)**
  - Với *Trung Châu*: **`103 / 130` (`79,23%`)**
  - Với *Tân Biên*: **`61 / 130` (`46,92%`)**
- **Bằng chứng phả hệ trên `18` ô Q2 ≠ Q3:**
  - **`Q3 == Trung Châu`**: **`12 / 18`** vs `Q2 == Trung Châu`: **`4 / 18`** (`2` ô không theo bên nào).
  - **`Q3 == Tân Biên`**: **`12 / 18`** vs `Q2 == Tân Biên`: **`2 / 18`** (`4` ô không theo bên nào).
  - Nhận xét: trên các ô bất đồng nội tại của *Toàn Thư*, cả *Trung Châu* lẫn *Tân Biên* đều nghiêng rõ rệt về **danh sách chữ Quyển 3** thay vì hình vẽ Quyển 2 (như `Phá Quân@Dần = hãm`, `Thiên Lương@Tỵ = hãm`, `Thiên Đồng@Mùi/Sửu = hãm`, `Thái Dương@Tuất = hãm`, `Thái Âm@Ngọ = hãm`). Riêng `Cự Môn@Sửu` thì Q2 = `bất đắc`, Q3 = `vượng`, trong khi cả *Tân Biên* lẫn *Trung Châu* đều ghi `hãm`.
- **Đối chiếu Đợt 29 (`0` ô `tối`):** trên các ô Q3 thực sự ghi chép, **`Vũ Khúc`** (`0 / 7` ô ghi, khuyết `Dần, Mão, Thìn, Thân, Dậu`) và **`Thất Sát`** (`0 / 11` ô ghi, khuyết `Thìn`) đều không có ô nào ghi `hãm`/`bất đắc` (khớp xu hướng Q2: `Vũ Khúc` `0 / 12`, `Thất Sát` `0 / 10`).

---

## 3. Đối chiếu `114` Lá Mẫu *Toàn Thư* Quyển 4 (`la_so_mau_toan_thu_quyen4.json` & `la_so_mau_12_o`)

- Đánh giá được **`113 / 114`** lá (`1` lá bỏ qua do thiếu can năm/ngày/giờ: trang in `214`, `□未年九月□`).
- **Nhãn Cục in trên lá (`cuc_in`):** khớp **`100 / 113` (`88,50%`)**. `13` sai lệch gồm:
  - `4` lá `nhan_cuc_in_lam` (nhãn cục vô nghiệm như `木二局`, `水三局`).
  - `4` lá `dong_sinh_in_sai` (`王欽若命`, `李太白命`, `范丹貧命`, `齊味道命`).
  - `2` lá `nhan_cuc_in_sai` (`孔仲尼命`, `陳平之命`).
  - `3` lá `chua_phan_xu` (`呂蒙正命`, `車明貧命`, `常國公命`).
- **Cung Mệnh (`menh`):** khớp **`107 / 110` (`97,27%`)** (`3` lá `chua_phan_xu` không đủ dữ liệu); cả `3` lá lệch đều thuộc nhóm `dong_sinh_in_sai` (lá thứ tư `范丹貧命` chỉ sai can năm nên cung Mệnh vẫn trùng).
- **Cung Tử Vi (`tu_vi`):** khớp **`97 / 106` (`91,51%`)** (`4` lá `khuyet_chu_tu_vi` + `3` lá `chua_phan_xu`); `9` lá lệch gồm `3` lá `dong_sinh_in_sai` và `6` lá đã ghi nhận `lech_ngay` (`顏亞聖命`, `端木賜命`, `張子房命`, `殷倫之命`, `杭寬之命`, `胡總制命`).
- **Kiểm tra 12 ô chính tinh (`la_so_mau_12_o_toan_thu_quyen4.json`):** chỉ chấm nhãn đơn trị trên `113` lá đánh giá được (loại `17` mục đa trị do nhiễu đọc chữ; trung bình `10,17 / 14` chính tinh mỗi lá):
  - **`1.011 / 1.149` (`87,99%`)** vị trí chính tinh trùng khớp tuyệt đối.
  - **`95 / 113` (`84,07%`)** lá trùng toàn bộ các chính tinh đọc được trong 12 ô (`18` lá lệch gồm `138` lượt sao). Lưu ý kỹ thuật: có `2` lá dù sai `cuc_in`/`dong_sinh` (`常國公命`, `李太白命`) vẫn trùng `box12` do dòng sinh thay thế vô tình đặt `Tử Vi` ở cùng cung (`Mão`, `Ngọ`).

---

## 4. Kết luận thực chứng (gợi ý hành động)

- **Chắc chắn 100% (tính toán thuần):** bảng `150 / 150` ô an Tử Vi và cấu trúc cung Mệnh (`107 / 110`, `3` lệch do dòng sinh in sai).
- **Lỗi khắc ván / tam sao thất bản:** `18 / 123` (`14,63%`) ô độ sáng Q2 mâu thuẫn Q3 ngay trong *Toàn Thư*, `6` ô Q2 khuyết + `1` ô in kép (`Phá Quân@Mùi`), và `13` lá Q4 in sai cục / dòng sinh / ngày âm. Mọi luận giải dựa vào độ sáng cần nêu rõ tên bảng nguồn (*Tân Biên*, *Trung Châu*, *Toàn Thư* Q2 hay Q3).
