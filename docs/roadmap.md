# 🗺️ Roadmap — YI-Chronos (Tổng 12 môn)

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-02 (`origin/main` @ `ca9890f66`) · **Live `https://kinhdich.online`:** **Wave 55** (`b25576663`, `assets/index-C6LtfuIY.js`, **`713` sách PD công khai**, `5/5` container healthy). **`origin/main`:** `EXPECTED_FILES = 545`, `INVARIANT = 2` (`_dep_require_`).

## 🎯 Bảng đích 4 trụ (`decisions/0052–0062`)

| Trụ đích | Trạng thái đo thật (`Wave 55` / `index-C6LtfuIY.js`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Kho sách PD (`713` live)** | **`713` sách PD công khai** qua `/api/library/restored-books/list` (`+6` từ `#2192`, `W205–W214`); chỉ mục `FTS5` `< 300ms` (`#2158`) | Gộp `W215` (`#2201`), `W216` (`#2206`), `W217` (`#2212`) và `FTS5 v5` (`#2187`) | `#2150`, `#2158`, `#2192`, `#2187`, `#2201`, `#2206`, `#2212` |
| **2. Mặt tiền Ba Không (`0059–0062`)** | Live `0` `YiHermesChat`, `0` `Ví xu`, `0` `Hỏi chuyên gia`; đủ `TriKyContextCard`, `InlineStoryBridge`, `TietKhiGreetingCard`, `Tang8BatteryAlertCard`, `GlobalBookSourceModal`, `BonTheKetQua`, `Hồ sơ Tri Kỷ`, `Gương Bản Ngã`; `PATCH /api/auth/my/persons/1/layer` guest = `401` (`#2165`) | Đưa `#2207` (`GieoDuyen`/`DeepReading` `0` xu) & `#2208` (`TuHoaPhaiChon`/`ChieuDomKinh`/`DocSauMuoiPhan` `0` xu) lên Wave 56 | `#2160`, `#2162`, `#2164`, `#2165`, `#2168`, `#2182`, `#2188`, `#2193`, `#2207`, `#2208` |
| **3. Chất lượng học thuật & di động** | `than-so/report-pdf` & `compatibility-pdf` **`200 %PDF-`** (`#2176`); `/than-so/cast` sạch `Minor` & `keywords_vi` (`#2189`); `#2199` (Balliett `archetype_vi`/`colors_vi`) & `#2202` (Xông Đất `luu_y_hinh_hai` + fallback `colors_vi`) đã gộp; mobile `360px` (`#2191`), `trach-nhat` ↔ `auspicious-day` khớp `2027-02-04/05` | Đưa `#2198` (Thiết Bản `#10445`), `#2200` (Tam Thức `O(N)`), `#2209` (`Health`/`Eclipse`/`GPS`), `#2210` (`DongY` `**`), `#2213` (18 chữ Phồn thể + Kỳ Môn `gpan` + `Bảng Bao Hàm`) lên Wave 56 | `#2176`, `#2186`, `#2189`, `#2191`, `#2198–#2200`, `#2202`, `#2209`, `#2210`, `#2213` |
| **4. Kiểm định & hạ tầng** | `EXPECTED_FILES = 545 == GATE = 545` (`#2197`), `INVARIANT = 2`, `auth/me` `private, no-store`, `llms.txt=200`, `og-tet-2027.png=200`; `Ca 400` Wave 54 đạt `5/8` cổng `0062` | Chờ `oz-kiem-dinh` mở **Ca 401** trên Wave 55; giữ `gate_files == EXPECTED_FILES` mỗi lần gộp `W215–W217` | `#2151`, `#2179`, `#2197`, `scripts/ci/gate.sh` |

## 📚 Tổng quan 12 môn trên `kinhdich.online`

| Nhóm môn | Trạng thái nổi bật (`Wave 55`) | Trọng tâm kế tiếp (`Wave 56`) |
| :--- | :--- | :--- |
| **Tử Vi & Đẩu Quân** | `Omakase 5 Sao BonTheKetQua` (`#2193`), cỡ chữ `56+` (`#2183/#2194/#2195`), OCR `vãn niên` / `vợ chồng` (`#2186`) | Gộp `#2208` (`TuHoaPhaiChon`, `ChieuDomKinh`, `DocSauMuoiPhan` `0` xu) |
| **Bát Tự & Đông Y** | Cá nhân hóa `luan_giai` (`#2177`), `nganh-nghe-ngu-hanh-2027` (`#2171`), sạch `SP_*` cơ bản | Gộp `#2209` (`lưng — hành thủy`), `#2210` (gỡ `**` JSON prose), `#2213` (18 chữ Phồn thể `glossary`) |
| **Kỳ Môn, Đại Lục Nhâm & Thái Ất** | Hợp nhất `TruyXuat3LopDrawer` (`#2185`), `0` Hán/từ thô Tầng 1 | Gộp `#2200` (`don_loai` Niên Gia + `stripHan O(N)`), `#2213` (9 sao `gpan` + `.km-hero-meta`) |
| **Hà Lạc, Hoàng Cực, Mai Hoa, Lục Hào** | Lục Hào `0/4.096` lệch biến quẻ & `41/41` Lục Thú (`#2152`); `nhl_giang: null` cố ý giữ bản quyền (Đợt 437) | Rà tiếp nhãn Anh/huấn luyện trên `LucHaoResultPage` |
| **Gieo Duyên, Nhân Tướng, Thần Số** | `TriKyContextCard` + `Tang8BatteryAlertCard` + `TietKhiGreetingCard` (`#2182/#2188`); `than-so` PDF `200 %PDF-` | Gộp `#2207` (`GieoDuyen`/`DeepReading` `0` xu), `#2213` (`Bảng Bao Hàm`), vá `.ts-hero-glow` |
| **Phong Thủy & Thiết Bản** | Xông Đất/Xuất Hành `360px` (`#2191`), `trach-nhat` ↔ `auspicious-day` đồng nhất | Gộp `#2198` (`#10445 从夫贵` + 33 câu dịch nhầm); `#2202` lên Wave 56 |
| **Thư viện PD & Yi Wiki** | **`713` sách PD live** (`#2192`), `/locate` `85–139ms` (`#2158`) | Gộp `#2187` (`FTS5 v5`), `#2201/#2206/#2212` (`W215–W217`), bỏ dấu tìm kiếm `Tu Vi` |

## 🔒 Khóa bản quyền cứng

- Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*, giữ khóa `thiet-ban-than-so` (`403`), chặn `ha-lac-xuan-cang` trong `engine/yi_wiki/store.py` (`#1085`), giữ `nhl_giang: null` (Đợt 437 / `#2028`). *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`).

## 🟢 0 mục chờ CEO · ⏭️ Việc tiếp theo
1. Theo dõi CI xanh & gộp **11 PR đã `ĐẠT`**: `#2187`, `#2198`, `#2200`, `#2201`, `#2206`, `#2207`, `#2208`, `#2209`, `#2210`, `#2212`, `#2213` (đồng bộ `EXPECTED_FILES` sau mỗi lô `W215–W217`).
2. Phối hợp đội bạn vá 3 P2 của `#2178` (`TamSuSauTheCard`: `new RegExp(`, `tzinfo` ngoài 1943–1975, A11y `aria-labelledby` + `Escape`).
3. Theo dõi **Ca 401** (`oz-kiem-dinh`) trên `Wave 55` (`assets/index-C6LtfuIY.js`) và đẩy **Wave 56** sau khi chốt loạt PR `ĐẠT`.
4. Dọn tồn đọng sau Wave 56: bỏ dấu tiếng Việt ở `book_search_index.py` (`q=Tu Vi`), `.ts-hero-glow` trong `ThanSoPanel.vue`, và chuỗi passthrough `xu` backend (`api/main.py:4299,4344`, `engine/cross_paradigm/service.py:227`).
