# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `2f957d566`) · **Live `https://kinhdich.online`:** `assets/index-KxYuMSHr.js` (`BatTuPanel-CHLQIz9X.js`, `HealthPanel-BODwV2Gu.js`, `LifeOverviewModal-CFRoEy2h.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`2f957d566`)
- **`339` sách `content.md`** · **`287` PDF** trong `data/published` · **`282` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-KxYuMSHr.js`)
- **`59/59` điểm kiểm Bát Tự & Sức Khỏe XANH ĐỦ** (`FAIL=[]` — gồm `HealthPanel` 3/3, `BatTuPanel` 11/11 + 2/2 Không rõ giờ `#1817`, `LifeOverviewModal` 10/10, `27` nền và `6` `compat-*`).
- Chờ `deploy.yml` (`53161835905`) rollout `#1852` (`lifeoverview-holistic-v6`, `tkdx`, `thvx`) → **`62/62`**.

## Đã gộp `main` (`2f957d566`) — mốc `399` PR (PR tài liệu này chốt `400` PR luồng `yi-bat-tu`, `ADR-0052–0056`)
- **`#1840`, `#1841`:** đóng P3 `#1829` (`THAP_THAN_FAMILY["Chính Quan"]` → `"Bạn đời / cấp trên"` + `batTuMau.json`) và đồng bộ docs `394` PR.
- **`#1850`, `#1851`, `#1852` (`41/41` liên tiếp `ĐẠT 0/0/0`):** làm sạch thêm 6 mục từ điển Tầng 1 (**`16/16`** khóa trong `test_dot59_glossary_clean.py`), đồng bộ **`3/3` bề mặt `holistic_verifier v6`** (`BatTuPanel`, `Bao Menh PDF`, nay thêm `life_overview.py` + `LifeOverviewModal.vue`).

## Bước tiếp theo
1. Xác minh **`62/62` xanh sống** trên `kinhdich.online` sau rollout `#1852`.
2. Rà biên xác thực `POST /api/bat-tu/bao-menh-pdf` (`api/main.py:2467`) và múi giờ/kinh độ ở `BatTuCompatibilityRequest` (`api/main.py:2362`) + `bao_menh_pdf.py:688`.
