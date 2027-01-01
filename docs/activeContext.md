# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `b4cfd773f`) · **Live `https://kinhdich.online`:** `assets/index-oDrper-t.js` (`BatTuPanel-CqdXkPBl.js`, `LifeOverviewModal-Co1en5KX.js`, `/api/health` → `200`, `/api/bat-tu/holistic` & `/compatibility` → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`b4cfd773f`)
- **`309` sách `content.md`** · **`257` PDF** trong `data/published` · **`252` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-oDrper-t.js`)
- **`39/39` điểm kiểm Bát Tự Thực Chứng XANH ĐỦ** (`FAIL=[]` — `27` trên `BatTuPanel-CqdXkPBl.js`, `6` thẻ `compat-*`, và **`6/6` khối `lifeoverview-*`** gồm `#1717`).
- Chờ `deploy.yml` cho `b4cfd773f` đưa thêm `5` khối `#1718`, `4` khối `#1727` và `4` khối `#1732` lên sống → **`52/52`**.
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`b4cfd773f`) — mốc `372` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1706`–`#1720` (`14/14` liên tiếp `ĐẠT 0/0/0`):** P3 PDF `#1706`, Đại Vận `life_overview` `#1708`, `marriage_compat` `#1709`, `khong_gio_sinh` `#1711`, Sức khỏe/Sự nghiệp/Tài vận `#1716`, `LifeOverviewModal` IV/VIII `#1717`, `BatTuPanel` 5 khối `#1718`, `holistic_verifier v6` `#1720`.
- **`#1725`–`#1732`:** **`hon_nhan.py` hoàn tất 4/4 miền đời sống** (`#1725`), docs `367` (`#1726`), `BatTuPanel` Hôn nhân & rào y khoa 12 canh giờ (`#1727`), `life_overview.py` Hôn nhân & rào y khoa (`#1731`), `LifeOverviewModal` mục VII 4 khối (`#1732`).

## Bước tiếp theo
1. Nối Cặp Hình Tượng Kép vào `II. Lưu niên` và `4/4` chương đời sống trong Báo Mệnh PDF (`engine/bat_tu/bao_menh_pdf.py`).
2. Xác minh **`52/52` xanh sống** sau rollout `b4cfd773f`.
