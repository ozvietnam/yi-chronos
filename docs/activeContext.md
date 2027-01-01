# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `14a2bbc15`) · **Live `https://kinhdich.online`:** `assets/index-Znn8xfs-.js` (`HealthPanel-r3-3X3JA.js`, `BatTuPanel-CH8jklq9.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`14a2bbc15`)
- **`335` sách `content.md`** · **`283` PDF** trong `data/published` · **`278` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-Znn8xfs-.js`)
- **`57/57` điểm kiểm Bát Tự & Sức Khỏe XANH ĐỦ** (`FAIL=[]` — gồm `HealthPanel-r3-3X3JA.js` 3/3, `BatTuPanel-CH8jklq9.js` 11/11, `LifeOverviewModal` 10/10, `27` nền và `6` `compat-*`).
- Chờ `deploy.yml` rollout `#1817` (`battu-nh-year-plain`, `battu-nh-day-plain`) → **`59/59`**.

## Đã gộp `main` (`14a2bbc15`) — mốc `394` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1773`, `#1779`, `#1784`, `#1805`:** đóng trọn **4/4 chốt múi giờ quốc tế & đường đổi ngày** (`holistic_verifier.py`, `cast.py:96` giữ `ADR-0040 birth_mien`, `api/bat_tu_holistic.py`, mặc định `lon_deg=None`).
- **`#1816`, `#1817`, `#1824`, `#1829` (`36/36` liên tiếp `ĐẠT 0/0/0`):** làm sạch `10/10` mục từ điển tầng 1 (`concept_glossary.py`), hiện hành nạp âm Không rõ giờ trên `BatTuPanel.vue`, làm sạch `THAP_THAN_MEANING`/`THAP_THAN_FAMILY` + `batTuMau.json`.

## Bước tiếp theo
1. Đóng P3 `#1829` (`THAP_THAN_FAMILY["Chính Quan"]` → `"Bạn đời / cấp trên"`).
2. Xác minh **`59/59` xanh sống** sau rollout `#1817`.
