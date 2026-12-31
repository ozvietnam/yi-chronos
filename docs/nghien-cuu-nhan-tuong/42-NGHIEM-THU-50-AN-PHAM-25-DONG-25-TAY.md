# Báo cáo 42 — Nghiệm thu mốc **`50/50` ấn phẩm** (`25` Đông · `25` Tây · `603` tr A5 · `19.099.967 B` · `353` chương)

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ số liệu và mã gộp dưới đây được đối chiếu trực tiếp trên nhánh chính `origin/main` (`e056c47c5`) và xác minh trực tuyến trên **`https://kinhdich.online`** (ngày 01/01/2027).

## 1. Tổng hợp quy mô kệ sách `50/50` đã nối đồng bộ

| Chỉ số | Mốc `40/40` (Báo cáo 41) | Mốc `50/50` hiện tại | Biến động |
|---|---:|---:|---:|
| Số ấn phẩm đã nối đầy đủ | 40 (`20` Đông · `20` Tây) | **50 (`25` Đông · `25` Tây)** | +10 (+5 cặp) |
| Tổng trang A5 PDF (`fitz`) | 523 | **603** | +80 tr A5 |
| Tổng dung lượng PDF thật | 16.300.139 B | **19.099.967 B** (`18,22 MiB`) | +2.799.828 B |
| Tổng chương chuyên khảo | 293 | **353** | +60 chương |
| Cặp đối chiếu Đông–Tây | 20 | **25** (`EastWestBridgeCard.vue`, tìm không dấu + chuyển cặp) | +5 cặp |
| Câu tự kiểm nhanh (`MythCheckQuiz.vue`) | 30 (`2×15`) | **36** trên `main` (`→ 40` tại `#1277`) | +6 câu |
| Câu đọc mẫu 5 giây (`VoiceReadingPrompts.vue`) | 7 | **11** (kèm nhịp SVG 7 cột, thanh nghỉ `0.85`) | +4 câu |
| Tổng PDF nhúng tường minh trong `Dockerfile` | 98 | **108** (`0` glob) | +10 PDF |

- **Xác minh trực tuyến (`https://kinhdich.online`):** `GET /api/library/restored-books/<id>/export-pdf` đã xác nhận **`40/40` ấn phẩm byte-exact (`16.300.139 B`)** cộng thêm **`#41`** (*Lễ Ký · Khúc Lễ Thượng*, `314.506 B`) = **`41` PDF trực tuyến** khớp từng byte; gói giao diện `NhanTuongPanel-C_QZGsji.js` sạch **`0` vết rò rỉ** mã máy hay thuật ngữ nội bộ. (Chuỗi `#1231–#1271` đang nối tiếp triển khai qua Coolify.)

## 2. Mười ấn phẩm bổ sung từ `40/40 → 50/50` (cặp `#21` → `#25`)

| # | Ấn phẩm (`data/published/`) | Nguồn gốc trước 1912 | Trang A5 | Byte | Gói `index_12_tang.json` | Chương |
|---:|---|---|---:|---:|---|---:|
| 41 | `nhan-tuong-le-ky-khuc-le-v1.0.pdf` | *Lễ Ký · Khúc Lễ Thượng* (Wikisource) | 8 | 314.506 | `nhan-tuong-le-ky-khuc-le-pd` | 6 |
| 42 | `nhan-tuong-montaigne-1877-v1.0.pdf` | *Montaigne · Diện Mạo* (Cotton dịch, 1877) | 8 | 241.566 | `nhan-tuong-montaigne-1877-pd` | 6 |
| 43 | `nhan-tuong-luan-ngu-huong-dang-v1.0.pdf` | *Luận Ngữ · Hương Đảng Đệ Thập* (Wikisource) | 8 | 311.351 | `nhan-tuong-luan-ngu-huong-dang-pd` | 6 |
| 44 | `nhan-tuong-bacon-1909-v1.0.pdf` | *Francis Bacon · Essays* (Harvard Classics, 1909) | 8 | 243.265 | `nhan-tuong-bacon-1909-pd` | 6 |
| 45 | `nhan-tuong-mengzi-tan-tam-v1.0.pdf` | *Mạnh Tử · Tận Tâm Thượng* (Wikisource) | 8 | 318.670 | `nhan-tuong-mengzi-tan-tam-pd` | 6 |
| 46 | `nhan-tuong-marcus-aurelius-1876-v1.0.pdf` | *Marcus Aurelius · Suy Tưởng* (Long dịch, 1876) | 8 | 261.544 | `nhan-tuong-marcus-aurelius-1876-pd` | 6 |
| 47 | `nhan-tuong-le-ky-thieu-nghi-v1.0.pdf` | *Lễ Ký · Thiếu Nghi* (Wikisource) | 8 | 314.504 | `nhan-tuong-le-ky-thieu-nghi-pd` | 6 |
| 48 | `nhan-tuong-epictetus-1877-v1.0.pdf` | *Epictetus · Tự Chủ* (Long dịch, 1877) | 8 | 242.217 | `nhan-tuong-epictetus-1877-pd` | 6 |
| 49 | `nhan-tuong-le-ky-tri-y-v1.0.pdf` | *Lễ Ký · Tri Y* (Wikisource) | 8 | 309.679 | `nhan-tuong-le-ky-tri-y-pd` | 6 |
| 50 | `nhan-tuong-seneca-1889-v1.0.pdf` | *Seneca · Tâm An* (Stewart dịch, 1889) | 8 | 242.526 | `nhan-tuong-seneca-1889-pd` | 6 |

