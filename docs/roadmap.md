# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu nguyên văn tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 · Đã live `#181..#192` (`4142fd45d`) & gộp trọn Mốc 7–8 (`#193..#195` @ `f1a0288fc`); `agy/wire-m7-gates-live` nối cổng `241` tệp & vá `5` thẻ `fail` lên live.

## 🏁 Đích cuối
1. Mỗi cuốn sách đi hết bookflow 6 bước và có bản PDF trong `docs/PUBLISHING-LEDGER.md`.
2. Wiki tri thức có nguồn cho mọi trường phái, được engine + sage trích dẫn (quote-or-silence).
3. `kinhdich.online` chạy ổn định trên máy chủ: cổng xanh mới deploy, có số đo, có cách lùi phiên bản.

## ✅ Mốc lớn đã xong (gần đây)
- [x] **Mốc 7–8 — Mũi A/B/C (`#193`, `#194`, `#195` @ `f1a0288fc`):**
  - `#193`: Kỳ Môn (`Thanh Long Hồi Thủ` + đa thanh `39,35%` + `cross_context` tùy chọn), Thiết Bản (Lập Xuân, `60/60` Phục Thần, `±1` tuổi mụ), Bát Tự/Hà Lạc (`starting_age` `ADR-0040`, `gieo_duyen`, `benh_thuoc`, `MANG_VS_TRIGRAM_SOURCE`).
  - `#194`: đồng bộ tuổi mụ âm lịch `10` tệp, `ADR-0040` `vu_tru_luc.py`, vá P0 Lục Hào Tuần Không `10/60 → 60/60`, kiểm định `6` môn còn lại.
  - `#195`: nạp `W04` (`>= 450` mục từ điển), `deduplicate_book_catalog()`, kiểm trùng `falseFriendVi = 0`, kiểm chéo `0đ` khác họ (`google → alibaba-qwen`) `144/144` thẻ (`130 ok`, `9 warn`, `5 fail`), dây chuyền nạp Thiết Bản `WAL` (`38/38` thí điểm, `retries=2`).
- [x] **Vá 2 lỗi P0 Kỳ Môn (`#192`, `4142fd45d` live):** *Phi Điểu Trật Huyệt* chỉ `丙 + 戊` (`53,04% → 6,60%`); gỡ sạch rò rỉ mẫu `1988` trong `personal_reading.py` (`0/100` rò rỉ).
- [x] **Tích hợp M5–M6 lên live (`#191`, `6e84ba639`):** `POST /api/bat-tu/khong-gio-sinh`, `Adr0002PolyphonicCard.vue`, `9/9` luồng UX `role="user"` ĐẠT (`0` lỗi HTTP/console).
- [x] **Mốc 5–6 & 3 viện thực chứng (`#184..#190`):** Bát Tự, Tử Vi, Thiết Bản & Kỳ Môn; đại tu Tống Bản sau đăng nhập (`#187`); `adr0002_polyphonic.py` & `cjk_search.py` (`#186`).
- [x] **Mốc 2–4 & `W06-MOC3` (`#170..#183`):** `135/135` Kim Cương, `197` thẻ, `560` từ điển, PDF disk-cache `< 1s`, cổng khóa *Campbell 1931* (`locked_clean`).

## 🔄 Đang làm — Mốc hiện tại
- [ ] **Tích hợp Mốc 7–8 lên live (`agy/wire-m7-gates-live`):** đưa `3` tệp test M7 vào `tests/gate_files.txt` (`EXPECTED_FILES=241`), vá `5` thẻ `fail` (`card-tsuh-01`, `card-km-07`, `card-tt-07`, `card-bt-04`, `card-hl4-03`, giữ `100%` `sourceQuote` → `135 ok, 9 warn, 0 fail`), siết P2 kiểm kiểu `audit`/`import`, kiểm toán → gộp → GHCR → deploy live `https://kinhdich.online`.

## 🔴 Chờ CEO (Đèn Đỏ)
- [ ] Bật cổng nạp xu thật (`payOS`/`SePay`) & thử giao dịch `10.000đ`.
- [ ] Nhập khóa API máy viết riêng (Gemini / DeepSeek / MiniMax) ở Cài đặt.
- [ ] Chốt xử lý `26` luật `Tân Biên` (`benh_nang`; mặc định đang bật khung hiển thị an toàn ADR-0002).
- [ ] Gửi link cho ~10 người quen đọc báo cáo `0-PII` `/api/admin/buoc/report`.
- [ ] Quyết định lộ trình Postgres/RLS (`#41`) và chọn sách kế tiếp (`#61`).

## ⏭️ Sắp tới (Ưu tiên đợt sau — phát hiện từ kiểm định Mốc 7–8)
1. **Lục Hào `engine/luc_hao/cast.py:107-108` (P1 từ `#194`):** sửa gán cứng `the/ung = 3/6`.
2. **Tử Vi `cdk_cung_analyzer.py:680,829`:** dọn phần tồn và import thừa (`:1007`).
3. **Thiết Bản GPU `0đ` cuốn chiếu:** chạy `scripts/import_thiet_ban_gpu_translations.py --retries 2` cho `4.370` câu chưa dịch trên trạm `gpu-5060` (`0đ`).
4. **Tinh chỉnh P2 nhỏ từ kiểm toán `#193`/`#195`:** `test_m7_ky_mon_thiet_ban_bat_tu.py:155` (`1944` `Asia/Bangkok` + assert `distance_days`), `personal_reading.py` kiểm `isinstance(dict)` cho `cross_context`, `gieo_duyen.py:524` đối xứng `_pair_score`, `unified_catalog.py` gộp chéo `source_pdf`; soát `9` thẻ `warn` còn lại.
