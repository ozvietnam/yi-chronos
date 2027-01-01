# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `5932d45b7`) · **Live `https://kinhdich.online`:** `assets/index-BiX3hwkn.js` (`BatTuPanel-COPcQx_b.js`, `HealthPanel-VKLpDBfY.js`, `LifeOverviewModal-XwXvkLwO.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`5932d45b7`)
- **`343` sách `content.md`** · **`291` PDF** trong `data/published` · **`286` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-BiX3hwkn.js`)
- **`62/62` điểm kiểm Bát Tự & Sức Khỏe XANH ĐỦ** (`FAIL=[]` — gồm `18/18` dấu hiệu mới: `HealthPanel` 3/3, `BatTuPanel` 11/11 + 2/2 Không rõ giờ + xuất `TKDX`/`THVX`, `LifeOverviewModal` 13/13 với `lifeoverview-holistic-v6/tkdx/thvx`, `27` nền và `6` `compat-*`).

## Đã gộp `main` (`5932d45b7`) — mốc `405` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1860`, `#1862`, `#1863`:** đồng bộ mốc 400 (`d0324a396`), sửa 3 `datetime.now()` UTC + bỏ `logger.exception` ở Báo Mệnh PDF (`00fbe3f34`), dọn 4 đường `tong_cach_route.py` (`3a878f44e`).
- **`#1870`, `#1879`, `#1880` (`47/47` liên tiếp `ĐẠT 0/0/0`):** đổi lỗi thô `str(e)` sang `type(e).__name__` ở `ha_lac/cast.py` & `yi_wiki/luu_van.py`, gỡ ngôn từ phong kiến/phán sinh sản ở đủ 8 nhánh `nu_menh.py`, dọn 3 câu hù dọa ở `benh_thuoc_detector.py` & đóng P3 `#1863`.

## Bước tiếp theo
1. Tiếp tục quét/làm sạch câu chữ hiển thị (`life_overview.py` `STEM_PROFILE`/`VAI`) và rà soát lỗ hổng thật mới (zero filler).
