# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu nguyên văn tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 · Đã gộp trọn `#197..#202` (`4beb2c64`, `144/144 ok`, `yi-bat-tu` C1–C3, `yi-tu-vi` Đợt 6 `N=600`); đang nối cổng `245` tệp lên live `https://kinhdich.online`.

## 🏁 Đích cuối
1. Mỗi cuốn sách đi hết bookflow 6 bước và có bản PDF trong `docs/PUBLISHING-LEDGER.md`.
2. Wiki tri thức có nguồn cho mọi trường phái, được engine + sage trích dẫn (quote-or-silence).
3. `kinhdich.online` chạy ổn định trên máy chủ: cổng xanh mới deploy, có số đo, có cách lùi phiên bản.

## ✅ Mốc lớn đã xong (gần đây)
- [x] **Mốc 8 — `yi-tu-vi` Đợt 6 `TN20–TN22` (`#202` @ `4beb2c64`):** `N=600` Wikidata cân bằng kép (`p=1.0`, `0/6` qua Bonferroni, `MDE=0.5940`), `122/122` luật thỏa được, cắt nhánh chết `30094`, sổ `101` dị bản *Toàn Thư*, `Dual Barnum 95,92% → 33,98%`, dọn `cdk_cung_analyzer.py` tuổi mụ & import thừa.
- [x] **Mốc 8 — Cổng `244` tệp (`#201` @ `326b2953`):** nối `test_c1`, `test_c2`, `test_c3` vào `tests/gate_files.txt`.
- [x] **Mốc 8 — Mũi C & 3 Chặng `yi-bat-tu` (`#197..#200` @ `e05cc5a2`):**
  - `#197` (Mũi C): dứt điểm `9` thẻ `warn` (`W01..W04` → **`144 ok, 0 warn, 0 fail`**, `0` đổi `sourceQuote`), gộp chéo `source_pdf` (Union-Find + regression test), khóa `isinstance(dict)` con trong `cross_context`, lazy import `nguyen_hoi_van_the.py`, sửa mốc `1944-06-15` `ADR-0040` (`distance_days = 22.30`), cờ CLI `--offset/--retries/--throttle-sec/--resume`.
  - `#198` (Chặng 1 — Lục Hào · Mai Hoa · Liên Hoa): diệt lỗi P0 LCG `% 2` (`2/64 → 64/64` quẻ, `0% → 82,83%` hào động, `3:3:1:1`), bỏ gán cứng `Thế=3/Ứng=6` nối `primary_jingfang` (`500/500`), thống nhất âm lịch Tý sớm `_lunar_via_sxtwl`.
  - `#199` (Chặng 3 — Đông Y · Sức Khỏe · Hoàng Cực · Thần Số): phủ đủ 5 hành `cross_dm` (`80% → 0%` trống), ngưỡng sức khỏe `30%/10%` (`{0:4,1:16,2:180}`), cầu nối `kieu`/`loi_sach`, *Campbell 1931* `locked_clean`.
  - `#200` (Chặng 2 — Tình Duyên · Liên Môn): giao hoán `_pair_score` (`2.513 → 0/10.000`), lọc `ranh_gioi` (`77,17% → 35,67%`), diệt `concord` ảo `FALLBACK_USER` (`mục 5/6/8/12`).
- [x] **Mốc 7–8 nền (`#193..#196`, `eb5b80cce` live):** cổng `241` tệp, vá `5` thẻ `fail`, vá `lap_so.py` `mode=ro` + `kao_khac.py` nạp muộn `tra_dieu_van`, `241/241` CI xanh & kiểm sống `https://kinhdich.online`.
- [x] **Vá 2 lỗi P0 Kỳ Môn (`#192`, `4142fd45d` live):** *Phi Điểu* chỉ `丙 + 戊` (`53,04% → 6,60%`); `0/100` rò rỉ `1988`.
- [x] **Mốc 2–6 (`#170..#191`):** `135/135` Kim Cương, `197` thẻ, `560` từ điển, PDF disk-cache `0,62s`, `khong-gio-sinh`, đại tu UX Tống Bản (`9/9` ĐẠT).

## 🔄 Đang làm — Mốc hiện tại
- [ ] **Nối cổng `245` tệp & deploy live (`agy/wire-tu-vi-dot6-gate`):** thêm wrapper `tests/test_tu_vi_dot_6_wrapper.py` (`EXPECTED_FILES=245`) → kiểm toán → CI xanh → gộp → GHCR → deploy live `https://kinhdich.online`.
- [ ] **Thiết Bản GPU `0đ` cuốn chiếu:** đang dịch nền `4.370` câu chưa dịch trên `gpu-5060/qwen3.5:9b` (`--throttle-sec 0.65 --retries 3 --resume`, kiểm định trước khi nạp `WAL`).

## 🔴 Chờ CEO (Đèn Đỏ)
- [ ] Bật cổng nạp xu thật (`payOS`/`SePay`) & thử giao dịch `10.000đ`.
- [ ] Nhập khóa API máy viết riêng (Gemini / DeepSeek / MiniMax) ở Cài đặt.
- [ ] Chốt xử lý `26` luật `Tân Biên` (`benh_nang`; đang bật khung an toàn ADR-0002).
- [ ] Gửi link cho ~10 người quen đọc báo cáo `0-PII` `/api/admin/buoc/report`.
- [ ] Quyết định lộ trình Postgres/RLS (`#41`) và chọn sách kế tiếp (`#61`).

## ⏭️ Sắp tới (P2/P3 nhẹ từ kiểm toán `#197..#200`, không chặn)
1. **Tử Vi `cdk_cung_analyzer.py:680,829`:** dọn phần tồn và import thừa (`:1007`).
2. **Nhắc P2 nhỏ:** `test_c3` gọi trực tiếp `evaluate_campbell_gate()`; `kiem_chung_chang_2/3.py` bảo vệ ghi đè JSON trước vá; `BatTuPanel.vue:1626` trạng thái khi cân bằng ngũ hành; `unified_catalog.py:648` khóa `merged_groups`.
