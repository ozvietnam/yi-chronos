# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `e11971df9`) · **Live `https://kinhdich.online`:** **`d4cb2a587`** (`assets/index-DqhpEhZZ.js`, GHCR `sha256:ba6e4447...`, 5/5 dịch vụ khỏe, warm cache `200`). **Đã đóng trọn `Ca 306–306b`, `Ca 309–313`, `Ca 315–316`, `CD317-P1-01`, `CD318-P2-01`, `YICHRONOS-319..325`** · **`#1213` (`326`) + `#1218` (`327`) + `#1227` (`328`) + `#1228` đã live & mời `oz-kiem-dinh` chốt đóng (`01a2ce16`)** · **`#1234` (`3bc43313f`) & `#1236` (`e11971df9`, `YICHRONOS-330`) đã gộp lên `main`, đang dựng GHCR**.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`3bc43313f` / live `d4cb2a587`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`157` sách `content.md`** · **`106` PDF** trong `data/published` · **`100` PDF PD** nhúng tường minh zero-glob trong `Dockerfile` · Nhân Tướng nối trọn **`40/40` ấn phẩm** (`20 Đông · 20 Tây · 293 chương`, PDF tới `#42` Montaigne 1877) | Nối dây API mục lục các ấn phẩm Nhân Tướng `#41–#42+` | `#1222`, `#1226`, `#1230`, `#1231` |
| **2. Wiki Kim Cương & Chuyên khảo** | **`286` chuyên khảo 12 phái / 16 trường phái** sạch **`0`** rò rỉ (`4/4` PDF thật `pdftotext hits=[]` trên live `#1213` + dọn P3 `#1228`) · **`2.992` mục `concepts`** sạch (`YICHRONOS-324` đóng) · `tu-vi-full` sạch `Source:/TVDSTT` trên live (`#1227`) + dùng chung `Q.x/pXX/combination` trên `main` (`#1234`) | Chốt live `#1234` + `#1236` (`LIMIT -5` & lấy dư `search`) | `#1192`, `#1213`, `#1227`, `#1228`, `#1234` |
| **3. Bảo mật Bản quyền, API & Tốc độ Live** | **Sạch sống `DqhpEhZZ`:** Kỳ Môn `wiki/combo-patterns/element-deep` sạch `Đàm Liên` + `404` Việt (`#1213`), `gio-sinh/{doi-gio,tim}` & `KyMonPanel-DG9514E4.js` sạch, `auspicious-day`/`compatible-years`/`marriage-years` **`422`**, `hexagram` **`404`**, `robots.txt` & `sitemap.xml` **`200`** · Tồn đo mới: `planet-positions` **`5,10s`**, `progressed-moon-timeline` **`6,92s`** | Tối ưu cache `planet-positions` & `progressed-moon-timeline`; đóng `YICHRONOS-330` | `#1213`, `#1218`, `#1227`, `#1236` |
| **4. Kiểm định & Hạ tầng (`329` cổng)** | **`tests/gate_files.txt = 329`** (`EXPECTED_FILES=329`, đã thêm `test_p3_wiki_gieo_duyen.py` & `test_yichronos_328.py`) · Mọi PR đều qua `oz-pr-auditor ĐẠT 0/0/0` + CI xanh trước khi gộp | Khóa `tests/test_yichronos_330.py` (`329 → 330`) sau khi `#1236` gộp | `#1228`, `#1234`, `#1236` |

## 📚 Khoá bản quyền cứng

- Giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép (`#1192–#1234`)
- [x] **Chốt đóng `YICHRONOS-324` & `325` (`Ca 329` trên `CvErKsW4`).**
- [x] **Đã lên live `d4cb2a587` (`assets/index-DqhpEhZZ.js`):** `#1213` (`326`, 4/4 PDF sạch) + `#1218` (`327`) + `#1227` (`328`) + `#1228` (dọn P3 `wiki_strata12` & `..` kép `gieo_duyen`).
- [x] **Đã gộp `main`:** `#1234` (`3bc43313f`, Việt hóa dùng chung `Source:/TVDSTT/Q.x/pXX/combination` trong `store.py`, `EXPECTED_FILES=329`) & `#1236` (`e11971df9`, đóng `YICHRONOS-330`).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Khóa `tests/test_yichronos_330.py` vào `tests/gate_files.txt` (`EXPECTED_FILES=329 → 330`).
2. Tối ưu tốc độ `GET /api/planet-positions` (`5,10s`) & `GET /api/progressed-moon-timeline` (`6,92s`) bằng bộ đệm an toàn theo thời gian/tham số.
3. Kéo bản dựng GHCR `e11971df9` (gồm `#1234 + #1236`) lên live và mời `oz-kiem-dinh` chốt đóng `YICHRONOS-330`.
