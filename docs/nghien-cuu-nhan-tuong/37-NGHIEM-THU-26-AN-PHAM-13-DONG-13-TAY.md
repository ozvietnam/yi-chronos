# Báo cáo 37 — Nghiệm thu mốc **26/26 ấn phẩm** (`13` Á Đông + `13` Phương Tây) & chuỗi Đợt 137–145

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ **26** ấn phẩm PDF là tư liệu văn hóa và khoa học phạm vi công cộng trước năm 1912 (`decisions/0049`, `decisions/0051`).

## 1. Tổng hợp số đo toàn bộ kệ sách `26/26` (đo trực tiếp `fitz` & byte thật)

- **Số ấn phẩm:** **`26/26`** (**`13` Á Đông + `13` Phương Tây** · nhúng tường minh trong `Dockerfile`/`.dockerignore`, `0` glob; sau khi gộp tiếp `#1115` *Angelo Mosso 1896* tổng PDF toàn kho đạt **`85`** tệp).
- **Tổng số trang A5 (kệ 26 sách):** **`411` trang**.
- **Tổng dung lượng PDF (kệ 26 sách):** **`12.725.439 B`** (`12,14 MiB`).
- **Tổng số chuyên khảo (`index_12_tang.json`):** **`209` chương**.

### Cặp bổ sung thứ 13 (dung mạo, sắc diện, hơi thở bụng–ngực & thanh khí)

| # | Ấn phẩm | Nguồn gốc công cộng | Trang A5 | Byte | Chuyên khảo | PR |
|---:|---|---|---:|---:|---:|---|
| 25 | `nhan-tuong-luan-ngu-thai-ba-v1.0.pdf` | *Luận Ngữ · Thái Bá Đệ Bát* (~TK VI–V TCN · `zh.wikisource.org`, `oldid=11118097`) | 8 | 331.832 | 6 | `#1108` (`440464704`) |
| 26 | `nhan-tuong-scripture-1902-v1.0.pdf` | *Edward W. Scripture (1902) · Elements of Experimental Phonetics* (`elementsofexperi00scriuoft`, `NOT_IN_COPYRIGHT`) | 8 | 200.819 | 6 | `#1109` (`f014fbd95`) |

- Cặp đối chiếu Đông–Tây thứ 13 trong `EastWestBridgeCard.vue` (**Dung mạo & Thanh khí**) nối trực tiếp *Luận Ngữ · Thái Bá Đệ Bát* (*"động dung mạo, chính nhan sắc, xuất từ khí"*, cân bằng *cung–thận–dũng–trực*) với *Edward W. Scripture (Yale, 1902)* (hai kiểu thở bụng–ngực, âm sắc đa tầng, giai điệu trầm đều, nhịp nghỉ và tác động của mệt mỏi).

## 2. Chuỗi PR đã gộp ở giai đoạn 138–145 (mốc **138/138** `decisions/0051` · **146** tổng)

| Đợt | PR / Commit | Nội dung |
|---:|---|---|
| 137 | `#1101` (`f99f7a4b2`) | Thêm báo cáo `36` mốc `24/24` và cập nhật `README.md`. |
| 138 | `#1107` (`8c7b58161`) | Thêm **vòng thở SVG đồng bộ 4–4–6** (`prefers-reduced-motion`, tương phản WCAG AA/AAA 3 theme) trong `VoiceBreathGuide.vue`. |
| 139 | `#1108` (`440464704`) | Biên soạn & nhúng tường minh **ấn phẩm #25 *Luận Ngữ · Thái Bá Đệ Bát*** (`8 tr A5`, `331.832 B`, `6` chương). |
| 140 | `#1109` (`f014fbd95`) | Biên soạn & nhúng tường minh **ấn phẩm #26 *Edward W. Scripture (1902)*** (`8 tr A5`, `200.819 B`, `6` chương; đã vá dấu `'` đóng OCR ở `scripture-05` và chú thích Nhóm 3/3 = 30 tệp). |
| 141 | `#1122` (`ea54c4c8d`) | Nối trọn **`26/26` (`13Đ + 13T · 411 tr A5 · 12.725.439 B · 209 chương`)** và **13 cặp Đông–Tây** vào API, thư viện, giao diện và chia sẻ. |
| 142 | `#1111` (`ff4c2d0b2`) | Nâng `MythCheckQuiz.vue` `14 → 16` câu (lưới cân xứng `2×8`) phủ kín 13 cặp Đông–Tây (*Luận Ngữ* & *Scripture 1902*). |
| 143 | `#1112` (`137c6c434`) | Thêm **đĩa vòng tròn 4 cung SVG tương tác** (hở sáng 8px, đồng bộ 2 chiều `aria-pressed`) trong `FourCycleKhiSac.vue`. |
| 145 | `#1115` (`3b3f56a60`) | Biên soạn & nhúng tường minh **ấn phẩm #28 *Angelo Mosso (1896) · Sinh Lý Cảm Xúc*** (`8 tr A5`, `199.048 B`, `6` chương; sẵn sàng ghép cặp #14 cùng `#1116`). |

## 3. Kiểm chứng trực tuyến & bước kế tiếp

- Đã xác minh trực tiếp trên `https://kinhdich.online`: **`24/24` (`12Đ · 12T · 197 chương`)** đã phát hành sống trên API `/api/nhan-tuong/muc-luc-14-sach` và `assets/NhanTuongPanel-C3jZetsf.js` (**`Tải nhanh 24`**, **`Ánh mắt & Tiếng cười`**, **`14 câu về Nhân Tướng`**, **`0`** rò mã máy/từ cấm; `sach-12-tang` **`0`** rò).
- Sau khi `deploy.yml` chuyển sang bản mới có `#1122`/`#1111`/`#1112`, xác nhận tiếp `26/26` (`13/13/209`) và `16 câu` sống trên web. Các PR đang chạy `CI` hướng tới mốc **`30/30` (`15 Đông · 15 Tây`)**: `#1116` (*Lễ Ký · Ngọc Tảo* #27), `#1118` (*Quản Tử · Nội Nghiệp* #29), `#1120` (*Edward Titchener 1896* #30).
