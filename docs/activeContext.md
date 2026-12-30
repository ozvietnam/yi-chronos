# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-30 (tối) · Đã bật sống **`YI_TRANG_HOI_TU_API_ENABLED=1`** trên `https://kinhdich.online` (`Ca 300 V2 GATE_PASSED`) và gộp sạch trọn bộ Đón Tết + **`Ca 301`** (`#233–#269`).

## Vừa hoàn tất (`origin/main` đến `3d973de49`)
- **Bật sống Trang Hội Tụ:** `POST /api/cross-paradigm/trang-hoi-tu` rời `503` → `422` (thiếu field), `GET /ung-nghiem` → `401`, `/health` → `200`.
- **Vá trọn `Ca 301` & UX (`#248–#253`):** menu `NavDropdown` **2 cột** trên desktop (hết xén dòng), `<ActivePersonBar />` bung rộng, ô nhập mobile `390×844 >= 120px`, bỏ tím/hồng AI, đạt AA `>= 4.5:1` cả 3 cảnh (`paper`/`dark`/`sepia`), khóa `401` trước `422` cho `concepts`/`run`.
- **Gỡ hồi quy `#246` (`#253`, `#266`):** xóa mã `snake_case` ở `pack_tu_vi_tet_ast.json` (`test_precompute_and_critique_users.py` về `6/6 PASS`).
- **Tối ưu CI & GPU `0đ` (`#251`):** `ci.yml` bỏ chạy trùng `push`/`PR` + `concurrency: cancel-in-progress: true`; `AGENTS.md` ghi Mode A; `translate_all_books_gpu.py` gọi thẳng `OLLAMA_HOST/api/chat` + khóa `id: <slug>:<page>`.
- **Nội dung cổ học:** `229/229` chuyên khảo, `266/266` thẻ (`#265`), `1.509` chữ đơn Lục Thư (`#263`), kệ Nhân Tướng 3 sách PD (`#268`).

## Đang chạy & bước tiếp theo
1. **`deploy.yml` `52770323749` (`4fed0bf5`)** đang chạy cổng kiểm → ngay khi push GHCR xong thì backup nóng DB + tag rollback + kéo lên `kinhdich.online` → kiểm trình duyệt thật + gọi `oz-kiem-dinh` chạy **`Ca 301 V2`**.
2. **PR đang chờ CI xanh (`#271` cập nhật `api_route_inventory.txt`, `#272` *Balliett* PDF, `#273` `Peer Critique 0050`):** gộp ngay khi Webapp/CI xanh (bỏ qua Vercel Hobby `build-rate-limit`).
3. **Đồng bộ trạm `.131`:** kéo `origin/main` mới và đăng ký lại `yi-pd-19-dich-16g` (`OLLAMA_HOST`).
