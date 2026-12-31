# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `69367c4c3`) · **Live:** `7b3d8acd5` (`/assets/index-COjUBhU8.js`, `deploy.yml` đang dựng GHCR mới chứa `#801` + `#807`!) · **Tàu Gộp Mode A:** `allow_auto_merge=true`, `ci.yml` chống chạy trùng.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`69367c4c3`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF 6/6 (`PUBLIC-DOMAIN`)** | **`115` sách có `content.md` (`72` chuẩn `PUBLIC-DOMAIN`, `43` non-PD)** · **`56` PDF** (`#813` nhúng `40` PDF vào Docker, vẫn còn glob `nhan-tuong-*.pdf`) · **Bát Tự `v8.0` sạch `Menlo=0`, `/ToUnicode <>=0`, `265→0` ký tự vỡ (`#798`)** · *Lục Nhâm* (`#790`), *Bell/Herder* (`#782`), *Linh Kỳ Kinh* bỏ lặp `1.` (`#804`), *Thanh Nang* (`#808`), *Nghi Long* (`#809`) | Gộp `#814` (`40/40` tường minh, bỏ glob), `#810` (vá `test_w14` `#797` + *Hám Long* `#796`); đợi sửa P1/P2 `#815`, `#817`, `#818` (`v9.0`), `#820`, `#823` | `#782`, `#783`, `#790`, `#798`, `#804`, `#808`, `#809`, `#813` |
| **2. Wiki Kim Cương & Chuyên khảo** | **Tử Vi:** `79` chuyên khảo (`#803`) · **Bát Tự:** `24` chuyên khảo (`#799` Ch. `23` + UI `#812`; `#802` Ch. `24` đang đính chính `#816`) · **Nhân Tướng:** `24` báo cáo (`#785`, `#788`, `#794`, `#800`, thẻ 2D:4D `#806`) · **Bàn duyệt Atoms:** mở mù **`72.364/72.364`**, sạch tím AI (`#781`) | Gộp `#816` (`46,30%` / `−0,01` điểm %), `#819` (`9.099.894 B`), `#821` (Ch. `25`); xử lý P2 `#805` (tên *Mantegazza*), kiểm toán `#824`/`#825` | `#781`, `#799`, `#800`, `#803`, `#806`, `#812` |
| **3. Bảo mật Bản quyền & Live `kinhdich.online`** | **`#801` + `#807` đã gộp (`main`):** chặn `/list` (`72` PD), `/content` (`43/43` non-PD → `403`), `/search` (`0` rò), `/api/yi-wiki/search` (`passages=[]`), `9` route đọc `/api/yi-lexicon/restored/*` (`401/403`) · **`#786`** (`Gia đạo 429` + modal a11y) · **`#795`** (`Ca 304f` sạch Markdown) · **Live:** `/`, `robots.txt`, `sitemap.xml` đều `200` (`~0,20s`, gzip bật) | Gộp `#811` (khóa `/figures` + `/api/yi-wiki/{figures,passages,authors}`), **`#758`** (chờ tái kiểm delta `2968ebd3`, `1,52 ms`), rồi **deploy live & đo sống khép trọn P0 bản quyền + Ca 304** | `#786`, `#795`, `#801`, `#807` |
| **4. Kiểm định & Hạ tầng (`319` cổng)** | **`tests/gate_files.txt = 319`**, **`EXPECTED_FILES = 319`** (`#723` Wave 18 + `#781` Bàn duyệt Atoms) | Kéo xanh `origin/main` ngay bằng `#810` (`test_w14`) & `#819` (`test_dot215`); chờ tác giả vá `#779/#791/#792` | `#723`, `#781`, `#783`, `#813` |

## 📚 Khoá bản quyền cứng

- Giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `43/115` sách non-PD đã khóa cứng tầng `restored-books` (`#801`), `yi-wiki/search` & `yi-lexicon/restored/*` (`#807`); đang khóa nốt `/figures` & `passages`/`authors` (`#811`).

## ✅ Chặng mới gộp (`#769–#813`)
- [x] **Vách bản quyền & UX:** `#801`, `#807`, `#786`, `#795`, `#775`, `#781`, `#793`, `#806` (2D:4D), `#812` (UI Ch. `23`).
- [x] **PDF & Học thuật:** `#782`, `#783`, `#785`, `#787`, `#788`, `#789`, `#790`, `#794`, `#798`, `#799`, `#800`, `#804`, `#808`, `#809`, `#813`.

## 🟢 0 mục chờ CEO (đã đóng băng toàn bộ ngày 30/12/2026)

## ⏭️ Việc tiếp theo
1. **Gộp ngay khi CI xanh (`6` PR đã `ĐẠT`):** `#810`, `#811`, `#814`, `#816`, `#819`, `#821`; chờ tái kiểm delta **`#758`** (`2968ebd3`).
2. **Deploy live & đo sống `https://kinhdich.online`:** xác nhận `/content` non-PD `403`, `/list` `72` PD, `/search` `0` rò & sạch Markdown, `/api/yi-wiki/search` `passages=[]`, `/figures` khóa, `Bát Tự v8.0` `Menlo=0`, mời tái kiểm khép trọn P0 & `Ca 304`.
3. **Chặn gộp tới khi sửa sạch:** `#779`, `#791`, `#792` (Wave 20–22), `#815` (P1 Pinyin tr.9), `#817` (P1 `test_w15`), `#818` (P1 toán `#802` trong `v9.0`), `#820` (3 lỗi toán Pháp 82/18), `#823` (P2 đếm `4→5` tr.8). *(Riêng `#805` đã `ĐẠT` @ `360c522c` kèm lưu ý P2 tên *Mantegazza*, đang chờ xử lý xung đột `#814`.)*
