# 24. Kiểm Toán Chỉ Mục Thuật Ngữ (`670` Mục, `106` Sách) & Sửa Dư Lỗi Chữ Hán Q4

Nghiên cứu **Đợt 45** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** kiểm toán toàn diện kho chỉ mục `data/tu_dien_co_nguon/thuat_ngu_chi_muc.json` (`1.405.840` lượt xuất hiện trên `106` cuốn sách) và đồng thời sửa `2` dư lỗi đảo chữ `孔尼仲 → 孔仲尼` trong tài liệu thiết kế lịch sử (`docs/design/tu-vi-q4-batch-1.md:15`, `docs/design/tu-vi-q4-batch-2.md:69`). Mọi số liệu tái lập hoàn toàn bằng `scripts/tu_vi_lab/kiem_chung_dot_45_thuat_ngu_chi_muc.py` và lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-45-thuat-ngu-chi-muc.json`.

---

## 1. Tổng quan toàn vẹn dữ liệu

| Chỉ tiêu | Số đo | Đánh giá |
| --- | ---: | --- |
| Tổng số sách khai báo (`sach`) | `106` | Toàn bộ khóa hợp lệ |
| Sách có tên tệp khớp nhóm Tử Vi (`tu-vi`, `tuvi`, `dau-so`, `dauso`, `thai-vi`, `tam-minh`) | `59` | Chỉ là thước lọc theo tên tệp (ví dụ `tam-hop-phai-quyen-1/2` vẫn là sách Tử Vi nhưng nằm ngoài thước lọc này) |
| Tổng số mục thuật ngữ (`thuat_ngu`) | `670` | `0` mục không có lượt xuất hiện |
| Tổng lượt xuất hiện cộng gộp | `1.405.840` | `74` mục `1` tiếng (`893.832` lượt) + `596` mục `>= 2` tiếng (`512.008` lượt) |
| Mục có ít nhất `1` con trỏ định nghĩa (`cho_co_dinh_nghia`) | `400` (`59,70%`) | `947` kiểu `muc_tu` + `394` kiểu `cau_la` = `1.341` con trỏ |
| Mục khuyết con trỏ định nghĩa | `270` (`40,30%`) | Có cả mục không dấu như `"Bat Toa"` |
| Tham chiếu sách hỏng (`sach_dung_nhieu` / `cho_co_dinh_nghia`) | **`0` / `0`** | Toàn vẹn khóa ngoại 100% |
| Rò rỉ đường dẫn cá nhân / từ nội bộ / lỗi `孔尼仲` | **`0` / `0`** | Đã sửa thêm `2` dư lỗi `孔尼仲` ở `docs/design/tu-vi-q4-batch-{1,2}.md` |

---

## 2. Phát hiện chính: Nhiễu đồng âm từ đơn chiếm `63,58%` tổng lượt đếm

Dù chỉ có **`74` mục `1` tiếng** (`11,04%` số mục), nhóm này lại chiếm tới **`893.832 / 1.405.840 = 63,58%`** tổng lượt đếm của toàn bộ chỉ mục. Trong đó **`38` mục `1` tiếng** vượt `10.000` lượt xuất hiện, dẫn đầu là các chữ đa nghĩa cực phổ biến trong tiếng Việt:

| Hạng | Thuật ngữ | Số tiếng | Số lượt | Số sách | Nhận xét nhiễu đồng âm |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | `Không` | `1` | **`122.688`** | `103` | Trùng phó từ phủ định `"không"` — chiếm gần một phần mười tổng lượt toàn kho |
| 2 | `Mệnh` | `1` | `47.189` | `99` | Trùng từ phổ thông (`sinh mệnh`, `mệnh lệnh`, tên cung ở nhiều môn) |
| 3 | `Thân` | `1` | `39.355` | `105` | Trùng `bản thân`, `thân thể`, `giờ Thân`, `cung Thân` |
| 4 | `Dần` | `1` | `23.071` | `105` | Địa chi dùng chung Kinh Dịch, Bát Tự, Phong Thủy; đồng âm `"dần dần"` |
| 5 | `Ngọ` | `1` | `22.772` | `105` | Địa chi dùng chung liên môn |
| 6 | `Hình` | `1` | `22.113` | `105` | Trùng `"hình thức"`, `"hình ảnh"`, `"hình thái"` |
| 7 | `Tử Vi` | **`2`** | `21.386` | `89` | Thuật ngữ chuyên ngành `2` tiếng sạch duy nhất lọt vào top `20` |

Trong nhóm **`596` thuật ngữ `>= 2` tiếng** (`36,42%` tổng lượt), tín hiệu chuyên môn sạch hơn hẳn: đứng đầu là `Tử Vi` (`21.386`), `đồng cung` (`9.317`), `cung Mệnh` (`9.204`), `Thái Dương` (`8.892`), `Thái Âm` (`8.652`), `Thất Sát` (`7.955`), `Vũ Khúc` (`7.952`), `Phụ Mẫu` (`7.798`), `Tham Lang` (`7.731`), `Cự Môn` (`7.511`), `Phá Quân` (`7.491`), `Huynh Đệ` (`7.342`), `Liêm Trinh` (`7.299`), `Thiên Lương` (`7.238`), `Hóa Lộc` (`6.932`).

---

## 3. Phân bố sách trong `sach_dung_nhieu` & Khuyến nghị dùng dữ liệu

- Trong top `10` sách đóng góp lượt nhiều nhất ở `sach_dung_nhieu`, có các bộ Tử Vi chủ lực (`tu-vi-dau-so-tuong-te`: `79.040`, `tu-vi-dau-so-tinh-hoa-tap-thanh`: `58.728`, `tu-vi-dau-so-quyen-thuong-menh-ly`: `35.915`, `tam-hop-phai-quyen-2`: `46.739`, `tam-hop-phai-quyen-1`: `27.143`) xen lẫn các bộ tạp chí/liên môn (`tap-chi-khhb-truoc-1975`: `54.608`, `nguyen-ly-chon-ngay-theo-bat-tu-ha-lac-gg`: `36.715`, `chu-dich-voi-du-doan-hoc-gg`: `27.983`, `du-doan-theo-tu-tru-thieu-vi-hoa`: `25.291`, `trich-thien-tuy-binh-chu-full-nham-thiet-tieu`: `22.155`).
- **Hệ quả thực tiễn:** Khi xếp hạng độ phổ biến hoặc tìm dẫn chứng cho người học Tử Vi từ `thuat_ngu_chi_muc.json`, **không dùng số lượt thô của `74` mục `1` tiếng** để suy luận tầm quan trọng; nên ưu tiên **`596` cụm `>= 2` tiếng** và lọc thêm theo sách chuyên Tử Vi, đồng thời giữ ranh giới chuẩn hóa dấu (lưu ý mục `"Bat Toa"` trong nhóm `270` mục chưa có con trỏ định nghĩa).

---

## 4. Làm sạch dư lỗi `孔尼仲` trong tài liệu thiết kế

Sau khi API chạy thật đã được vá ở đợt trước (`孔尼仲 → 孔仲尼` trong `data/tu_vi/case_studies.json`), đợt này sửa nốt `2` chỗ còn sót trong ghi chú lịch sử `docs/design/tu-vi-q4-batch-1.md:15` và `docs/design/tu-vi-q4-batch-2.md:69` để toàn kho sạch bóng lỗi đảo chữ tên Khổng Tử (Trọng Ni).
