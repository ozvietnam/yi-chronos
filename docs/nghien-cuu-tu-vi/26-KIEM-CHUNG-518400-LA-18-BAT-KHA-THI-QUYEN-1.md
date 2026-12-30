# 26. Kiểm Chứng Vét Cạn `518.400` Lá Số Cho `18` Mục `khong_the_co` Quyển 1

Nghiên cứu **Đợt 48** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** quét vét cạn toàn bộ không gian **`518.400` lá số** (`12` tháng × `30` ngày × `12` giờ × `60` năm hoa giáp × `2` giới) bằng chính hàm tính thật của máy (`engine/tu_vi/an_sao.py:cast_la_so`, `la_so_input_builder.vong_vi_to_canon`, `mieu_vuong_ham.nhom_sang(..., "trung_chau")`, `nguyet_do.doc_dieu_kien`) để kiểm chứng độc lập:

- **`14` mục `khong_the_co`** trong `data/tu_vi/trung_chau_q1.json` dưới cả **`2` bảng Tứ Hóa** (`mac_dinh` và `trung_chau` Vương Đình Chi).
- **`4` mục `khong_the_co`** trong `data/tu_vi/toan_thu_q1.json` trên toàn bộ `12` vị trí sao `Tử Vi`.

Mọi số liệu gốc lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-48-18-bat-kha-thi-q1.json`, tái lập hoàn toàn bằng `scripts/tu_vi_lab/kiem_chung_dot_48_18_bat_kha_thi_q1.py` (thời gian chạy: `41,37` giây).

---

## 1. Kết quả chính: Phân tách `3` nhóm bản chất trong `14` mục *Trung Châu* Q1

| Nhóm nguyên nhân | Số mục | Số hiệu mục (`tr.` sách) | Đếm `mac_dinh` | Đếm `trung_chau` |
| --- | ---: | --- | ---: | ---: |
| **Bất khả thi cấu trúc trên `518.400` lá** | **`11`** | `#1` (`204`), `#2` (`212`), `#3` (`389`), `#4` (`206`), `#5` (`175`), `#7` (`250`), `#9` (`260`), `#10` (`270`), `#12` (`326`), `#13` (`356`), `#14` (`386`) | `0` | `0` |
| **Khuyết bảng độ sáng `Văn Xương`/`Văn Khúc`** | **`2`** | `#8` (`254`), `#11` (`295`) | `0` | `0` |
| **Phụ thuộc phái Tứ Hóa (*mở khóa khi đổi phái*)** | **`1`** | **`#6` (`216`, `Mệnh` `Thiên Phủ` `hoa:thien_phu@khoa`)** | **`0`** | **`8.928` (`1,7222%`)** |

### Điểm phát hiện trọng yếu — Mục `#6` (`tr. 216`, `hoa:thien_phu@khoa`)

- Dưới bảng mặc định `mac_dinh`, `Thiên Phủ` không bao giờ Hóa Khoa (`0 / 518.400`), nên khi biên soạn `trung_chau_q1.json` mục này được xếp vào `khong_the_co`.
- **Tuy nhiên**, chính dưới bảng Tứ Hóa của phái **`trung_chau` (Vương Đình Chi)** trong `engine/tu_vi/tu_hoa_phai.py` (cả can `Canh` lẫn can `Nhâm` đều cho `Thiên Phủ` Hóa Khoa), có đúng **`8.928 / 518.400` (`1,7222%`)** lá số thỏa mãn `Mệnh` có `Thiên Phủ` Hóa Khoa *(lá mẫu đầu tiên tìm thấy: nam năm `Canh Ngọ`, tháng `1` ngày `1` giờ `Thìn`, `Mệnh` tại `Tuất`)*. Phép tách riêng theo năm xác nhận **`4.464` lá năm `Canh` + `4.464` lá năm `Nhâm` = `8.928`**.
- **Hệ quả thực tiễn cho người dùng:** Khi người xem chọn bảng Tứ Hóa `trung_chau`, ý luận giải từ `tr. 216` *Trung Châu* Q1 hiện đang nằm yên trong `khong_the_co` thay vì xuất hiện trên lá số. *(Ở `toan_thu_gian_the` và `toan_thu_ban_dich`, chỉ riêng can `Nhâm` cho `Thiên Phủ` Hóa Khoa nên cũng có `4.464` lá số hợp lệ tương ứng.)*
- **Lưu ý phân biệt ở `#8` và `#11`:** Hai mục này ra `0 / 518.400` **không phải** vì cấu hình sao không tồn tại, mà do `data/tu_vi/do_sang_trung_chau.json` chưa có hàng độ sáng cho `Văn Xương` và `Văn Khúc`.

---

## 2. Xác nhận đại số `14` mục *Trung Châu* Q1

