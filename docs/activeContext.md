# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `b94ab6093`) · **Live `https://kinhdich.online`:** `assets/index-BfJeazGp.js` (`BatTuPanel-C9IMvutz.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`b94ab6093`)
- **`293` sách `content.md`** · **`243` PDF** trong `data/published` · **`238` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-BfJeazGp.js`)
- **`25/25` điểm kiểm Bát Tự Thực Chứng XANH ĐỦ** trong `BatTuPanel-C9IMvutz.js` (`FAIL=[]` — đã lên trọn Tuế–Vận, Lục Thân trung lập giới `#1631`, và phương pháp Dụng Thần `#1643`/`#1654`).
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`b94ab6093`) — mốc `346` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1640`–`#1643`:** phủ **`4/5` phép cân bằng Dụng Thần**, hiện `battu-dungthan-method-plain` & sửa mất dấu cách `dieu_tiet`.
- **`#1653`–`#1656`:** đồng bộ mốc `342` (`#1653`), đóng sạch 3 P3 (`#1654`, `#1655`), và gắn Cặp Hình Tượng Kép + fallback chiều nghịch `ngu_hanh_relation(b, a)` vào `compatibility.py` (`#1656`).

## Bước tiếp theo
1. Gộp `#1664` (`QuickTasksPanel.vue` hiển thị 6 trường tương hợp 2 lá số đời thường) khi ĐẠT và CI xanh.
2. Kiểm chứng sống 6 thẻ tương hợp `compat-*` sau khi `#1664` được triển khai.
