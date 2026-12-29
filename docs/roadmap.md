# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu nguyên văn tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 · `origin/main @ efe6c2556` (live `kinhdich.online`).

## 🏁 Đích cuối
1. Mỗi cuốn sách đi hết bookflow 6 bước và có bản PDF trong `docs/PUBLISHING-LEDGER.md`.
2. Wiki tri thức có nguồn cho mọi trường phái, được engine + sage trích dẫn (quote-or-silence).
3. `kinhdich.online` chạy ổn định trên máy chủ: cổng xanh mới deploy, có số đo, có cách lùi phiên bản.

## ✅ Mốc lớn đã xong (gần đây)
- [x] **Mốc 2+3 & `W06-MOC3` (`#170..#180`, live `efe6c2556`):** nối đủ `12/12` phái `chart_facts_*`, API tìm 4 cột (`total_corpus=560`), sơ đồ tranh biện `392/392` cạnh, xuất PDF có disk-cache dùng chung worker, nâng kho lên **`135/135` Kim Cương**, `197` thẻ.
- [x] **Tháp Đồng Nguyên 12 Tầng × Vòng 12 Góc (`#161..#168`, `DA_DO`, [ADR-0048](decisions/0048-thap-12-tang-vong-12-goc-va-cam-viet-tay-tung-sach.md)).**
- [x] **Hành trình khách hàng 3 nấc + Thuần Việt (`#147`, [ADR-0047](decisions/0047-hanh-trinh-khach-hang-ba-nac-va-nap-xu-demo.md)).**
- [x] **Thư viện, Bàn đọc 5 lớp & bộ nạp `W01..W05` (`#150`, `#151`, `#156`, `#159`, `#168`).**
- [x] **Tử Vi nền & độ sáng theo sách (`#87..#145`):** năm âm lịch, `khop_la.py`, 12 cung, 134 cách cục Toàn Thư, bảng Tân Biên/Trung Châu, Tứ Trụ hôn nhân nữ (`#145`), tìm giờ sinh lớp 2 (`#142`, `ADR-0045`), lùi giờ 1943–1975 (`#128`, `ADR-0040`).
- [x] **Bỏ Tailscale khỏi deploy (`ADR-0026`)**, GĐ 1 Ghim nguồn (`#82`), sửa `bien_tap.bo_hoa_la` (`657/6800 → 0/6800`).

## 🔄 Đang làm — Mốc hiện tại
- [ ] **Tái kiến tạo giao diện Nho – Đạo – Huyền học phương Đông (`agy/nho-dao-huyen-hoc-ui`):** hợp nhất `:root` cho cả 3 cảnh (`Sơn mài` · `Giấy dó` · `Đài đêm`), mở giao diện Tống bản cho Chủ trang (`isOwner`), diệt lỗi chồng 5 menu điều hướng (`NavDropdown.vue` + `UserBadge.vue`), nâng `LaSoLuoi.vue` thành Bàn cờ Ô Ti Lan, quét sạch màu tím AI / slate / cyan cứng trên các màn chuyên sâu.
- [ ] **Chất lượng lời luận Tử Vi & Wiki 12 tầng:**
  - [ ] `"Quan Phù"` hai sao (`官符`/`官府`) + bổ sung hạn Quan Phù vào `ham_so_han.json`.
  - [ ] Siết lưới `bien_tap.cau_hop` cho câu «Toàn Thư» bản dịch chữ Hán + sửa ý `1045654`.
  - [ ] An thêm Lưu Xương, Lưu Khúc, Niên Giải; chồng sao lưu đại vận lên năm (`ADR-0046`).
- [ ] **Nâng cấp kho tri thức (`ADR-0004`):** GĐ 2 Tìm chữ Hán (`chunks_v2`, `passages`, `tabular_verses`); việc GPU `#133/#134` (286 đoạn Tử Vi còn tồn) chờ điều phối `.131`.
- [ ] **Thiết Bản & Sách xuất bản:** 4.361 câu chưa dịch + bảng tuổi lệch ~1/3; gộp 12 mục trùng danh mục sách; kiểm bản quyền `Campbell 1931` (`#30`).

## 🔴 Chờ CEO (Đèn Đỏ)
- [ ] Bật cổng nạp xu thật (`payOS`/`SePay`) & thử giao dịch `10.000đ`.
- [ ] Nhập khóa API máy viết riêng (Gemini / DeepSeek / MiniMax) ở Cài đặt.
- [ ] Chốt xử lý `26` luật `Tân Biên` (`tuan_khong`/`triet_khong` có câu `benh_nang`).
- [ ] Gửi link cho ~10 người quen đọc bảng "Khách dừng ở đâu".
- [ ] Quyết định lộ trình hạ tầng Postgres/RLS (`#41`) và chọn sách vẽ hình/tách ý kế tiếp (`#61`).

## ⏭️ Sắp tới (theo thứ tự — gồm bàn giao `yi-tu-vi` Đợt 5)
1. **Rà soát 4 phát hiện Đợt 5 từ `yi-tu-vi`:**
   - Giải mã `toan_thu_q3:10102` (*Hỏa–Linh đồng cung*: `0/1.440` Trung Châu/Toàn Thư vs `120/1.440 = 8,33%` lối sách Việt/Tân Biên).
   - Soát `7` luật `0`-hit trong `data/tu_vi/ham_so_han.json` (`30008, 30009, 30046, 30084, 30089, 30094, 30117`).
   - Giảm Dual Barnum `95,92%` & nối thật điểm `ha_lac` (hiện hằng `50`) trong `engine/tu_vi/hop_hon.py`.
   - Ghi rõ giới hạn `1,585 bits` của phương pháp đỉnh đầu 3 nhóm trong `engine/gio_sinh/tim_gio.py`.
2. Triển khai `"Quan Phù"` hai sao, ý `1045654` và `bien_tap.cau_hop`.
3. Kiểm chéo khác họ mô hình cho 144 thẻ `W01..W04` & dọn `falseFriendVi` chéo đợt (`corpus_waves.py`).
