# 03 — Nguồn Cổ Tịch Mở Rộng & Chuẩn Thị Giác 0-Lưu-Ảnh (Đồng Bộ Từ `oz-deep-research#155`)

> Tiếp nhận ngày `2026-12-29` từ thẩm định thực chứng `ozvietnam/oz-deep-research#155` (`462/462` tests, `3/3` CI, `oz-pr-auditor ĐẠT`).

## 1. Bổ sung nguồn `PUBLIC-DOMAIN` đã kiểm `HTTP 200` (cho đợt mở rộng sách kế tiếp)

| Nhóm | Tác phẩm | URL gốc đã kiểm sống `HTTP 200` | Ghi chú bản quyền & độ đầy đủ |
|---|---|---|---|
| Nhân Tướng | *Nhân Luân Đại Thống Phú* (bản Tứ Khố kèm cổ chú Tiết Diên Niên) | `https://zh.wikisource.org/wiki/%E4%BA%BA%E5%80%AB%E5%A4%A7%E7%B5%B1%E8%B3%A6_(%E5%9B%9B%E5%BA%AB%E5%85%A8%E6%9B%B8%E6%9C%AC)/%E5%8D%B7%E4%B8%8A` & `/%E5%8D%B7%E4%B8%8B` | `Template:PD-old`, `20.852` / `20.873` chars (ưu tiên hơn mục lục gốc) |
| Nhân Tướng | *Thần Tướng Thiết Quan Đao* (神相鐵關刀) | `https://zh.wikisource.org/wiki/%E7%A5%9E%E7%9B%B8%E9%90%B5%E9%97%9C%E5%88%80` | `PD-old`, `34.212` chars |
| Nhân Tướng | *Khâm Định Cổ Kim Đồ Thư Tập Thành — 相術部* | `https://zh.wikisource.org/wiki/%E6%AC%BD%E5%AE%9A%E5%8F%A4%E4%BB%8A%E5%9C%96%E6%9B%B8%E9%9B%86%E6%88%90/%E5%8D%9A%E7%89%A9%E5%BD%99%E7%B7%A8/%E8%97%9D%E8%A1%93%E5%85%B8/%E7%9B%B8%E8%A1%93%E9%83%A8` | `PD-old`, nguồn trích hợp pháp *Ma Y / Toàn Biên* |
| Thủ Tướng | *Cheiro's Language of the Hand* (`1897` Wellcome) | `https://archive.org/details/b28096563` & `b28096563_djvu.txt` (`404.333` chars) | CC Public Domain Mark `1.0` (song song bản `1900` `cheiroslanguageo00hamo`) |
| Vân Tay | *Finger Prints* (Galton `1892`) | `https://galton.org/books/finger-prints/index.htm` & `https://archive.org/details/b20444163` | CC PD-Mark `1.0` (`galton.org` `ai-train=no`) |
| Liên môn | *Hiệp Kỷ Biện Phương Thư* (`36` q.), *Lục Nhâm Đại Toàn* (`12` q.), *Thái Ất Kim Kính Thức Kinh* (`10` q.) | `zh.wikisource.org` bản Tứ Khố Toàn Thư | `Template:PD-old` (bàn giao tham chiếu cho Phong Thủy & Tam Thức) |

## 2. Sáu bẫy URL & bản quyền đã khóa cứng (CẤM dùng lại)
1. `zh.wikisource.org/wiki/麻衣神相` và `神相全編` → `HTTP 404`.
2. `gutenberg.org/ebooks/22467` → link giả (trỏ sang *Sand Doom* của Murray Leinster).
3. `archive.org/details/cheiroslanguageo00chei` → ấn bản `1958` bị khóa lending `HTTP 403`.
4. `ctext.org/wiki.pl?if=gb&res=226383` → stub `2.781 B`.
5. Mã DLI `1894` → thực chất là *Palmistry For All*, không phải *Language of the Hand*.
6. *Campbell 1931* → chờ tới `2027-01-01` trước khi coi là Public Domain.
*(Tuân thủ `zh.wikisource.org/robots.txt`: chỉ đọc `/wiki/` giãn tốc độ hoặc dùng dump chính thức, không cào `/w/` và `/api/`.)*

## 3. Lộ trình Adapter thị giác trình duyệt 0-lưu-ảnh (chưa đổi `package.json`)
- **Chọn:** `@mediapipe/tasks-vision@1.5.0` (`Apache-2.0`, lazy import chỉ khi mở tab Nhân Tướng: `face_landmarker.task` `478` điểm + `hand_landmarker.task` `21` khớp) + Web Worker `0`-dep `< 6 KB` gzip (tam giác `[0,5,17]` → `256×256` + `Gaussian 5×5` / `Black-Hat 15×15` / `Otsu` cho chỉ tay; `192×192` → `CLAHE` → `Sobel 8×8` → `6-angle Gabor` → `Poincaré 3×3` cho vân tay).
- **Loại:** `vladmandic/human` (`381` ngày ngừng cập nhật) và `@techstark/opencv-js` (`12,68 MiB` quá nặng cho SPA).
- **Cổng khóa `audit_ephemeral_biometric_payload` đã kích hoạt ở CẢ backend (`engine/nhan_tuong/privacy.py`) lẫn frontend (`NhanTuongPanel.vue`):** từ chối mọi ảnh `base64`, `data:image/*`, `data:audio/*`, và mảng `landmarks`/`embedding`/`biometric_vector` thô (`478`/`21` điểm) trong JSON.
