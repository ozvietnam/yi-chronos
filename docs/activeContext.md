# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `14225721e`) · **Live `https://kinhdich.online`:** `assets/index-DmxP63jG.js` (`HealthPanel-BQAZgBlb.js`, `BatTuPanel-C52pYA7m.js`, `LifeOverviewModal-lc5w6ClT.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`14225721e`)
- **`325` sách `content.md`** · **`273` PDF** trong `data/published` · **`268` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-DmxP63jG.js`)
- **`57/57` điểm kiểm Bát Tự & Sức Khỏe XANH ĐỦ** (`FAIL=[]` — gồm **`3/3` khối mới `HealthPanel-BQAZgBlb.js`**, **`11/11` khối mới `BatTuPanel-C52pYA7m.js`**, **`10/10` khối `LifeOverviewModal-lc5w6ClT.js`**, `27` nền và `6` `compat-*`; `#1771` đã lên sống).
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`14225721e`) — mốc `388` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1770`–`#1772`:** gắn `16/40` `plain_dual` ở `concept_glossary.py` (`#1770`), hiện `plain_dual` Sức khỏe sâu & trung vận Cầu nối trên `HealthPanel.vue` (`#1771`), đồng bộ docs `382` (`#1772`).
- **`#1773`, `#1779`, `#1784` (`30/30` liên tiếp `ĐẠT 0/0/0`):** đóng trọn **3/3 lỗi nền múi giờ quốc tế** từ phiếu `yi-tu-vi` — đường đổi ngày ở `holistic_verifier.py` (`#1773`), kinh tuyến ở `cast.py:96` giữ `ADR-0040 birth_mien` (`#1779`), và fallback `105.85°E` chỉ cho VN ở `api/bat_tu_holistic.py` (`#1784`, khớp `Asia/Bangkok` 1970).

## Bước tiếp theo
1. Giữ `0` PR tồn dư, theo dõi CI & nghiệm thu trực quan khi có thay đổi mới trên `kinhdich.online`.
2. Tiếp nhận phiếu liên đội kế tiếp (nếu có) và tiếp tục ưu tiên độ chuẩn học thuật.
