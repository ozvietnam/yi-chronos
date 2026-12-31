# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `d0443401b`) · **Live:** `7b3d8acd5` (`/assets/index-COjUBhU8.js`, đang xếp hàng deploy GHCR mới chứa `#801` P0 bản quyền) · **Tàu Gộp Mode A:** `allow_auto_merge=true`, `ci.yml` chống chạy trùng.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`d0443401b`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF 6/6 (`PUBLIC-DOMAIN`)** | **`115` sách có `content.md` (`72` chuẩn `PUBLIC-DOMAIN`, `43` non-PD)** · **`55` PDF** trong `data/published/` (`36` tệp nhúng Docker qua `25` dòng `COPY`, `#783` đã đổi `v8.0`) · **Bát Tự `v8.0` sạch `Menlo=0`, `/ToUnicode <>=0`, `265→0` ký tự vỡ (`#798`)** · *Lục Nhâm* vá sạch (`#790`), *Bell/Herder* vá sạch (`#782`), *Thanh Nang* (`#808`), *Trạch Kinh* (`#787`), *Linh Kỳ Kinh* (`#789`) | Gộp `#814` (`40/40` PDF tường minh, bỏ glob `nhan-tuong-*.pdf`), `#804` (*Linh Kỳ Kinh* bỏ lặp `1.`), `#809` (*Nghi Long Kinh*), `#810` (vá `test_w14` `#797` + *Hám Long* `#796`); xử lý P1 Pinyin `#815` & `#818` (`v9.0`) | `#782`, `#783`, `#787`, `#789`, `#790`, `#794`, `#798`, `#808` |
| **2. Wiki Kim Cương & Chuyên khảo** | **Tử Vi:** `79` chuyên khảo (`#803`) · **Bát Tự:** `24` chuyên khảo (`#799` Ch. `23` Tàng Can/Không Vong, `#802` Ch. `24` đang đính chính `#816`) · **Nhân Tướng:** `24` báo cáo (`#785`, `#788`, `#794`, `#800`) · **Bàn duyệt Atoms:** mở mù **`72.364/72.364`** atoms, sạch tím AI (`#781`) | Gộp `#816` (đính chính `46,30%` / `−0,01` điểm % `#802`), `#819` (cập nhật `9.099.894 B` `#803`), `#805` (12/12 Nhân Tướng), `#806` (2D:4D), `#812` (nền Ch. `23` trên UI Bát Tự) | `#781`, `#785`, `#788`, `#793`, `#794`, `#799`, `#800`, `#803` |
| **3. Bảo mật Bản quyền & Live `kinhdich.online`** | **`#801` đã gộp (`main`):** chặn khách `/list` (`72` PD), `/content` (`43/43` non-PD → `HTTP 403`), `/search` (`0` rò `Sachvui.Com`/`Ngô Tất Tố`/`Vũ Tài Lục`/`Campbell`) · **`#786`** (`Gia đạo 429` + `Escape`/`role="dialog"`) · **`#795`** (`Ca 304f` sạch Markdown search) · **Live:** `robots.txt`/`sitemap.xml`/`/` đều `200` (`~0,20s`) | Gộp `#807` (khóa `passages` `/api/yi-wiki/search` + `9` route đọc `/api/yi-lexicon/restored/*`) & `#811` (khóa `/figures`, `/api/yi-wiki/figures`, `/passages`, `/authors/{id}`) + `#758` (`95→1,5ms`, `Ca 304e`), rồi **deploy live & đo sống khép trọn P0 bản quyền + Ca 304** | `#786`, `#795`, `#801` |
| **4. Kiểm định & Hạ tầng (`319` cổng)** | **`tests/gate_files.txt = 319`**, **`EXPECTED_FILES = 319`** (`#723` Wave 18 + `#781` Bàn duyệt Atoms) | Kéo xanh lại `origin/main` ngay bằng `#810` (`test_w14` `#797`) và `#819` (`test_dot215` `#803`); tiếp tục chờ tác giả vá `#779/#791/#792` | `#723`, `#781`, `#783` |

## 📚 Khoá bản quyền cứng

- Giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `43/115` sách non-PD đã khóa cứng phía API (`#801`); đang khóa tiếp tầng `wiki.sqlite3`/`yi-lexicon`/`/figures` (`#807`, `#811`).

## ✅ Chặng mới gộp (`#769–#808`)
- [x] **Vách bản quyền & UX:** `#801` (P0 restored-books), `#786` (`Gia đạo 429` + modal a11y), `#795` (`Ca 304f` snippet), `#775` (`ThanSoPanel 429`), `#781` (Bàn duyệt Atoms `72.364/72.364` + bỏ tím AI), `#793` (nền Khuyết Ngũ Hành `518.400` lá).
- [x] **PDF & Học thuật:** `#782` (Bell/Herder), `#783` (Docker per-line COPY `v8.0`), `#785` (*Mantegazza 1890*), `#787` (*Trạch Kinh*), `#788` (2D:4D), `#789` (*Linh Kỳ Kinh*), `#790` (*Lục Nhâm* errata), `#794` (*Linh Khu*), `#798` (*Bát Tự v8.0* sạch `Menlo`), `#799` (Ch. `23`), `#800` (đồng bộ 11 Nhân Tướng), `#808` (*Thanh Nang Tự · Áo Ngữ & Tố Thư*).

## 🟢 0 mục chờ CEO (đã đóng băng toàn bộ ngày 30/12/2026)

## ⏭️ Việc tiếp theo
1. **Gộp ngay khi CI xanh (`12` PR đã `ĐẠT`):** `#807`, `#811`, `#810`, `#819`, `#814`, `#816`, `#804`, `#805`, `#806`, `#809`, `#812` + **`#758`** (`1,52 ms`, chờ kiểm định).
2. **Deploy live & đo sống `https://kinhdich.online`:** xác nhận `/content` non-PD `403`, `/list` `72` PD, `/search` `0` rò & sạch Markdown, `/api/yi-wiki/search` `passages=[]`, `Bát Tự v8.0` `Menlo=0`, mời tái kiểm khép trọn P0 bản quyền & `Ca 304`.
3. **Chặn gộp tới khi sửa sạch:** `#779`, `#791`, `#792` (Wave 20–22), `#815` (P1 `/ToUnicode` Pinyin tr.9), `#817`/`#818` (đang kiểm toán).
