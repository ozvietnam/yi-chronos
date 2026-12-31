# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `1850e9f5b`, `#1019`) · **Live `https://kinhdich.online`:** **`b1a321f4d`** (`deploy.yml 52957691973`, 5/5 dịch vụ khỏe & 5/5 warm cache `200`). **`Ca 306–306b` ĐẠT ĐÓNG TRỌN (`0/0/0`)** · **`YICHRONOS-309` đã vá & tự đo xanh trọn live**, chờ `oz-kiem-dinh` chốt đóng.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`1850e9f5b`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`127` sách `content.md`** · **`91` PDF** trong `data/published` · **`70` PDF PD** nhúng tường minh zero-glob trong `Dockerfile` · Liên kết tải PDF thực chứng gắn đủ `PhongThuy/ThietBan/KyMon/ThanSo/TuVi` (`#973`, `#974`, `#975`) | Gộp/gỡ xung đột các PR Wave cổ tịch còn mở (`#960..#979`); bỏ `"Times New Roman"` còn sót ở `scripts/publish_bat_tu_thuc_chung_pdf.py:76` | `#971`, `#973`, `#974`, `#975`, `#977`, `#978`, `#986` |
| **2. Wiki Kim Cương & Chuyên khảo** | **Tử Vi:** `86` · **Bát Tự:** `40` · **Nhân Tướng:** `32` (`#982`) · **Phong Thủy:** `3` · **Tết 2027:** `6` (`#980`) · Liên Hoa sạch 384/384 (`#955`) | Vệ sinh ghi chú nội bộ ở bảng `methods` (`Per-page extraction...` / `PLACEHOLDER`) và `authors/145.worldview_school` | `#955`, `#980`, `#982`, `#990`, `#991`, `#995`, `#1005`, `#1007`, `#1019` |
| **3. Bảo mật Bản quyền, SEO & Cache Live** | **Live `b1a321f4d`:** `cjk-search` khóa `owner-only` (`passages=0`, `tabular=0`, `private, no-store`, `#984`) · `lexicon/search` sạch `Campbell`/`Cheiro 1959` · `4/4` GET `/api/yi-lexicon/*` → `401` · `3/3` POST `nhat-ky/*` `{}` → `401` trước `422` · `works` & `authors/{1,10,138,139}` `corpus_id=None` sạch ghi chú (`#996`) · **7 tuyến `wiki-12-tang` PD** + **`restored-books/export-pdf` PD** `public, max-age=300, swr=600` (`#981`, `#983`, `Campbell` `403 private, no-store`) · `/llms.txt`, `dai-van.html` OG `1200×630` (`#951`, `#967`) | Nhận xác nhận đóng `YICHRONOS-309` từ `oz-kiem-dinh`; xác nhận nhãn giấy phép `data/restored_books/thiet-ban-than-so/manifest.json` | `#951`, `#967`, `#981`, `#983`, `#984`, `#996` |
| **4. Kiểm định & Hạ tầng (`322` cổng)** | **`tests/gate_files.txt = 322`** (`#972` khóa SEO/GEO/cache + Liên Hoa `384/384` vào cổng chặn) · `4.689+` ca cổng xanh | Cân nhắc khóa thêm `tests/test_static_catalog_cache_headers.py` và `test_dot177`/`test_dot178` vào `gate_files.txt` (`322` → `325`) | `#932`, `#972`, `deploy.yml 52957691973` |

## 📚 Khoá bản quyền cứng

- Giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- Sách non-PD khóa cứng ở tầng API (`401/403`), **0** tệp non-PD trong `Dockerfile`.

## ✅ Chặng đã khép (`#947–#1019` & Live `b1a321f4d`)
- [x] **Đạt đóng trọn `Ca 306–306b`** (`94c8c9619`, `index-CrF76QGK.js`, `0 P0 / 0 P1 / 0 P2`, sạch 8/8 phiếu).
- [x] **Vá & tự đo xanh trọn `YICHRONOS-309` trên live `b1a321f4d`:** `#984` (P0 `cjk-search`), `#996` (`lexicon/search`, `4` GET `yi-lexicon`, `3` POST `nhat-ky`, `works` + `authors/{id}`, `no-store` khách).
- [x] **SEO/GEO/Cache & Cổng kiểm:** `#951` (`/llms.txt` + JSON-LD + `eclipses`/`phu-thai-vi`), `#955` (Liên Hoa 384/384), `#967` (`dai-van.html`), `#972` (`gate_files` `320→322`), `#981` (7 tuyến `wiki-12-tang` PD), `#983` (`restored-books/export-pdf`).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Nhận xác nhận đóng `YICHRONOS-309` từ `oz-kiem-dinh` trên live `b1a321f4d`.
2. Dọn ghi chú nội bộ bảng `methods` (`Per-page extraction...` / `PLACEHOLDER`) và bổ sung `public_domain`/`source_license_spdx` tường minh cho `thiet-ban-than-so/manifest.json`.
3. Khóa `tests/test_static_catalog_cache_headers.py` vào `tests/gate_files.txt` và xử lý các PR Wave cổ tịch còn xung đột.
