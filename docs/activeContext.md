# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `6ba84e33c`) · **Live `https://kinhdich.online`:** `assets/index-CgpU-olf.js` (`BatTuPanel-CHYthINJ.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`6ba84e33c`)
- **`283` sách `content.md`** · **`233` PDF** trong `data/published` · **`228` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-CgpU-olf.js`)
- **`20/22` điểm kiểm Bát Tự Thực Chứng** hiện diện đầy đủ trong `BatTuPanel-CHYthINJ.js` (đã lên trọn `v5`, `battu-daymaster-plain`, `battu-pillar-tt-plain`, **`battu-dungthan-plain`**, và 2 dòng chép **`Hành cân bằng chính`**). Còn `#1606` (`battu-tuevan-plain`, `battu-tinhlam-plain`) chờ `deploy.yml` đẩy lên **`22/22`**.
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`d1aa85161` / `6ba84e33c`) — mốc `333` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1591`–`#1606`:** 2 dòng chép không PII (`#1591`), vá trùng rỗng/`None` `classify_van_tue` (`#1593`), đồng bộ `ADR-0056` (`#1595`), nối & hiện Cặp Hình Tượng Kép Tuế–Vận (`#1605`, `#1606`).
- **`#1614`–`#1619`:** thêm **`luc_than_plain.py`** (`+10` trung lập giới, `#1614`), khóa tự ẩn Tuế–Vận (`#1616`), và mở rộng `layer1_plain_index.py` lên **`16` bảng Python / `435` mục (`445` mục chuẩn toàn hệ thống, `#1619`)**.

## Bước tiếp theo
1. Gộp `#1628` (nối `luc_than_plain` vào `analyze_luc_than` + đồng bộ `batTuMau.json`) và PR tài liệu này khi CI xanh.
2. Xác minh sống **`22/22`** (`battu-tuevan-plain`, `battu-tinhlam-plain`) khi `deploy.yml` hoàn tất.
