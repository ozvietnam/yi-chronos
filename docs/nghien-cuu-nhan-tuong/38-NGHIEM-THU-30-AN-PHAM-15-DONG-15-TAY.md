# Báo cáo 38 — Nghiệm thu cột mốc **30/30 ấn phẩm** (`15` Á Đông + `15` Phương Tây), **20 câu tự kiểm** & **sơ đồ SVG bàn tay**

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ **30** ấn phẩm PDF là tư liệu văn hóa và khoa học phạm vi công cộng trước năm 1912 (`decisions/0049`, `decisions/0051`).

## 1. Tổng hợp số đo kệ sách đối xứng **`30/30`** (đo trực tiếp `fitz` & byte thật)

- **Số ấn phẩm:** **`30/30`** (**`15` Á Đông + `15` Phương Tây** · nhúng tường minh trong `Dockerfile`/`.dockerignore`, `0` glob; sau khi gộp thêm `#1156` *Tuân Tử · Tu Thân*, tổng PDF toàn kho đạt **`89`** tệp).
- **Tổng số trang A5 (kệ 30 sách):** **`443` trang**.
- **Tổng dung lượng PDF (kệ 30 sách):** **`13.735.586 B`** (`13,10 MiB`).
- **Tổng số chuyên khảo (`index_12_tang.json`):** **`233` chương**.

### Hai cặp bổ sung thứ 14 & 15 khép tròn cột mốc `30/30`

| # | Ấn phẩm | Nguồn gốc công cộng trước 1912 | Trang A5 | Byte | Chương | PR |
|---:|---|---|---:|---:|---:|---|
| 27 | `nhan-tuong-le-ky-ngoc-tao-v1.0.pdf` | *Lễ Ký · Ngọc Tảo (Cửu Dung)* (`zh.wikisource.org`, `oldid=12723542`) | 8 | 299.887 | 6 | `#1116` (`8a8d6b3e8`) |
| 28 | `nhan-tuong-mosso-1896-v1.0.pdf` | *Angelo Mosso (1896) · Fear* (`archive.org/details/fearange00moss`, `NOT_IN_COPYRIGHT`) | 8 | 199.048 | 6 | `#1115` (`3b3f56a60`) |
| 29 | `nhan-tuong-quan-tu-noi-nghiep-v1.0.pdf` | *Quản Tử · Nội Nghiệp* (`zh.wikisource.org`, `oldid=2326052`) | 8 | 311.656 | 6 | `#1118` (`eab8cb984`) |
| 30 | `nhan-tuong-titchener-1896-v1.0.pdf` | *Edward B. Titchener (1896) · An Outline of Psychology* (`cu31924032305306`, Cornell Univ.) | 8 | 199.556 | 6 | `#1120` (`645a7c776`) |

- **Cặp #14 (*Cửu dung & Sinh lý cảm xúc*):** *Lễ Ký · Ngọc Tảo* (*ôn ôn* khi nghỉ ngơi, *ngọc sắc*) ↔ *Angelo Mosso (1896)* (vi mạch da mặt, co mạch, hơi thở & giấc ngủ).
- **Cặp #15 (*Định tâm & Chú ý*):** *Quản Tử · Nội Nghiệp* (*dáng ngay, lòng tĩnh, hơi thở điều hòa*) ↔ *Edward B. Titchener (1896)* (ánh mắt quay theo chú ý, cảm xúc đổi mạch–thở–cơ, không đặt khung cứng cho tâm trạng).

## 2. Chuỗi PR đã gộp ở giai đoạn 146–158 (mốc **152/152** `decisions/0051` · **160** tổng)

| Đợt | PR / Commit | Nội dung |
|---:|---|---|
| 144 | `#1116` (`8a8d6b3e8`) | Biên soạn & nhúng tường minh **#27 *Lễ Ký · Ngọc Tảo*** (`8 tr A5`, `299.887 B`, `6` chương). |
| 146 | `#1118` (`eab8cb984`) | Biên soạn & nhúng tường minh **#29 *Quản Tử · Nội Nghiệp*** (`8 tr A5`, `311.656 B`, `6` chương). |
| 147 | `#1120` (`645a7c776`) | Biên soạn & nhúng tường minh **#30 *Edward B. Titchener (1896)*** (`8 tr A5`, `199.556 B`, `6` chương). |
| 148 | `#1131` (`cc11e1948`) | Chuẩn hóa tương phản `FourLayerBalanceSvg.vue` (`6,08–10,19:1` cả 3 theme). |
| 149 | `#1130` (`26e728b8d`) | Thêm báo cáo `37` mốc `26/26` và cập nhật `README.md`. |
| 150 | `#1137` (`675ed67a2`) | Nối trọn `28/28` (`14Đ · 14T · 427 tr A5 · 221 chương · 14 cặp`). |
| 151 | `#1138` (`c33d61444`) | Nâng `MythCheckQuiz.vue` `16 → 18` câu (`2×9`). |
| 152 | `#1140` (`71cf0c1ae`) | Nút 1 chạm **"Về tiết hiện hành"** & biến ngũ hành `--hanh-*` trong `TietKhiCompass.vue`. |
| 153 | `#1143` (`b5d316e74`) | Cổng kiểm động toàn bộ sách Nhân Tướng công cộng sạch mã máy & khớp byte PDF API. |
| 154 | `#1146` (`3374888ec`) | Nâng vùng chạm nút `44px` & dày viền chấm tiết hiện hành `1.8px` trong `TietKhiCompass.vue`. |
| 155 | `#1149` (`fe9c3ecbd`) | Nối trọn **`30/30` (`15Đ · 15T · 443 tr A5 · 13.735.586 B · 233 chương · 15 cặp "Định tâm & Chú ý"`)** (đã sửa chữ đệm *Edward B. Titchener*). |
| 156 | `#1150` (`024609b54`) | Mở rộng `MythCheckQuiz.vue` **`18 → 20` câu** (`2×10`) phủ kín 15 cặp Đông–Tây. |
| 157 | `#1151` (`05ddcd9e9`) | Thêm **sơ đồ SVG phẳng 3 nếp gấp bàn tay đồng bộ** (`Tâm đạo`, `Trí đạo`, `Sinh đạo`) & nút chạm `44px` trong `CheiroPalmGuide.vue`. |
| 158 | `#1156` (`b434952ea`) | Biên soạn & nhúng tường minh **#31 *Tuân Tử · Tu Thân*** (`8 tr A5`, `336.567 B`, `6` chương; mở **cặp #16**). |

## 3. Kiểm chứng trực tuyến & bước kế tiếp

- Đã xác minh sống trên `https://kinhdich.online`: **`26/26` (`13Đ · 13T · 209 chương`)**, `NhanTuongPanel-CM_AtM0d.js` (`172.662 B`: **`Tải nhanh 26`**, **`Dung mạo & Thanh khí`**, **`18 câu về Nhân Tướng`**, **`0`** rò mã máy/từ cấm), và **29/30 PDF** đã phát hành sống khớp byte tuyệt đối (`#27–#29` đạt `HTTP 200`; `#30` *Edward B. Titchener 1896* cùng bản **`30/30` / `20 câu` / sơ đồ SVG bàn tay** sẽ lên sống ở đợt triển khai kế).
- Hướng tiếp theo: hoàn tất **cặp #16** (`#1157` *William B. Carpenter 1881*, `8 tr A5`, `197.275 B`), nâng tương phản `GaltonFingerChart.vue` (`#1161`), và chuẩn bị **cặp #17** (*Hoài Nam Tử · Tinh Thần Huấn* + *Charles S. Sherrington 1906*).
