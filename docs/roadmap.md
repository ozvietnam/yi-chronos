# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu nguyên văn tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 · Đã gộp `#181..#190` (`main @ 2123d3e6c`); PR tích hợp `agy/wire-m5-m6-live` đang đưa trọn M5–M6 lên live.

## 🏁 Đích cuối
1. Mỗi cuốn sách đi hết bookflow 6 bước và có bản PDF trong `docs/PUBLISHING-LEDGER.md`.
2. Wiki tri thức có nguồn cho mọi trường phái, được engine + sage trích dẫn (quote-or-silence).
3. `kinhdich.online` chạy ổn định trên máy chủ: cổng xanh mới deploy, có số đo, có cách lùi phiên bản.

## ✅ Mốc lớn đã xong (gần đây)
- [x] **Mốc 6A/6B + Mốc 7 Pre-Flight (`#186`):** `adr0002_polyphonic.py` (`135/135` chuyên khảo rõ tác giả & bất đồng), `cjk_search.py` (`raw_text`/`page_start`, chặn Campbell 1931), `export_thiet_ban_gpu_batch.py` (`4.370` dòng, `anomaly: 0`), `funnel_report.py` (`0-PII` *"Khách dừng ở đâu"*), `ONgaySinh.vue` `allowUnknownHour` (`birth_hour_unknown`).
- [x] **Đăng nhập kiểm sống & đại tu UX 80+ màn sau đăng nhập (`#187`):** diệt `POST /api/yi-hermes/chat` `HTTP 500` (thiếu binary macOS), diệt `GET /api/ai/providers` `HTTP 401` cho user thường, `X-Session-Token` đủ 6 `fetch` ở `MyPublicationsPanel`, nav 3 vai, `DiaBan.vue` Mệnh Bàn Ô Ti Lan + cuộn ngang mobile, `HealthPanel`/`BatTuPanel`/`TuViLaSoPanel` sạch màu tím/xanh dương AI.
- [x] **Mốc 5 — Mũi A Bát Tự & Hà Lạc (`#188`, `2123d3e6c`):** sửa 5 lỗi toán học (Lập Xuân, 12 canh giờ `khong_gio_sinh.py`, bệnh-thuốc, `21/21` hào đáng vị, sổ đính chính `19` lá cổ `ADR-0002`).
- [x] **Mốc 5 — Mũi B Tử Vi & Định Giờ Sinh (`#189`):** `hop_hon.py` nối thật `ha_lac` + giảm Dual-Barnum `95,92% → 32,50%`; `ham_so_han.json` đạt `122/122` luật khớp; an Lưu Văn Xương/Khúc & Niên Giải (`ADR-0046`); `tim_gio.py` giảm ECE `0,6232 → 0,1186`.
- [x] **Kho nghiên cứu 3 viện thực chứng (`#184`, `#185`, `#190`):** Bát Tự (`TN1–TN17`), Tử Vi (`TN1–TN19`), Thiết Bản & Kỳ Môn (`TB1–TB3`, `KM1–KM3`).
- [x] **Mốc 4 (`#181..#183`):** cổng khóa ngày bản quyền *Campbell 1931* (`locked_clean`), tách `quan_phu`/`quan_phu_bs`, sửa ý `1045654`, chuẩn hóa UI Tống Bản nền.
- [x] **Mốc 2+3 & `W06-MOC3` (`#170..#180`):** `135/135` Kim Cương, `197` thẻ, `560` từ điển, PDF disk-cache `< 1s`.

## 🔄 Đang làm — Mốc hiện tại
- [ ] **Tích hợp M5–M6 lên live (`agy/wire-m5-m6-live`):** nối `POST /api/bat-tu/khong-gio-sinh` (kèm sửa `doi_gio.mui_dung` cho `1960-06-05` `Etc/GMT-7`) & nút `"Không rõ giờ sinh? Xem 12 canh giờ"` trong `BatTuPanel.vue`, gắn `Adr0002PolyphonicCard.vue` vào `WikiChuyenKhao12Phai.vue` & `BatTuPanel.vue`, thêm 2 tệp test M5 (`test_m5_bat_tu_ha_lac_fixes.py`, `test_m5_tu_vi_fixes.py`) vào `tests/gate_files.txt` (`EXPECTED_FILES=238`; giữ riêng `tests/thiet_ban_ky_mon_lab/*` vì `gate.sh` khóa mẫu `tests/test_*.py` và cấm `pytest.skip` khi thiếu `wiki.sqlite3`), dọn 2 liên kết tệp tạm cục bộ trong `#190`, deploy live `https://kinhdich.online` & kiểm sống bằng tài khoản `user`.

## 🔴 Chờ CEO (Đèn Đỏ)
- [ ] Bật cổng nạp xu thật (`payOS`/`SePay`) & thử giao dịch `10.000đ`.
- [ ] Nhập khóa API máy viết riêng (Gemini / DeepSeek / MiniMax) ở Cài đặt.
- [ ] Chốt xử lý `26` luật `Tân Biên` (`benh_nang`; mặc định đang bật khung hiển thị an toàn ADR-0002 ở `/api/wiki-12-tang/adr0002/tan-bien-guard`).
- [ ] Gửi link cho ~10 người quen đọc báo cáo `0-PII` `/api/admin/buoc/report`.
- [ ] Quyết định lộ trình Postgres/RLS (`#41`) và chọn sách kế tiếp (`#61`).

## ⏭️ Sắp tới (Ưu tiên đợt sau — phát hiện từ `#190` & kiểm toán `#188`)
1. **2 lỗi P0 trong `engine/ky_mon/` (từ PR `#190` `KM2`):**
   - `engine/ky_mon/cast.py:227`: `"Phi Điểu Trật Huyệt"` gộp cả 6 Lục Nghi thay vì `丙 + 戊` → phóng đại **`5,93×`** (`53,04%` vs `8,94%` thật, gắn nhầm `"Đại cát"` cho `4.410/10.000` bàn).
   - `engine/ky_mon/personal_reading.py`: **`10/26` insight bắn cứng `100,0%`** do rò rỉ dữ liệu mẫu `1988`.
2. **Thiết Bản GPU `0đ`:** chạy lô `scripts/export_thiet_ban_gpu_batch.py` (`4.370` câu chưa dịch, `0` anomaly) trên trạm GPU `0đ`.
3. **Tinh chỉnh P2 từ kiểm toán `#188`:** `gieo_duyen.py:82` (`"2024-02-04 08:00"` dấu cách & chỉ ngày không gán `T12:00`), `bat_trach_compat_score` cân bằng theo `trung_cung_mode`, `benh_thuoc_detector.py:137` lời gợi ý nhánh `has_thuc_che_sat`, `menh_hop_cach.py:361` đối chiếu Bảng 16; đồng bộ `12` mục trùng nếu còn trên DB VPS; kiểm chéo khác họ mô hình cho 144 thẻ `W01..W04`.
