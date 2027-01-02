# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-02 (`origin/main` @ `ca9890f66`) · **Live `https://kinhdich.online`:** **Wave 55** (`b25576663`, `assets/index-C6LtfuIY.js`, **`713` sách PD công khai**, `5/5` container healthy). **`origin/main`:** `EXPECTED_FILES = 545`, `INVARIANT = 2`.

## Vừa lên live `Wave 55` (`b25576663` / `assets/index-C6LtfuIY.js`)
- **Đấu nối `0059–0062` & mặt tiền Ba Không:** `TriKyContextCard=1`, `InlineStoryBridge=1`, `TietKhiGreetingCard=1`, `Tang8BatteryAlertCard=1`, `GlobalBookSourceModal=1`, `BonTheKetQua=1`, `Hồ sơ Tri Kỷ=1`, `Gương Bản Ngã=2`, `YiHermesChat=0`, `Ví xu của tôi=0`, `Hỏi chuyên gia=0` (`#2165`, `#2182`, `#2188`, `#2193`).
- **Backend & bảo mật:** `PATCH /api/auth/my/persons/1/layer` guest = **`401`** (hết `405`), `GET /api/auth/me` `cache-control: private, no-store`, `GET /api/cross-paradigm/nganh-nghe-ngu-hanh-2027` = `200`, `llms.txt=200`, `og-tet-2027.png=200`.
- **Thần Số, PDF, lịch & thư viện:** `LIVE_BOOKS=713` (`#2192`), `than-so/report-pdf` & `compatibility-pdf` = **`200 %PDF-`** (`#2176`), `/than-so/cast` `minor_vi='Khát Tâm phụ'`, `kw0='biểu đạt'`, `leaks=[]` (`#2189`), `trach-nhat` ↔ `auspicious-day` khớp `2027-02-04/05` (`Thiên Hình` / `Chu Tước`).
- **Thông cổng CI:** `#2197` đồng bộ `EXPECTED_FILES = 545 == 545` (khắc phục 4 lượt deploy đỏ sau `#2192`); `#2191` (mobile `360px`), `#2186` (OCR `vãn niên`/`vợ chồng`), `#2185` (hợp nhất `TruyXuat3LopDrawer`), `#2177` (cá nhân hóa Bát Tự), `#2183/#2194/#2195` (`56+`), `#2180`, `#2184`, `#2196`.

## Đã gộp vào `main` chờ `Wave 56`
- `#2199` (`ca9890f66`): Việt hóa sạch 11 `archetype_vi` & 9 `colors_vi` trong `balliett_tone_color.json`.
- `#2202` (`7458ae3ac`): hiển thị nhãn `luu_y_hinh_hai` Xông Đất & dùng `colors_vi` (kèm fallback `[]`) ở Balliett Life Song.

## Hàng đợi `11` PR đã `ĐẠT` đang chạy `CI` (sẵn sàng gộp `Wave 56`)
- **Kho sách PD (`EXPECTED_FILES` `545→546+`):** `#2187` (`FTS5 v5`), `#2201` (`W215`), `#2206` (`W216`), `#2212` (`W217`).
- **P0 `0062` (`0` xu mặt tiền):** `#2207` (`GieoDuyenPanel` & `DeepReadingPanel`), `#2208` (`TuHoaPhaiChon`, `ChieuDomKinhPanel`, `DocSauMuoiPhan`).
- **P1/P2 từ `Ca 400` & kiểm toán:** `#2198` (Thiết Bản `#10445 从夫贵` + 33 câu dịch nhầm), `#2200` (Tam Thức `don_loai` + `stripHan O(N)`), `#2209` (`HealthPanel` `lưng — hành thủy`, `EclipsesPanel`, `GPSPanel`), `#2210` (Đông Y gỡ `**` JSON prose), `#2213` (18 chữ Phồn thể `glossary` + 9 sao Kỳ Môn `gpan` & `.km-hero-meta` + `Bảng Bao Hàm`).

## Đang chờ đội bạn & tồn đọng nhỏ
- `#2178` (`TamSuSauTheCard` `0062`): đã phản hồi 3 điểm P2 (`new RegExp(`, `tzinfo` ngoài 1943–1975, A11y `aria-labelledby` + `Escape`).
- Sau `Wave 56`: bỏ dấu tiếng Việt ở `book_search_index.py` (`q=Tu Vi`), `.ts-hero-glow` trong `ThanSoPanel.vue`, và thông điệp `xu` passthrough backend (`api/main.py:4299,4344`, `engine/cross_paradigm/service.py:227`).
