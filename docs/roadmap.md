# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu nguyên văn tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 · `origin/main @ 935ad658f`.

## 🏁 Đích cuối
1. Mỗi cuốn sách đi hết bookflow 6 bước và có bản PDF trong `docs/PUBLISHING-LEDGER.md`.
2. Wiki tri thức có nguồn cho mọi trường phái, được engine + sage trích dẫn (quote-or-silence).
3. `kinhdich.online` chạy ổn định trên máy chủ: cổng xanh mới deploy, có số đo, có cách lùi phiên bản.

## ✅ Mốc lớn đã xong (gần đây)
- [x] **Tháp Đồng Nguyên 12 Tầng × Vòng 12 Góc (`#161..#168`, `DA_DO`, [ADR-0048](decisions/0048-thap-12-tang-vong-12-goc-va-cam-viet-tay-tung-sach.md)):** `packs=9 | diamond=114/114 (100%) | cards=197 | schools=12/12`, nạp đủ `W01..W05` + khóa `"tu_vi"`.
- [x] **Hành trình khách hàng 3 nấc + Sơn Mài Hắc Kim + Thuần Việt (`#147`, [ADR-0047](decisions/0047-hanh-trinh-khach-hang-ba-nac-va-nap-xu-demo.md)).**
- [x] **Thư viện, Bàn đọc 5 lớp & bộ nạp `W01..W04` (`#150`, `#151`, `#156`, `#159`).**
- [x] **Tử Vi nền & độ sáng theo sách (`#87..#145`):** năm âm lịch, `khop_la.py`, 12 cung, 134 cách cục Toàn Thư, bảng Tân Biên/Trung Châu, Tứ Trụ hôn nhân nữ (`#145`), tìm giờ sinh lớp 2 (`#142`, `ADR-0045`), lùi giờ 1943–1975 (`#128`, `ADR-0040`).
- [x] **Bỏ Tailscale khỏi deploy (`ADR-0026`)**, GĐ 1 Ghim nguồn (`#82`), tối ưu web (`#79`), Hoàng Cực + Thiết Bản + Thiên Kỷ.
- [x] **Sửa `bien_tap.bo_hoa_la` (`657/6800 → 0/6800` lọt sai trên 100 lá `1975-01-01+i×197d`), P3 `QA Ca 291` & nén tài liệu (`agy/fix-bo-hoa-la-va-docs`).**

## 🔄 Đang làm — Mốc hiện tại
- [ ] **Đưa bản `935ad658f` lên máy chủ thật (`ADR-0026`):** ảnh Docker GHCR `52349729058` đã `success`; `api/wiki-12-tang/overview` trên prod còn `404` chờ kéo 3 lệnh `SSH`.
- [ ] **Chất lượng lời luận Tử Vi & Wiki 12 tầng:**
  - [ ] `"Quan Phù"` hai sao (`官符`/`官府`) + bổ sung hạn Quan Phù vào `ham_so_han.json`.
  - [ ] Siết lưới `bien_tap.cau_hop` cho câu «Toàn Thư» bản dịch chữ Hán (đang có lưới tạm ở `la_cho_sage._han_vuong`).
  - [ ] Sửa ý `1045654` (lời trích ghi Thiên Đồng/Cự Môn, trang sách ghi Thiên Đồng/Thái Âm).
  - [ ] Nối `_extract_facts_from_chart` (`strata12_grounding.py`) cho cờ đảo chiều các gói `W-STRATA-03..05` & dọn `falseFriendVi` chéo đợt trong `corpus_waves.py`.
  - [ ] An thêm Lưu Xương, Lưu Khúc, Niên Giải; chồng sao lưu đại vận lên năm (`ADR-0046`).
- [ ] **Nâng cấp kho tri thức (`ADR-0004`):** GĐ 2 Tìm chữ Hán (`chunks_v2`, `passages`, `tabular_verses`); việc GPU `#133/#134` (286 đoạn Tử Vi còn tồn) chờ điều phối `.131`.
- [ ] **Thiết Bản & Sách xuất bản:** 4.361 câu chưa dịch + bảng tuổi lệch ~1/3; gộp 12 mục trùng danh mục sách; kiểm bản quyền `Campbell 1931` (`#30`).

## 🔴 Chờ CEO (Đèn Đỏ)
- [ ] Bật cổng nạp xu thật (`payOS`/`SePay`) & thử giao dịch `10.000đ`.
- [ ] Nhập khóa API máy viết riêng (Gemini / DeepSeek / MiniMax) ở ⚙️ Cài đặt.
- [ ] Chốt xử lý `26` luật `Tân Biên` (`tuan_khong`/`triet_khong` có câu `benh_nang`).
- [ ] Gửi link cho ~10 người quen đọc bảng "Khách dừng ở đâu".
- [ ] Quyết định lộ trình hạ tầng Postgres/RLS (`#41`, phần Redis/Celery/gunicorn đã chạy từ 07/2026) và chọn sách vẽ hình/tách ý kế tiếp (`#61`).

## ⏭️ Sắp tới (theo thứ tự)
1. Kiểm sống `kinhdich.online/api/wiki-12-tang/overview` + tab `Chuyên khảo 12 phái` sau khi kéo ảnh VPS.
2. Triển khai nối tiếp `"Quan Phù"` hai sao, ý `1045654` và `bien_tap.cau_hop`.
3. Nối cờ đảo chiều AST thật cho `W-STRATA-03..05` + kiểm chéo khác họ mô hình cho 144 thẻ `W01..W04`.
4. Đo máy tìm giờ sinh trên người biết chắc giờ sinh.
