# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `cc37b3321`) · **Live `https://kinhdich.online`:** `assets/index-CWMpE3Bl.js` (`BatTuPanel-DvmB_M89.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`cc37b3321`)
- **`275` sách `content.md`** · **`225` PDF** trong `data/published` · **`220` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-CWMpE3Bl.js`)
- **`18/18` điểm kiểm Bát Tự Thực Chứng** hiện diện đầy đủ trong `BatTuPanel-DvmB_M89.js`: đủ toàn bộ khối đời thường trước + **`battu-daymaster-plain`** (`#1559`) + **`Đứt nhịp nhỏ` / `Can ngược hướng`** (`holistic_verifier` **v5** `#1561`/`#1571`) + **`battu-pillar-tt-plain`** (`#1571`).
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`cc37b3321`) — mốc `325` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1555`–`#1566`:** `layer1_plain_index.py`, khóa đồng bộ JS↔Py (`#1556`), nối & hiện Nhật Chủ/Ngũ Hành (`#1558`, `#1559`), `holistic_verifier` **v5** (`#1561`), `gieo_duyen.py` tái dùng `TU_HINH` (`#1566`).
- **`#1569`–`#1586`:** chip v5 + Thập Thần từng trụ (`#1571`), nhánh `summary_vi` solo cho `Lục Phá`/`Can xung` (`#1570`), **`dung_than_plain.py`** (`+9`, `#1573`), **`tue_van_plain.py`** (`+11`, `#1575`), nối API & UI `dung_than_plain` (`#1579`, `#1581`), mở rộng `layer1_plain_index.py` lên **`15` bảng Python / `425` mục (`435` toàn hệ thống, `#1585`)**, và nối `classify_van_tue` (`#1586`).

## Bước tiếp theo
1. Gộp `#1591` (2 dòng không PII khi chép Tứ Trụ, ĐẠT) và `#1593` (vá P3 `#1586` ở `tue_van_paradigm.py`, ĐẠT) khi CI xanh.
2. Xác minh sống `battu-dungthan-plain` (`#1581`) và 2 dòng chép (`#1591`) khi `deploy.yml` hoàn tất.
