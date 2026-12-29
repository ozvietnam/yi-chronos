# 📍 Đang làm gì ngay bây giờ

> "Bàn giao ca" ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu nguyên văn tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 (trưa) · `origin/main @ efe6c2556` (đã triển khai live `https://kinhdich.online`).

## Vừa hoàn tất (đã gộp `main` & lên live)
- **Mốc 2+3, `W06-MOC3` & PDF disk-cache (`#170..#180`, `efe6c2556`):**
  - `GET /api/wiki-12-tang/overview`: **`packs=9 | monographs=135/135 | cards=197 | schools=12/12 | ratchet_ok=true`**.
  - `GET /api/wiki-12-tang/lexicon/search?q=thai&limit=5`: **`total_corpus=560`**, ẩn `retired_atom_ids` với khách thường.
  - `export-pdf`: thêm disk-cache nguyên tử dùng chung worker + khóa `BoundedSemaphore(1)`.
- **Hộp thư `ai-memory`:** đã pop `01a2c026` (deploy `efe6c2556`) và `01a2c029` (4 phát hiện Đợt 5 `yi-tu-vi`, đã ghi vào `docs/roadmap.md`).

## Đang thực thi — nhánh `agy/nho-dao-huyen-hoc-ui`
1. **Cụm A (xong):** hợp nhất `:root` sang chất liệu Đông phương 3 cảnh đọc (`Sơn mài` · `Giấy dó` · `Đài đêm`) + khoáng sắc Ngũ Hành trong `main.css`; mở `.workspace-editorial` cho Chủ trang (`isOwner`) & Việt hóa `NAV_DEV` + Ấn chương `易` + bộ chuyển nhanh Tam Cảnh trong `App.vue`; sửa tận gốc lỗi chồng 5 menu điều hướng (`yi:popover-open` + `pointerdown` capture) kèm `NavDropdown.test.js`.
2. **Cụm B (đang chạy):** `TrangChu.vue`, `BonTheKetQua.vue`, `PheuMoKhoa.vue`, `LaSoLuoi.vue`, `ONgaySinh.vue`, `MuoiHaiCung.vue`, `MoiDangKy.vue`, `NapXuQrModal.vue`.
3. **Cụm C (đang chạy):** đồng bộ 30 màn chuyên sâu (`KyMonPanel`, `ChieuDomKinhPanel`, `BatTuPanel`, `ChanDungPanel`, `HoiHermesPanel`, `DeepReadingPanel`, `PublishingWorkspace`, `AdminPanel`, `wiki/*`, `lexicon/*`, `laso/*`) — xóa sạch màu tím AI / slate / cyan cứng và `transition: all`.

## Việc chờ / kế tiếp
- **Kiểm định & Lên live:** chạy `vitest`, `npm run build`, `gate.sh`, `oz-pr-auditor`, mở PR → CI xanh → gộp `main` → đợi GHCR → triển khai live & kiểm trình duyệt thật (`1440×900` + `390×844`) trước khi báo cáo CEO Anh Thắng.
- **Đèn Đỏ chờ CEO:** (1) bật cổng nạp xu thật (`payOS`/`SePay`) & thử `10.000đ`; (2) nhập khóa API máy viết riêng; (3) chốt `26` luật `Tân Biên`.
- **Kỹ thuật kế tiếp:** 4 phát hiện Đợt 5 `yi-tu-vi` (`q3:10102`, 7 luật `ham_so_han.json`, `hop_hon.py`, `tim_gio.py`) + `"Quan Phù"` hai sao + ý `1045654`.
