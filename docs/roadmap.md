# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu nguyên văn tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-30 · Đã live trọn `v5` (`#203..#213`, `main @ 3799f4504`, `158` chuyên khảo, `609` từ điển, `11.238/11.238` Thiết Bản + `588/588` *Khang Tiết Thuyết Dịch*); đang dựng **Trang Hội Tụ 12 môn** (`agy/trang-hoi-tu-ui` + động cơ `yi-bat-tu`).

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
- [ ] **Trang Hội Tụ 12 môn (lệnh CEO 30/12):** dựng `TrangHoiTuPanel.vue` (`#214`, vị trí #1 nhóm `Luận giải`, 5 khối + Song Lá Dạ Tý + in PDF 1 trang A4 + Dấu Ấn Ứng Nghiệm); đón PR động cơ `yi-bat-tu` + lô chạy trước & phản biện 4 lớp `yi-tu-vi` → khóa cờ **`YI_TRANG_HOI_TU_API_ENABLED` (mặc định OFF)** → sao lưu nóng & chạy `--strict-gate` cho 100% user đã đăng ký → `oz/oz-kiem-dinh` chấm chéo báo cáo ẩn danh → **chỉ bật cờ `=1` khi đạt 100% `GATE_PASSED`** & nghiệm thu **Ca 300**.

## ✅ Đã gộp `v5` & QA Ca 299 (`#203..#213`, `main @ 3799f4504` live)
- [x] **#210..#213 (`3799f4504` live):** đấu nối 3 router (+17 route), 4 tab mới, sửa 6 tỉnh chữ `Đ`, `P1-01`/`P2-02`, cổng `254` tệp; `SongLaGioTyCard` ép `early_zi=True/False`; `KyMonPanel` theo hồ sơ & Báo cáo Bát Tự 10 mục; thẻ tiếng Việt `ThietBanPanel`, ô chọn tối `16×16`, chống tràn `390px` `YiDiepPanel`, sửa `"quan sát"`.
- [x] **Dịch cổ tịch GPU `0đ` kép:** `thiet-ban-than-so` `11.238/11.238` live `WAL` + `thiet-ban-than-so-gg` `588/588` trang xuất gitignored.
- [x] **#203 (`5851ddeba` live):** cổng `245` tệp + `scipy` lazy ở Đợt 6 `yi-tu-vi`.
- [x] **Thiết Bản GPU `0đ` (`11.238/11.238`, `remaining=0`):** nạp `WAL` cục bộ + VPS live.
- [x] **#204 (`84480ce48`):** `expert_context` đủ 11 phái tự bơm (`ADR-0048:24`), thẻ Tháp 12 Tầng ở Thư viện, kiểm kê `115` sách (`19 PD / 15 COPYRIGHTED_REVIEW / 81 REVIEW_LICENSE`), dây chuyền GPU `0đ`.
- [x] **#205 (`d8544a9ef`):** Thiết Bản độc lập (`18.767/120`), Đại Lục Nhâm (`720/8.640`, `623` chữ ký), Thái Ất (`360/72`), `pack_tu_vi` `15→18` & `pack_menh_so_chu_ky` `31→34`.
- [x] **#206 (`898f4bc63`):** Phong Thủy Dương Trạch & Trạch Nhật `sxtwl 365/365` + mở rộng 12 tầng Bát Tự/Chiêm sự (`83` ID duy nhất).
- [x] **#207 (`baac4fef`):** Viện Nhân Tướng Thực Chứng Zero-Storage (`NT-1..NT-3`, `pack_nhan_tuong_hoc` 12 chuyên khảo/12 thẻ, `Cheiro 1894/1900`, `Galton #36979`).
- [x] **#208 (`60c77669`):** đấu trường Bát Tự ↔ JPL DE440s (`0,01"` mẫu / `0,094"` cả năm) + `BanHoiTuMotTrangCard.vue`.
- [x] **#209 (`595117b5`):** đấu trường `iztro@2.7.1` + `SongLaGioTyCard.vue` (`23:00–00:00`).

## 🟢 0 mục chờ CEO — đã chốt vĩnh viễn 30/12/2026 (`decisions/0049`)
- [x] **6/6 mục đã đóng băng (không nhắc lại trong báo cáo):**
  1. Cổng nạp xu (`payOS`/`SePay`): giữ miễn phí / tặng xu trải nghiệm, tắt lời nhắc thu tiền tới khi anh chủ động bật.
  2. `96` sách hiện đại (`15 COPYRIGHTED_REVIEW` + `81 REVIEW_LICENSE` trong `115` cuốn): khóa tra cứu nội bộ, cấm xuất PDF/trích nguyên văn công khai; chỉ dịch & đăng web `19` sách `PUBLIC-DOMAIN` (`#204`) trên GPU `0đ`.
  3. `26` câu *Tân Biên* (`benh_nang`): giữ nguyên khung nguyên văn + nguồn sách/trang + nhãn *“kinh nghiệm cổ nhân tham khảo, không thay chẩn đoán y khoa”*.
  4. Khóa API máy viết: VPS `ai_keys.json` đã đủ 4 khóa (`minimax`/`gemini`/`openrouter`/`deepseek`), không phơi `9Router` LAN ra Internet.
  5. `#41` Postgres/RLS hoãn tới `>= 5.000` user trả phí; `#61` tự dịch cuốn chiếu `19` sách `PUBLIC-DOMAIN`.
  6. Bộ đếm bước `0-PII` `/api/admin/buoc/report` tự chạy (ngừng nhắc gửi link 10 người quen).

## ⏭️ Sắp tới — Hàng đợi QA Ca 299 (đợt kế tiếp sau live `v5`)
1. **`P1-02`:** Kỳ Môn Đàm Liên đọc đúng giờ sinh `1988-06-05 23:30` thay vì giờ hiện tại `2026-12-29` và sửa chữ `"()"`.
2. **`P1-03`:** đồng bộ `YI_ZI_CONVENTION=late` xuống `engine/yi_wiki/lich_conversion.py:64` và nối `day_pillar_convention` xuống UI/engine.
3. **`P1-04`:** cho khách vãng lai xem trước `Chân dung / Tử Vi / Bát Tự` không đụng tường đăng nhập ngay sau Trang đầu.
4. **`P2-01, P2-03, P2-04, P3-01`:** bỏ lặp đoạn Thiên Cơ & ghi chú mượn đối cung Quan Lộc; sửa tràn ngang Mai Hoa `390px`; phủ `loi_hao` Hà Lạc (`48/1.200`); thống nhất tuổi mụ/tuổi dương & typo `"quan-sát"`.