| # | Trang | Cung | Sao gốc | Điều kiện (`khi`) | `mac_dinh` | `trung_chau` | Lý do ghi trong tệp |
| ---: | ---: | --- | --- | --- | ---: | ---: | --- |
| 1 | `204` | `menh` | `liem_trinh` | `co:thien_tuong hoa:liem_trinh@ky khonghoi:...` | `0` | `0` | Năm Bính luôn có `Thiên Phúc` chiếu `Liêm–Tướng` |
| 2 | `212` | `menh` | `liem_trinh` | `co:tham_lang hoi:hoa_ky,thien_hinh,dai_hao ...` | `0` | `0` | Chỉ tụ đủ ở năm Kỷ/Quý khi có sao hóa Lộc chiếu |
| 3 | `389` | `phu_mau` | `thien_dong` | `co:thai_am chi:ngo ...` | `0` | `0` | Luôn có Tả/Hữu hoặc Xương/Khúc chiếu |
| 4 | `206` | `menh` | `liem_trinh` | `co:that_sat hoa:liem_trinh@ky ...` | `0` | `0` | Năm Bính, Kình/Đà không chiếu Sửu/Mùi |
| 5 | `175` | `menh` | `thien_co` | `hoi:tham_lang` | `0` | `0` | Khoảng cách cung không bao giờ hội |
| **6** | **`216`** | **`menh`** | **`thien_phu`** | **`hoa:thien_phu@khoa`** | **`0`** | **`8.928`** | **Mở khóa khi chọn phái `trung_chau` (can `Canh`, `Nhâm`)** |
| 7 | `250` | `huynh_de` | `thien_phu` | `hoi:that_sat,pha_quan` | `0` | `0` | Khoảng cách cung không bao giờ hội |
| 8 | `254` | `huynh_de` | `van_khuc` | `toi:van_khuc hoimot:dia_khong,dia_kiep` | `0` | `0` | Thiếu bảng độ sáng `Văn Khúc` của sách |
| 9 | `260` | `phu_the` | `vu_khuc` | `co:that_sat,da_la` | `0` | `0` | `Vũ–Sát` chỉ ở Mão/Dậu, `Đà La` không tới |
| 10 | `270` | `phu_the` | `van_khuc` | `co:van_xuong chi:tuat` | `0` | `0` | `Xương–Khúc` chỉ đồng cung ở Sửu/Mùi |
| 11 | `295` | `tai_bach` | `van_xuong` | `sang:van_xuong` | `0` | `0` | Thiếu bảng độ sáng `Văn Xương` của sách |
| 12 | `326` | `no_boc` | `tu_vi` | `toi:tu_vi khonghoi:...` | `0` | `0` | Bảng `trung_chau` không có ô `Tử Vi` tối |
| 13 | `356` | `quan_loc` | `tham_lang` | `hoi:hoa_loc,hoa_quyen,hoa_khoa khonghoi:...` | `0` | `0` | Đủ `3` hóa tốt luôn kéo theo ít nhất `1` sát tinh |
| 14 | `386` | `phu_mau` | `tu_vi` | `toi:tu_vi` | `0` | `0` | Bảng `trung_chau` không có ô `Tử Vi` tối |

---

## 3. Chứng minh đồng dư `mod 12` cho `4` mục *Toàn Thư* Q1

Cả **`4 / 4`** mệnh đề trong `data/tu_vi/toan_thu_q1.json["khong_the_co"]` đều đạt **`0 / 12` vị trí `Tử Vi`** (`0 / 518.400` lá số) — vì không có khoảng cách nào rơi vào tập hội chiếu `{0, 4, 6, 8}` (`mod 12`):

| Trang | Cặp sao chính | Tập khoảng cách `mod 12` | Số vị trí `Tử Vi` hội chiếu |
| ---: | --- | --- | ---: |
| `13` | `Thiên Phủ` – `Thái Dương` | `[1, 3, 5, 7, 9, 11]` *(luôn lẻ)* | `0 / 12` |
| `16` | `Cự Môn` – `Tử Vi` | `[1, 3, 5, 7, 9, 11]` *(luôn lẻ)* | `0 / 12` |
| `18` | `Thiên Lương` – `Cự Môn` | `[2]` *(bất biến)* | `0 / 12` |
| `19` | `Phá Quân` – `Thiên Lương` | `[5]` *(bất biến)* | `0 / 12` |

> Ghi chú phương pháp: Giữ nguyên dữ liệu cổ tịch và ghi nhận rõ lý do kỹ thuật (`11` bất khả thi cấu trúc + `2` khuyết bảng độ sáng phụ tinh + `1` phụ thuộc phái Tứ Hóa); chưa sửa `trung_chau_q1.json` để tránh thay đổi phạm vi hiển thị ngoài đề bài kiểm toán này.
