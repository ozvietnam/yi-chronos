# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `b94ff999f`) · **Live `https://kinhdich.online`:** `assets/index-BiX3hwkn.js` (`BatTuPanel-COPcQx_b.js`, `HealthPanel-VKLpDBfY.js`, `LifeOverviewModal-XwXvkLwO.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`b94ff999f`)
- **`349` sách `content.md`** · **`297` PDF** trong `data/published` · **`292` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-BiX3hwkn.js`)
- **`62/62` điểm kiểm Bát Tự & Sức Khỏe XANH ĐỦ** (`FAIL=[]` — gồm `18/18` dấu hiệu mới: `HealthPanel` 3/3, `BatTuPanel` 11/11 + 2/2 Không rõ giờ + xuất `TKDX`/`THVX`, `LifeOverviewModal` 13/13 với `lifeoverview-holistic-v6/tkdx/thvx`, `27` nền và `6` `compat-*`).

## Đã gộp `main` (`b94ff999f`) — mốc `409` PR (PR tài liệu này chốt `410` PR luồng `yi-bat-tu`, `ADR-0052–0056`)
- **`#1893`, `#1894`:** đồng bộ mốc `405` + `LIVE 62/62` (`5b3551708`) và làm sạch `STEM_PROFILE`/`CAREER_BY_HANH`/`VAI` trong `engine/yi_wiki/life_overview.py` (`81ac5af88`).
- **`#1903`, `#1904` (`51/51` liên tiếp `ĐẠT 0/0/0`):** gỡ cụm `"gặp khắc dễ vỡ"` ở `hư_phù` (**`17/17`** mục glossary) & `thong_can.py:194` (`5ee932484`), làm mềm diễn đạt tương khắc & cảnh báo Nạp Âm ở `marriage_compat.py` (`b94ff999f`).

## Bước tiếp theo
1. Theo dõi `deploy.yml` / phiếu phối hợp liên trạm và rà soát lỗ hổng thật mới (zero filler).