## 3. Chuỗi PR vừa gộp (mốc **191/191** `decisions/0051` · **199** tổng)

| PR / Commit | Nội dung |
|---|---|
| `#1223` (`b0691b837`) | Tăng tương phản thanh nghỉ nhịp thở giọng đọc `VoiceReadingPrompts.vue` (`0.7 → 0.85`). |
| `#1226` (`92313f91b`) | Thêm **#41 *Lễ Ký · Khúc Lễ Thượng*** (`8 tr A5`, `314.506 B`, `6` ch · `99` PDF). |
| `#1230` (`c7da4fef8`) | Báo cáo 41 nghiệm thu mốc `40/40` (`20Đ · 20T · 523 tr A5 · 293 ch`). |
| `#1231` (`822ec7019`) | Thêm **#42 *Montaigne · Diện Mạo (1877)*** (`8 tr A5`, `241.566 B`, `6` ch · **`100` PDF**). |
| `#1237` (`bf39cf57c`) | Cặp **#22**: *Luận Ngữ · Hương Đảng* (#43) + *Francis Bacon · Hài Hòa 1909* (#44 · `102` PDF). |
| `#1238` (`4ce7624d9`) | Mở rộng `MythCheckQuiz.vue` `30 → 36` câu (`14 Đúng / 22 Không đúng`, cặp `#21–#23`). |
| `#1239` (`027c32a80`) | Mở rộng `VoiceReadingPrompts.vue` `7 → 9` câu (*Khúc Lễ an định*, *Hương Đảng ôn hòa*). |
| `#1241` (`02f95a491`) | Tìm kiếm không dấu `foldVi.js`, nút `Xóa` & chuyển cặp trước/sau trên `EastWestBridgeCard.vue`. |
| `#1247` (`386e4ed1e`) | Cặp **#23**: *Mạnh Tử · Tận Tâm* (#45) + *Marcus Aurelius 1876* (#46 · `104` PDF). |
| `#1254` (`2b66fa26a`) | Cặp **#24**: *Lễ Ký · Thiếu Nghi* (#47) + *Epictetus · Tự Chủ 1877* (#48 · `106` PDF). |
| `#1256` (`9201f173c`) | Nối trọn `46/46` (`23Đ · 23T · 571 tr A5 · 329 ch · 23 cặp`) & tìm sâu trong trích dẫn. |
| `#1263` (`28ee7d336`) | Cặp **#25**: *Lễ Ký · Tri Y* (#49) + *Seneca · Tâm An 1889* (#50 · **`108` PDF**). |
| `#1269` (`7099711bf`) | Mở rộng `VoiceReadingPrompts.vue` `9 → 11` câu (*Tri Y tín ngôn*, *Seneca chậm nhịp*). |
| `#1271` (`e056c47c5`) | Nối trọn **`50/50`** (`25Đ · 25T · 603 tr A5 · 19.099.967 B · 353 ch · 25 cặp`). |

## 4. Lộ trình kế tiếp (`50/50 → 60/60`)

- **Đang chờ CI (đều đã kiểm toán độc lập ĐẠT 0 P0 · 0 P1 · 0 P2):**
  - `#1272`: cặp **#26** (*Lễ Ký · Nho Hạnh* #51 + *Cicero · Phong Thái 1892* #52 · `110` PDF).
  - `#1274`: nút **Xóa** (`44px`) & bộ đếm `aria-live="polite"` trên `ClassicalMonographShelf.vue`.
  - `#1277`: mở rộng `MythCheckQuiz.vue` `36 → 40` câu (`16 Đúng / 24 Không đúng`, phủ kín 25 cặp).
- **Đã tiền kiểm toán ĐẠT cục bộ (chờ lần lượt mở PR giữ trần `<= 5` PR mở):**
  - Cặp **#27** (*Lễ Ký · Học Ký* #53 + *Quintilian · Cử Chỉ 1903* #54 · `112` PDF).
  - Cặp **#28** (*Luận Ngữ · Vi Chính* #55 + *Aristotle · Thói Quen 1898* #56 · `114` PDF).
  - Cặp **#29** (*Mạnh Tử · Cáo Tử* #57 + *William James · Thư Giãn 1900* #58 · `116` PDF).
  - Cặp **#30** (*Luận Ngữ · Học Nhi* #59 + *Emerson · Phong Thái 1908* #60 · **`118` PDF**).
