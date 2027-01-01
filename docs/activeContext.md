# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `a1c01dc5b`) · **Live `https://kinhdich.online`:** `assets/index-BkyK6IIj.js` (`BatTuPanel-B2B_TC2q.js`, `LifeOverviewModal-Cc78Ezom.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`a1c01dc5b`)
- **`317` sách `content.md`** · **`265` PDF** trong `data/published` · **`260` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-BkyK6IIj.js`)
- **`54/54` điểm kiểm Bát Tự Thực Chứng XANH ĐỦ** (`FAIL=[]` — gồm **`11/11` khối mới `BatTuPanel-B2B_TC2q.js`**, **`10/10` khối `LifeOverviewModal-Cc78Ezom.js`**, `27` nền và `6` `compat-*`; `#1751` `TKDX`/`THVX` đã lên sống).
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`a1c01dc5b`) — mốc `382` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1706`–`#1751`:** hoàn tất 4/4 miền đời sống, 12 canh giờ + rào y khoa, Báo cáo 10 mục I–VIII, Báo Mệnh PDF `0 + II + III–VI`, **`holistic_verifier v6`** + chip `TKDX`/`THVX` (`#1751`).
- **`#1755`–`#1762` (`24/24` liên tiếp `ĐẠT 0/0/0`):** đóng P3 `#1720` (`#1755`), docs `377` (`#1756`), chép `TKDX`/`THVX` 0 PII (`#1758`), giữ và gắn `plain_dual` ở `cau_noi_suc_khoe.py` (`#1761`) & `suc_khoe_sau.py` kèm khuyến cáo y khoa (`#1762`).

## Bước tiếp theo
1. Theo dõi CI & gộp `#1770` (`concept_glossary` 16/40 `plain_dual`) và `#1771` (`HealthPanel` hiện `plain_dual` Sức khỏe sâu & vai trung vận Cầu nối).
2. Xác minh các chỉ dấu mới trên `kinhdich.online` sau rollout `#1771`.
