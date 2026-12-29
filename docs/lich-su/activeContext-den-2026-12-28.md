# 📍 Đang làm gì ngay bây giờ

> "Bàn giao ca" giữa các phiên. **Cập nhật CUỐI mỗi phiên.**

**Cập nhật lần cuối:** 2026-12-29 (rạng sáng — hoàn tất `5/5 W-STRATA-01..05`, nạp `W05` *Nội Kinh / Tuân Tử / Băng Giám*, mở khóa `"tu_vi"` grounding & nâng 100% chuyên khảo hạt giống lên Kim Cương 12 tầng)

## Phiên 2026-12-29 (rạng sáng): Bồi đắp `W05` (`t_now`), khóa `"tu_vi"` & 100% Kim Cương (`92/99` → `114/114`)
- **Đã gộp trước đó trên `origin/main @ c34d30a1` (`DA_DO`, `Ca 289`):** trọn `PR #161`, `#162` và `5/5` gói `W-STRATA-01..05` (`#163..#167`: `packs=8 | diamond=92/99 | cards=182 | schools=12/12`).
- **Nhánh `agy/w05-tnow-tuvi-99`:**
  1. Nạp trọn gói `W05` (`oz-notebooklm main@d187cde`, `PUBLIC-DOMAIN`, `HTTP 200` `revid` + `sha256`): thay anchor trống của `dong_y_van_khi` bằng **8** chuyên khảo/thẻ *Hoàng Đế Nội Kinh — Tố Vấn* (quyển 1 & 19) và bổ sung **8** chuyên khảo/thẻ *Tuân Tử — Phi Tướng Thiên* / *Băng Giám* (kèm ghi chú dị bản Ngô Vinh Quang & khóa đạo đức `Hình < Khí < Thần < Tâm`, cấm PII sinh trắc) + **28/28** mục từ điển 4 cột vào `pack_hien_truong_tnow.json` (`0` URL rỗng).
  2. Nâng cấp **7** chuyên khảo hạt giống nền còn thiếu (`ha_lac`, `thiet_ban`, `chu_dich`, `ky_mon`, `hoang_cuc`, `phong_thuy`, `dong_y_van_khi`) trong `diamond_seeds_upgrade.json` → **`100%` Kim Cương (`diamond == total`)**.
  3. Bổ sung khóa `"tu_vi"` vào `SCHOOL_TOPIC_KEYWORDS` trong `engine/yi_wiki/strata12_grounding.py` (kèm test xác nhận sạch chữ Hán thô & `0` rò chéo phái).
  4. Lưu ý vận hành `ADR-0026`: kiểm sống `https://kinhdich.online/api/wiki-12-tang/overview` sau khi kéo ảnh Docker GHCR mới lên máy chủ.

## Phiên 2026-12-28 (khuya): Mũi Khoan Kim Cương (Lát 2 chạm mắt người đọc) & Phân giao 5 gói `W-STRATA-01..05`
- **Nhánh `agy/mui-khoan-kim-cuong-wiki-12-tang` (chồng trên `PR #161` `4/4` xanh, chờ CEO/dev chính gộp):**
  1. Long mạch không đụng tệp `engine/yi_wiki/packs/*.json` (`diamond_t0_bat_tu.json`, `diamond_tq_mai_hoa_luc_hao.json`, `diamond_tnow_nhan_tuong_hoc.json`) + `strata12_packs.py` (ghi đủ 6 bảng SQLite) + cổng giữ đích `strata12_ratchet.py --strict` (8 cửa ải + tiến độ 5 gói `W-STRATA-01..05`).
  2. Nối lá số Bát Tự thật `do_vuong.ty_le_phe_minh >= 80%` vào `strata12_grounding.py`, `engine/ai/agents.py:150` (`chart_data=chart_data`), và cuối `engine/ai/la_cho_sage._bat_tu`.
  3. Mở 3 endpoint công khai `api/wiki_strata12.py` (`/api/wiki-12-tang/overview`, `/monographs/{slug}`, `/simulate-route`), cập nhật `tests/test_route_inventory.py` + `tests/api_route_inventory.txt`.
  4. Dựng màn `client/webapp/src/components/wiki/WikiChuyenKhao12Phai.vue` ngay trong `Thư viện → Chuyên khảo 12 phái` (0 `v-html`, 0 tím AI, 0 `transition: all`) + `WikiChuyenKhao12Phai.test.js`.
  5. Bổ sung Bẫy 8 & bảng phân công 5 gói `W-STRATA-01..05` vào Cẩm nang dev; thêm `tests/test_strata12_diamond_api.py`, tăng `EXPECTED_FILES=231` trong `scripts/ci/gate.sh`.

## Phiên 2026-12-28 (đêm): Thi công thí điểm Tháp 12 Tầng (Chặng 1–2 + hạt giống 12 phái) & Cẩm nang dev (`ADR-0048`)
- **Nhánh `agy/wiki-12-tang-pilot-va-cam-nang-dev` (chờ CEO/dev chính duyệt gộp, không tự merge):**
  1. Vá bẫy đóng gói Docker cho `engine/yi_lexicon/corpus_waves.py` (`PR #156`): mở riêng `docs/nghien-cuu/du-lieu-thi-diem/*.json` trong `.dockerignore`, thêm `COPY ... ./embedded_data/du-lieu-thi-diem/` trong `Dockerfile`, fallback đường dẫn trong `corpus_waves.py`, khóa test ở `tests/test_loi_nhac_len_may_chu.py`.
  2. Dựng lõi `engine/yi_wiki/strata12.py` (6 bảng SQLite `foreign_keys = ON`, Vòng 12 góc `t_0/t_query/t_now` khép bằng `nhan_tuong_hoc`, AST vị từ fail-closed, cổng bản quyền `PUBLIC-DOMAIN`, Router 3 bậc `1 vào - 1 nghỉ`, `verify_monotonic_ratchet`, SVG Sơn Mài/Giấy Dó chống XSS) + `strata12_seeds.py` (12/12 phái, 100% nguyên văn kiểm chứng).
  3. Mở khóa căn cứ sách sạch cho 8 môn trong `engine/ai/expert_context.py` qua `strata12_grounding.py` (chặn rò chéo Tử Vi, lọc chữ Hán thô theo `ADR-0044`, giữ `mai_hoa` ngoài `_STRATA12_AGENTS`).
  4. Ghi [`ADR-0048`](decisions/0048-thap-12-tang-vong-12-goc-va-cam-viet-tay-tung-sach.md) + [Cẩm nang triển khai cho dev](nghien-cuu/2026-12-28-cam-nang-trien-khai-wiki-12-tang-cho-dev.md) (7 bẫy xương máu + bảng chia việc Chặng 3–6 không đụng tệp).
  5. Thêm `tests/test_strata12_wiki.py` (`0` skip, `:memory:`), cập nhật `tests/gate_files.txt` và `EXPECTED_FILES=230` trong `scripts/ci/gate.sh`.

## Phiên 2026-12-28 (tối): Rà soát toàn vòng & Trị gốc rễ giọng dịch AI / Việt hóa thuần Việt (`PR #147`)
- **CEO chỉ đạo:** *"soi từng chữ, từng khung hình, cái nào còn chưa thuần việt, còn dịch kiểu AI thì tìm nguyên nhân gốc rễ và hiệu chỉnh luôn cho anh nhé. rà hết 1 vòng giao diện đi"*.
- **5 gốc rễ đã trị tận nơi:**
  1. **Bảng đổi chữ nghề & lỗi OCR máy chủ (`engine/tinh_hoa/loi_de.py`, `doc_cung.py`, `tests/test_tu_vi_muoi_hai_cung.py`):** thêm mẫu ngữ cảnh trước từ đơn (`đều ở chỗ sáng, thuận thế`, `ở chỗ sáng, thuận thế`, `bị hãm tối`, `Khi sao sáng:`, `với nam/nữ giới thường thấy`, `sao chính gắn với`), sửa lỗi quét chữ (`mưa thêm nhà`, `Hỏa Tịnh`, `tịnh hệ`, `Có điểu`, `nhiểu`); sửa câu tự soi cung Quan Lộc (`làm mình quên giờ` → `say mê quên cả thời gian`). Không đổi `van_tay(cau)`.
  2. **Văn phong dịch máy ở mặt tiền (`tom_tat_doi_thuong.py`, `api/topup.py`, `engine/payments/topup.py`, `tranhChuTinh.js`, `TrangChu.vue`, `HopTranhSao.vue`, `PheuMoKhoa.vue`, `DeepReadingPanel.vue`):** xóa giọng dịch từ tiếng Anh (*vận hành điểm mạnh, dịch chuyển về, thời gian chất lượng, dự án sáng tạo, trục giá trị, quản trị nguồn lực, tư duy phản biện, vùng an toàn*) và bỏ thuật ngữ nội bộ (`ĐỌC ĐỒNG DẠNG`, `BẢN ĐỒ KHÍ CHẤT`, `HỌA ĐỒ MỆNH`).
  3. **Bìa sách `bich-hoa-dai-van.webp`:** thay bằng tranh cây bút lông vàng mở trang sách cổ cắt từ `153-van-xuong.webp` (`480×520`, `51.4 KB`) — **0 chữ Hán, 0 số tuổi cứng, 0 sắc tím**.
  4. **Thanh điều hướng, nút đọc, trợ lý nổi, ví xu (`App.vue`, `ReadingControls.vue`, `useReadingPrefs.js`, `SchoolIcon.vue`, `YiHermesChat.vue`, `HoiHermesPanel.vue`, `UserBadge.vue`, `WalletModal.vue`, `NapXuQrModal.vue`, `RedeemCodeWidget.vue`):** bỏ tên Hy Lạp `Hermes`, `GPS`, `Pytago`, `OZFREIGHT`, `Sepia`, `Thoải` (sửa gốc `useReadingPrefs.js` thành `Vừa`), `fallback`, `token`, xưng hô cứng `Anh`; xóa sạch màu tím `#c4b5fd`/`#f0abfc`/`#a5b4fc` trong `SchoolIcon.vue` và inline style tab Mai Hoa (`App.vue`).
  5. **12 màn khám phá phụ (`MyPublicationsPanel`, `GPSPanel`, `HealthPanel`, `KyMonPanel`, `DangSonPanel`, `SettingsPanel`, `PersonalResonance`, `BirthShareButton`, `ChanDungPanel`, `QuickTasksPanel`, `TimGioSinh`, và 6 màn Chiêm tinh phương Tây):** Việt hóa trọn vẹn tiêu đề/nút/thông báo, ẩn chi phí `$`/tên model với khách thường (`isOwner`), bỏ màu tím `#6366f1` ở `PersonalResonance.vue`. Không chạm 14 tệp thuộc `PR #150/#151/#153`.

## Phiên 2026-12-28 (cuối chiều): Nâng cấp Tư Duy Hội Họa Đông Phương & Họa Đồ Chủ Tinh (PR #147)
- **CEO chỉ đạo:** *"Dùng tư duy hội họa nâng cấp mạnh giao diện lên em"*.
- **Đã chế tác 2 bức họa trang trí bằng `Pillow`** (cắt chuẩn từ kho tranh sơn mài có sẵn trong dự án, `0` phụ thuộc API ngoài): `client/webapp/public/art/bich-hoa-tinh-ban.webp` (`640×800`, `93.8 KB`, tranh Thiên bàn không chữ) và `client/webapp/public/art/bich-hoa-dai-van.webp` (`480×519`, `76.5 KB`, tranh biểu tượng Ba Cổng Đại Vận cắt bỏ tiêu đề và hộp chú thích ngoài).
- **Đã thêm bộ tra cứu & hộp ngắm tranh:**
  - `client/webapp/src/lib/tranhChuTinh.js` (+ `tranhChuTinh.test.js`): ánh xạ tĩnh đủ **14 Chính Tinh**, 15 phụ tinh và 3 bức biểu tượng (`Vô Chính Diệu`, `Đại Vận Kiếm Đồ`, `Kết Tâm An`) có dấu tiếng Việt chuẩn kèm 2 mặt **Khi sáng / Khi lệch**; đảm bảo 4 tấm bình phong không trùng ảnh.
  - `client/webapp/src/components/HopTranhSao.vue`: Hộp ngắm tranh lớn (`Lightbox`) qua `<Teleport to="body">`, đóng bằng `Escape`.
- **Đã tái cấu trúc 6 tệp giao diện theo bố cục hội họa (`main.css`, `TrangChu.vue`, `ONgaySinh.vue`, `BonTheKetQua.vue`, `PheuMoKhoa.vue`, `QuickTasksPanel.vue`):**
  1. Khung bo-tê bảo tàng `.yi-art-mat`, hoa văn 4 góc cổ thư `.yi-corners`, luồng sáng nến ấm `--read-chiaroscuro` và vân hạt sơn mài/giấy dó SVG nhẹ cho cả 3 chủ đề sáng/tối (giữ bất biến `khungChuaCuaSo.test.js`).
  2. Màn mở đầu bất đối xứng `1.12fr : 0.88fr` có Bích họa Thiên bàn 12 cung bên phải + ô `Giờ/Phút` thoáng không gãy dòng (`ONgaySinh.vue`).
  3. Hoành Phi Đôi cá nhân hóa trưng **Họa Đồ Chủ Tinh cung Mệnh** thật (bấm mở ngắm tranh lớn); trên điện thoại `390×844` xếp cân giữa dạng biển bảo tàng không che khuất tranh.
  4. Bình Phong Tứ Bình đánh số La Mã `I–IV` đính 4 tranh sao thu nhỏ (`Cameo 54×81px`) + trục 8 chặng chuyển sắc vàng kim; Ấn Phẩm Sổ Tay 10 chương trưng bìa sách `bich-hoa-dai-van.webp` + huy hiệu `ẤN PHẨM TRỌN ĐỜI` trên gói `99 xu`.
- **Kiểm chứng:** `vitest` **39/39 tệp (334/334 ca)**, `gate.sh` **`EXIT=0` (4173 passed, 6 skipped)**, đã tự đọc & tinh chỉnh từ 10 ảnh chụp trình duyệt thật (`1440×900` cả nền tối & `Giấy mềm`, Lightbox, `390×844`). Đã gộp `PR #154` (`docs-only`, `0` PII/secrets).

## Phiên 2026-12-28 (chiều): Nâng cấp năng lực `design-craft` & Thẩm mỹ "Sơn Mài Hắc Kim & Chu Sa" (PR #147)
- **CEO góp ý thẳng:** *"giao diện quá đơn điệu, hiệu ứng, tương phản, chữ nổi bật đều yếu... tự tìm skill, repo nâng cao kỹ năng thiết kế."*
- **Đã trang bị bộ kỹ năng mới:** tải & đóng gói plugin `design-craft` (`~/.gemini/config/plugins/design-craft`, `disabled: false`, đủ 3 tệp `LICENSE`) gồm 6 kỹ năng từ `pbakaus/impeccable` (`Apache-2.0`, ★131.8k), `Leonxlnx/taste-skill` (`MIT`, ★134.3k), và `emilkowalski/skills` (`MIT`, ★68.8k); cập nhật sổ radar (`radar-check.mjs`, `docs/tech-radar.json`) và lưu báo cáo `nghien-cuu/design-craft-son-mai-2026-12-28.md` trên `ai-memory`.
- **Đã nâng cấp 8 tệp giao diện (`index.html`, `main.css`, `TrangChu.vue`, `ONgaySinh.vue`, `BonTheKetQua.vue`, `PheuMoKhoa.vue`, `QuickTasksPanel.vue`, `LaSoLuoi.vue`):**
  1. Xóa xung đột nền xanh lạnh `#0a1118` vs nâu bùn; chuyển hẳn sang **Sơn Mài Hắc Kim & Chu Sa** 3 tầng bề mặt (`#0d0a08` → `#15110d` → `#1b1510` → `#241c15`), tiêu đề trắng ngà `#fffaf0` (`>16:1`), chữ phụ `#baa78b` (`>7:1`), thêm sắc **Đỏ Chu Sa Ấn Triện** (`#d94832` / `#ff7862` trên nền tối, `#b8321f` / `#9e2615` trên Giấy Dó), mép sáng trên + bóng đổ có hướng.
  2. Màn mở đầu `TrangChu` thành **Bàn Chiêm Cứu Cổ Thư** có họa tiết SVG Thiên Bàn đồng tâm, đường gạch đôi chu sa–vàng kim, công tắc gạt rãnh sâu, nút vàng ánh kim `:active { scale(0.98) }`, và **Hoành Phi `MỆNH BÀN`** kèm dấu triện vuông Chu Sa.
  3. `BonTheKetQua`: in đậm trắng ngà vế đầu từng ý (`tachY()`), khung `Tự soi:` có nền lót ấm, trục 8 chặng có đường vàng đã đi qua + tâm Chu Sa nhịp thở `yiPulseHalo`, mở màn lệch nhịp `yiCardIn` (`prefers-reduced-motion`).
  4. `PheuMoKhoa`: gói tiêu điểm `99 xu` nổi bật bằng sơn mài ánh kim + điểm Chu Sa; `QuickTasksPanel` & `LaSoLuoi` lên thẻ nổi, ô biểu tượng vàng, hover trượt mũi tên.

## Phiên 2026-12-28: Đồng bộ toàn diện 22 tệp giao diện khách hàng & chủ đề Giấy mềm (PR #147)
- **CEO hỏi:** *"ra soat het giao dien chua em ?"* — xác nhận đợt trước mới làm 5 thành phần nửa trên `Trang đầu`, nay đồng bộ tiếp 17 thành phần khách hàng + `styles/main.css` + `ReadingControls.vue` (đã quét `0` mã tím AI & `0` `transition: all` trên 22 tệp sửa).
- **Đã sửa:**
  1. `styles/main.css`: bổ sung `--read-fg`, `--read-text-soft`, `--read-muted`, `--read-accent` cho cả 3 nền (`sepia`, `dark`, `paper`) và đồng bộ toàn bộ khung `.app-shell:has(.workspace-editorial)` sang nền kem ấm khi chọn `Giấy mềm`.
  2. Nửa dưới `Trang đầu` & công cụ nhanh (`QuickTasksPanel.vue`, `LaSoLuoi.vue`, `MuoiHaiCung.vue`, `GopY.vue`, `ActivePersonBar.vue`, `TimGioSinh.vue`, `wiki/AuspiciousDayPanel.vue`): lưới biên tập 2×2 kẻ chỉ `1px`, bỏ màu cầu vồng/tím AI/emoji tiêu đề, giữ nguyên `Test-Safe DOM`.
  3. Tài khoản & Ví xu (`MoiDangKy.vue`, `UserBadge.vue`, `OnboardingModal.vue`, `WalletModal.vue`, `RedeemCodeWidget.vue`): bỏ xanh dương `#2563eb`/xám đen `#0f172a`/gradient tím, chuyển sang `var(--read-surface)` + `var(--accent-gold)`.
  4. Màn mũi nhọn & phụ trợ (`HoiHermesPanel.vue`, `DeepReadingPanel.vue`, `BaiDocSau.vue`, `TabIntro.vue`, `ChanDungPanel.vue`, `MyPublicationsPanel.vue`, `YiHermesChat.vue`, `WikiPopup.vue`, `ReadingControls.vue`): sửa lỗi chữ trắng trên nút `Giấy mềm` trong hộp `A+`, dùng `var(--font-display)` và biến màu `--read-*`.
- **Còn lại ngoài đợt khách hàng (chuyên sâu/nghiên cứu/quản trị):** `ChieuDomKinhPanel.vue`, `BatTuPanel.vue`, `LuuVanDashboard.vue`, `DoGiaiPanel.vue`, `BookDetail.vue`, `LexiconPanel.vue`, `PheMenhNgan.vue`, `TuViLaSoPanel.vue`...
- **Trạng thái PR mở:** `PR #147` (đang cập nhật), `PR #150` (CI xanh), `PR #151` (CI xanh). Chưa gộp chờ CEO chốt deploy.

## Phiên 2026-12-27 (tối): Cải tiến hành trình khách hàng Free → Paid & Demo nạp xu — ADR-0047
- **CEO:** *"người dùng chỉ muốn biết ngay kết quả... cần hành trình đơn giản, hấp dẫn từ free tới muốn trả phí... triển khai demo trước."*
- **Nhánh `agy/hanh-trinh-khach-hang`**, mở PR chờ CEO duyệt gộp (chưa đẩy lên `main`).
- **Đã làm:**
  1. Cửa vào 1 chạm (`ONgaySinh.vue`, `App.vue`): thêm công tắc **Dương / Âm lịch** (tra tháng nhuận + chặn ngày 30 tháng thiếu), giờ sinh kèm canh giờ, thu gọn menu khách thường thành 3 nút + 1 dropdown *Khám phá thêm*.
  2. Sửa lỗi dịch dấu `_new_moon` và lỗi cắt số âm `int(l / 2pi)` trong `_sun_longitude` của `core/lunar_calendar.py` (khớp lịch âm cả giai đoạn trước và sau năm 2000, sửa cả tháng nhuận `2023` lẫn `29` năm nhuận trước `2000`).
  3. 4 thẻ kết quả đời thường tức thì (`tom_tat_doi_thuong.py`, `BonTheKetQua.vue`) lên vị trí số 1 (`0đ` LLM), bàn cờ 12 ô và trích dẫn sách thu gọn ngay dưới.
  4. Phễu 3 nấc (`PheuMoKhoa.vue`): Đọc thử Phần 1 → **Vận năm nay 19 xu** (lưu cache `van_nam_unlocks`) → **Sổ tay 99 xu + nút tải sách PDF (`WeasyPrint`)**.
  5. Nạp xu QR Demo (`NapXuQrModal.vue`, `api/topup.py`, `engine/payments/topup.py`): mặc định `YI_TOPUP_MODE=demo` (khách thường tối đa 1×20 xu, chủ trang không giới hạn); sẵn đầu chờ webhook `SePay` (`Apikey`) & `payOS` (`HMAC-SHA256`) chống cộng trùng và đối soát lệch tiền.
  6. **Nâng cấp thiết kế theo `google-gemini/demolab` v1.3.0 (`Apache-2.0`):** cài gói kỹ năng `demolab` (`gemini-frontend-design`, `research-visuals`, `deep-research`, `nano-banana-parallax`) lên Mac M4, đăng ký `yi-chronos` vào `radar-check.mjs` + bổ sung vào `docs/tech-radar.json`; nâng cấp mặt đọc khách theo chuẩn biên tập sách Đông phương (`Noto Serif` + `Be Vietnam Pro`, công tắc gạt liền khối `Nam/Nữ` & `Dương lịch/Âm lịch`, xóa sạch viên thuốc trang trí và hộp lồng hộp, nút `Đăng nhập / Đăng ký` viền vàng dịu, ô `Giờ` `span 2` trên điện thoại `390×844`) và thêm **2 biểu đồ SVG trừ giản (`0đ` LLM)**: **Trục 8 Chặng Đại Vận** (`BonTheKetQua.vue` + `dai_van_list` từ `tu_vi_3layer.py` / `la_so_input_builder.py`) và **Dải nhịp 12 tháng Vận năm nay** (`PheuMoKhoa.vue`).
  7. **Đã gộp `PR #148`** (`docs-only`: thí điểm Gemini Notebook & Từ điển 4 cột Trích Thiên Tủy) vào `main` sau khi CI 2/2 + Vercel xanh.
- **Việc kế (Đèn Đỏ khi CEO muốn thu thật):** Gắn biến môi trường `YI_TOPUP_MODE=sepay` (hoặc `payos` — khuyến nghị kênh `payOS` riêng theo chuẩn nội bộ OZ `cong-thanh-toan.md`), thử giao dịch thật `10.000đ`.

## Phiên 2026-12-27: hai câu hôn nhân nữ ở trang Tứ Trụ — ADR-0037 mục 51
- **Phiên khác báo**, em mở sách đối chiếu và thấy đúng: câu tr. 466 bỏ sót chữ «vượng», câu tr. 478 không đòi can ngày.
  CEO: «Duyệt gộp». **PR #145 đã gộp và lên máy chủ 27/12/2026** (`main` = `dee32013`). So 300 lá giả (220 nữ, 80 nam) trên máy chủ trước và sau: câu «quan sát là dụng thần» từ 80 xuống 5 lá, câu «tranh hợp» từ 10 xuống 2 lá, không câu nào khác thêm hay mất; ngoài ra chỉ đổi con số phần trăm và phép đếm khen, dặn ở mục Hôn nhân. Gói cũ giữ ở máy chủ: `yi-chronos:truoc-pr145`.
- Bảng tỉ lệ đo lại cả sổ: các câu khác lệch 0,1–0,2 vì lần đo trước chưa có phép lùi giờ 1943–1975 (ADR-0040).

## Phiên 2026-12-26 (tối): lời sách về các cung của đại vận, lưu niên — ADR-0046
- **CEO:** "Sửa luôn". Nhánh `fix/tu-vi-luat-van-han`, **chờ CEO cho gộp và đưa lên**. Kho không đổi; bảng mới `data/tu_vi/luat_van_han.json` nằm trong gói.
- **Sửa gì:** ba màn Đại vận, Lưu niên, Vận hạn trước gắn câu vào cung gốc cùng tên; nay đếm cung từ chỗ vận đang đứng, khớp sao mới hiện, có ghi vì sao.
- **Lên máy chủ xong:** mở ba màn ấy bằng một lá nam, một lá nữ; mỗi câu phải có cung, lý do, trang sách.
- **Việc kế:** câu «Toàn Thư» bản dịch chữ Hán lọt lưới (roadmap), và ý 1045654.

## Phiên 2026-12-26: máy tìm giờ sinh thêm lớp kiểm thứ hai; hội đồng có lưới cho câu bản dịch chữ Hán — ADR-0045
- **CEO:** "Đưa dấu hiệu mới vào trang, sửa lỗi luôn". PR #142, **đã gộp và lên máy chủ 26/12** (`f4a6a11a`). Kho và tệp dữ liệu không đổi.
- **Tìm giờ sinh:** thêm vòng Thái Tuế của Mệnh và của Thân, cung Thân đóng, các quãng đại vận đã qua (`engine/gio_sinh/tim_gio.py`, lớp `nhom: "them"`).
  Còn ba giờ liền nhau thì trước thường dừng ở "chưa tách được" (206 trên 300 ca thử), nay còn 9. Số ấy đo máy theo luật của sách, chưa đo trên người thật.
- **Hội đồng:** câu hỏi kiểu "Bao giờ thì tôi giàu" nay được nhận là hỏi cung Tài Bạch và hỏi thời điểm; câu bản dịch chữ Hán của «Toàn Thư» qua thêm
  một lưới (`la_cho_sage._han_vuong`) rồi mới tới sage: 880 lượt câu trên 300 lá thử còn 425.
- **Đã thử trên máy chủ** (ngày sinh giả): khách lạ mở «Không nhớ giờ sinh?» thấy «Phần kiểm thêm»; một bài sage Tử Vi thật cho câu "Bao giờ thì tôi
  giàu" đọc đúng cung Tài Bạch và vận đang đi, sao và mốc tuổi trong bài khớp khối dữ liệu (ADR-0045, phần bổ sung).
- **Đã chuyển cho phiên Tử Vi:** kho bản dịch chữ Hán có câu dịch lặp, câu cụt; khối vận hạn trả cho giao diện còn luật "cung vận" chưa lọc theo lá.
- **Dòng đầu bảng mười hai cung (PR #143, CEO: "Sửa luôn rồi gộp chung đi em"):** bảng đưa cho sage Tử Vi chỉ kể 27 sao cùng Tuần, Triệt mà dòng đầu
  nói "sao ngoài bảng này là không có"; 230 trên 360 khối thử có câu sách về một sao nhỏ ở chính cung đang đọc. Nay dòng đầu kể tên từng sao bảng
  chịu trách nhiệm (lấy từ chính dữ liệu dựng bảng) và nói riêng về sao nhỏ (`la_cho_sage._bang_tu_vi`; ADR-0045, bổ sung thứ hai).
- **Chuyển thêm cho phiên Tử Vi:** bộ lọc câu gán Hóa sai (`bien_tap.bo_hoa_la`) xét theo dòng nên còn thưa; "Quan Phù" là tên của hai sao ở hai
  vòng; câu về Thiên Mã mang ghi chú của máy chỉ là một dòng dữ liệu (`sao_noi_dung` 16081).
- **Chưa làm:** một lượt hội đồng đủ nhiều sage; đo máy tìm giờ trên người biết chắc giờ sinh.

## Phiên 2026-12-24 (chiều): gieo quẻ Mai Hoa theo âm lịch, khoá sổ quẻ — ADR-0043
- **CEO:** "Lập kế hoạch cẩn thận đi rồi làm" (nối tri thức vào bài luận). [Kế hoạch](design/KE-HOACH-NOI-TRI-THUC-2026-12-24.md).
- **Nhánh `fix/mai-hoa-gieo-dung-que`**, PR #133, đã gộp và lên máy chủ 24/12 (`6a77d4dd`); người lạ mở sổ quẻ nay nhận 401.
- **Lên máy chủ:** kho không đổi. Lên xong thì `GET /api/yi-wiki/predictions` không đăng nhập phải trả 401.
- **Việc kế:** phần dưới đây.

## Phiên 2026-12-24 (chiều, tiếp): Mai Hoa đọc bằng câu sách theo điều kiện — ADR-0044
- **Nhánh `feat/mai-hoa-cau-sach-theo-dieu-kien`**, PR #134, đã gộp và lên máy chủ 24/12 (`a41c0bb1`).
- **Có gì:** lời Kinh đủ 64 quẻ và 384 hào (`core/loi_kinh.py`), 231 câu kèm điều kiện và trang (`engine/yi_wiki/mai_hoa_sach.py`), màn hình bốn bước, ô gieo quẻ
  lên đầu trang Mai Hoa, «So các quẻ» nhận giờ đồng hồ, hội đồng gieo quẻ khi khách chọn Mai Hoa. Bỏ máy chấm điểm cũ.
- **Sửa kèm:** hỏi cùng câu cho người thứ hai trong ngày từng nhận bài của người thứ nhất; môn không có kệ sách riêng thôi mượn câu Tử Vi.
- **Lên máy chủ:** kho không đổi; hai bảng mới nằm trong gói (`embedded_data/`). Lên xong thì gieo một quẻ trên trang thật và đọc hết.
- **Đọc trên trang thật lộ hai chỗ** (ADR-0044, bổ sung): máy viết nói ngược một thế, nay mã bỏ câu ấy; câu về bệnh, sinh nở thì
  **CEO chốt 25/12: đăng như mọi câu sách, không kèm lời nhắc thầy thuốc hay luật y tế.** PR #140, đã gộp và lên máy chủ 25/12 (`29bee08e`).
  Sáu câu nặng nhất («không qua khỏi»…) cũng hiện thẳng (CEO: "hiển thẳng"), chỉ không đưa cho máy viết: PR #141, đã gộp và lên máy chủ 25/12 (`65374e02`).
- **Chưa làm:** Hà Lạc, Hoàng Cực theo cách này. Xem khách có dùng không rồi mới làm.

## Phiên 2026-12-24 (tối): Kỳ Môn hết báo lỗi ở cách theo khắc, lùi giờ 1943–1975 — ADR-0039, bổ sung 2
- **CEO:** "Đưa lên luôn. Và hoàn thành goal". Nhánh `fix/ky-mon-phut-va-lui-gio`, **chờ CEO duyệt gộp.** Kho và tệp dữ liệu không đổi.
- **Cổng nhận ngày giờ rời từng ô** (`year`, `month`, `day`, `hour`, `minute`) nay cũng bị `tests/test_lui_gio_moi_cong.py` quét.
- **Còn ngỏ:** bàn theo khắc chưa có sách đối chiếu; cách Trí nhuận chưa so với phép của sách.

## Phiên 2026-12-24 (chiều, sau cùng): Kỳ Môn đổi trụ tháng, tiết khí đúng phút — ADR-0039, phần bổ sung
- **CEO:** "sửa luôn trụ tháng bên Kỳ Môn". PR #137, **đã gộp và lên máy chủ 24/12** (`8440ca0f`).
- **Lộ thêm khi đo:** tiết khí của Kỳ Môn trễ đúng một giờ (so giờ Việt Nam với giờ Bắc Kinh), kéo theo cục và cả bàn. Đã sửa cùng.
- **Đã lên máy chủ cùng ngày:** mục "Cùng chiêm nghiệm" ở trang Vũ trụ hiện tại, PR #127 (`a62b4373`).

## Phiên 2026-12-24 (chiều): nguyên lý gốc của Tứ Trụ — ADR-0042
- **CEO:** "Ko có nguyên lí gốc thì luận giải kiểu dịch sách cho vui hả em?" PR #132, **CEO duyệt, đã gộp và lên máy chủ 24/12** (`main` = `e01d9018`).
- **Đã làm:** mục «Vì sao lá này đọc như vậy» trên trang, có hình; bộ đo 386 lời bình vận đọc tay từ «Trích Thiên Tủy Xiển Vi»; tài liệu vòng 8.
- **Kết quả chính:** lẽ cân bằng một mình đúng 201/386; phe mình từ 80% thì lật ngược (vận ghìm được khen 2/21). Bảng điều hầu có gốc ở «Cùng Thông Bảo Giám».
- **Chưa được:** lá yếu chưa ra lẽ nào; các lẽ này chưa giúp chọn dụng thần hay hơn, nên dụng thần giữ nguyên.
- **Kiểm sau khi lên:** 60 lá giả chạy trên máy chủ trước và sau: 60 lá đều có mục mới, 60 nội dung khác nhau, các mục cũ không đổi.
  Chưa xem trang của khách ĐÃ đăng nhập trên máy chủ thật (không tạo tài khoản ở đó). Bản cũ giữ ở máy chủ với tên `yi-chronos:truoc-pr132`.

## Phiên 2026-12-24 (trưa, sau cùng): trang Tứ Trụ theo sách đã lên máy chủ — PR #121, ADR-0037
- **CEO:** "Duyệt gộp". Bản trên máy chủ là `01600b1b`; năm lá thử (kể cả người sinh ở miền Nam năm 1970) giống hệt máy dev từng chữ.
- **Cổng kiểm tra từng quá 25 phút trên GitHub:** mỗi lần lập lá máy quét lại 91 ngày lịch để tìm tiết khí. Nay cả hệ đọc chung một bảng theo năm,
  `core.tiet_khi.ngay_co_tiet_khi`; cổng còn chừng 9 phút. Đừng quét ngày bằng `sxtwl` ở nơi khác.
- **Ghép với ADR-0040:** giờ đã lùi là mốc cho bốn trụ, tuổi khởi vận, tiết khí Hà Lạc và năm tuổi ở lịch tháng.
- **Chưa thử:** trang Tứ Trụ của khách ĐÃ đăng nhập trên máy chủ thật (không tạo tài khoản ở đó); đã thử trên máy dev với cùng mã.
- **Chờ CEO quyết:** các câu để ngoài sổ, "đọc hai cách", "Soi 4 Sách", mười tiêu chuẩn mệnh hợp cách (mục 7 của báo cáo).

## Phiên 2026-12-24 (trưa): lùi giờ đồng hồ 1943–1975 cho mọi lá số — ADR-0040
- **CEO:** "Làm luôn việc lùi giờ cho lá số 1943–1975 đi em". Nhánh `feat/lui-gio-dong-ho-moi-la-so`, PR #128, **CEO duyệt gộp và đưa lên 24/12.**
- **Cách làm:** giữ giờ trên giấy, chỉ lùi lúc tính, qua một cửa `core.doi_gio.gio_chuan`. Nơi sinh nằm ở ô `timezone` (`Etc/GMT-7`, `Etc/GMT-8`).
  Màn hình hỏi nơi sinh khi hai nơi khác nhau (`GioDongHo.vue`, `lib/dongHo.js`, cổng `GET /api/gio-sinh/doi-gio`).
- **Không khách cũ nào đổi lá:** kho máy chủ không có hồ sơ nào sinh trong quãng này. Kho không đổi cấu trúc.
- **Thêm cổng hay màn hình có ngày sinh:** xem mục Hệ quả của ADR-0040; quên lùi thì `tests/test_lui_gio_moi_cong.py` đỏ.
- **Việc để lại:** ứng dụng chat gửi nơi sinh theo hợp đồng mục 6 (CEO xác nhận 23/12 là chưa gọi cổng tìm giờ).

## Phiên 2026-12-24 (chiều): câu của kho cũ hiện trái với lá — ADR-0041, bổ sung
- **PR #138**, đã gộp và lên máy chủ 24/12 (gói `6a77d4dd`, chung với #133, #137): thêm câu mở đầu bằng tên cặp sao không có dấu ngoặc, riêng sách Trung Châu.
- **PR #136**, đã gộp và lên máy chủ 24/12 (`ac4c19ad`): `khop_la.doc_mo_dau` + `trai_mo_dau`, dùng ở `cross_school._doi_chieu_la` (cửa chung của trang và bài máy viết).
- **Lên máy chủ:** chỉ đổi mã; kho và `data/tu_vi/` không đổi.

## Phiên 2026-12-24 (trưa): sáng, tối xét theo bảng của từng sách — ADR-0041
- **PR #131**, đã gộp và lên máy chủ 24/12 (`09984284`): thêm bảng sáng tối Trung Châu; câu của sách nào xét theo bảng sách ấy (930 trên 1.000 lá đổi
  ít nhất một câu); 22 câu "người sinh năm X" của Toàn Thư quyển 1 có lời "vì sao". Bảng hiện trên lá vẫn là Tân Biên.
- **Lên máy chủ:** chép `data/tu_vi/`; kho không đổi.

## Phiên 2026-12-24 (sáng, sau cùng): trả năm khoản nợ của kế hoạch Tử Vi — ADR-0038
- **Nhánh `feat/tu-vi-bon-phan-con-no`** = PR #124, dựng trên PR #123. Cả hai đã gộp và lên máy chủ 24/12 (`8687bc79`); thử trang thật đúng.
- **Đọc hai bài thật sau khi lên:** 383 câu, bộ soát không thấy câu nào trái lá, đọc bằng mắt còn một câu lẫn vận ("Năm nay Thái Dương hóa Quyền", thật ra là của
  vận mười năm) và vài chữ gõ hỏng ("đi xá"). Vá ở PR #126: bộ soát hiểu "năm nay" là năm đầu của bảng. Đã gộp và lên máy chủ 24/12 (`57309e7a`).
- **Đã làm:** Toàn Thư quyển 1 (289 dòng), Trung Châu quyển 1 mục mười hai cung (1.115 dòng rút gọn), 50 trên 61 ý có lời dẫn theo cặp sao, thử ba lối giải thích Hóa Khoa.
- **Câu về cái chết, tự hại, chuyện chăn gối của Trung Châu quyển 1:** CEO quyết "Đưa vào" 24/12. Nhánh `feat/trung-chau-q1-cau-nhay-cam`: 57 dòng, để riêng có lời dẫn, câu tự hại
  đi kèm số đường dây nóng (ADR-0038, phần bổ sung). PR #130, đã gộp và lên máy chủ 24/12 (`70fc110e`).
- **Lên máy chủ:** chép `data/tu_vi/` như mọi lần; kho không đổi. Lên xong thì đọc một bài thật.
- **Còn ngỏ:** 11 ý cặp sao; vì sao từng can lấy đúng sao ấy hóa Khoa; năm trang Trung Châu quyển 1 bản quét hỏng.

## Phiên 2026-12-24 (sáng): cửa sổ nổi mở ra ngoài màn hình
- **CEO:** "Còn việc thì dọn nốt đi em" (việc để lại của PR #116).
- **Lỗi thật trên trang:** bấm "Không chắc giờ sinh?" ở mục Bát Tự thì trang chỉ tối đi, cửa sổ nằm tận cuối trang. Do `.panel` và
  `.maihoa-page` mang `backdrop-filter`: trình duyệt neo `position: fixed` vào khung. Dính cả chi tiết quẻ (Bát Tự, Liên Hoa) và Phú Thái Vi.
- **PR #122, CEO duyệt gộp, lên máy chủ 24/12:** bỏ thuộc tính ấy khỏi hai khung; test `client/webapp/src/styles/khungChuaCuaSo.test.js`.
- **Bài học:** test giao diện không vẽ trang nên không thấy cửa sổ nằm ngoài màn hình; cửa sổ mới phải mở thật trên trình duyệt một lần.

## Phiên 2026-12-24: rà soát trang Tứ Trụ theo sách — ADR-0037
- **CEO:** "rà soát sách vở, thư viện, làm thật kỹ kết quả trang tứ trụ giúp anh nhé."
- **Nhánh `fix/tu-tru-ra-soat-theo-sach`** (đã gộp `origin/main` `0b58e9fa` vào): lịch theo giờ giao tiết; thần sát, vượng suy, cách cục,
  dụng thần theo «Dự đoán theo Tứ trụ»; bài luận và năm mục đời sống (hôn nhân, sự nghiệp, tài vận, sức khỏe, lưu niên) chỉ còn câu
  sách có số trang, khớp lá mới hiện, kèm tỉ lệ. [Báo cáo](design/RA-SOAT-TU-TRU-2026-12-24.md).
- **Đợt hai, cùng nhánh, cùng PR #121:** khối Hà Lạc lập quẻ theo sách Xuân Cang (sáu chỗ lệch đã sửa; quẻ Tiên thiên đổi ở 35% số lá,
  tuổi đại vận đổi ở 99%); gỡ khỏi trang "mệnh hợp cách", "thời quẻ", "luận giải sâu", "Soi 4 Sách"; mục Lục thân mới với 36 câu sách.
- **Đợt ba, cùng PR #121:** lá số có nạp âm, thai nguyên, cung mệnh (`engine/bat_tu/lay_cung.py`); chương 13 vào sổ; bảy cổng luận lập
  lá bằng `_lap_la_bat_tu`, tuổi không còn tính ở cổng; vận năm, vận tháng Hà Lạc (`engine/ha_lac/van_nam.py`); chỗ sách khác nói khác
  (`engine/bat_tu/di_biet_sach.py`). Cổng 214 tệp, 3.723 test; giao diện 224 test.
- **Đợt bốn, cùng PR #121:** mở trang thật trên máy dev bằng một tài khoản thử, đọc trọn trang, sửa bảy chỗ (mã máy
  `tiet_khi_3day_rule` lộ ra trang, khoảng tuổi dưới bốn trụ không nguồn, tháng lưu niên gọi bằng một chữ chi…). Mục chọn ngày ở
  cuối trang dựng lại thành lịch ngày chép theo «Chọn việc theo lịch âm» (`engine/yi_wiki/auspicious_day.py`; bảng hoàng đạo cũ
  sai hai chi mỗi tháng, điểm số và cờ do máy đặt đã bỏ). Gỡ `engine/bat_tu/auspicious_event.py` và hai cổng không nơi gọi.
  Cổng 214 tệp, 3.718 test; giao diện 228 test.
- **Chờ CEO:** duyệt gộp; quyết tám loại câu để ngoài sổ và ba việc của Hà Lạc, "Soi 4 Sách" (báo cáo, mục 6). Chưa đưa lên máy chủ.
- **Khi muốn nhìn trang thật trên máy dev:** chạy `uvicorn api.main:app` từ nhánh với `DATABASE_URL` và `YI_CHRONOS_DATABASE_URL` trỏ
  vào một thư mục tạm, để trống mọi khoá máy viết, dựng `client/webapp/dist` trước; đăng ký một tài khoản thử rồi đọc trọn trang. Trang
  Tử Vi báo lỗi ở môi trường này vì bản làm việc không có kho wiki, không phải lỗi của nhánh. Đừng chạy cổng kiểm tra cùng lúc với
  `npm run build`: mười một test sẽ bị bỏ qua vì `dist` đang dựng dở.
- **Khi đụng lịch ngày:** sách «Chọn việc theo lịch âm» số trang in = số trang PDF trừ 1; bảng 60 tuổi và ví dụ của sách nằm ở
  `tests/test_lich_ngay_theo_sach.py`. Sách Hoàng Tuấn bản chữ máy đọc hỏng nhiều trang, bản quét là `thư viện sách/Nguyen ly chon ngay
  theo lich Can Chi.pdf` (số trang in = PDF trừ 2 quanh tr. 150).
- **Khi cần mở ảnh trang sách:** bản quét ở `thư viện sách/bát tự/` của thư mục chính; `pdftoppm -r 100 -f <trang> -l <trang> -png`. Số
  trang PDF trùng số trang in ở cả hai cuốn (Thiệu Vĩ Hoa, Xuân Cang).
- **Khi đụng Hà Lạc:** phép nào cũng có trang sách ghi ngay trong hàm; mười một cấu trúc mẫu ở `tests/test_ha_lac_theo_sach.py`. Bảng trong
  bản chữ máy đọc có thể lộn cột (bảng 13): mở ảnh trang. Tuổi thì gọi `tuoi_ha_lac`, đừng tự trừ năm.
- **Khi thêm một câu sách Tứ Trụ:** thêm dòng vào `engine/bat_tu/so_doi_song.py` (câu nguyên văn, trang, điều kiện, lời "vì sao khớp"),
  rồi chạy `scripts/do_ty_le_so_doi_song.py` và `scripts/xuat_mau_giao_dien_bat_tu.py`; không thì cổng đỏ.
- **Khi đọc câu sách thành điều kiện:** tìm lá ví dụ sách tự luận cho câu ấy và chép thành test (`VI_DU_SACH`). Quy ước "đóng ở ngày",
  "gặp" đã chọn theo ví dụ sách, ghi ở `so_doi_song.QUY_UOC`.
- **Đợt năm, cùng PR #121:** chương 22 «Tính cách» vào sổ (38 câu, hiện trong bài luận); 40 lá sách tự luận (tr. 397–431) chép thành
  dữ liệu `engine/bat_tu/vi_du_dung_than.py`. So ra: vượng nhược trùng 20 trên 30 lá sách nói rõ, hành dụng thần trùng 16 trên 40.
  Trang nay báo «nên đọc hai cách» và bày dụng thần của cách đọc thứ hai cho chừng 35% số lá; số đo in ngay trên trang.
- **Khi sửa máy vượng nhược, cách cục, dụng thần:** chạy `PYTHONPATH=. .venv/bin/python3 scripts/doi_chieu_vi_du_dung_than.py`. Số
  trùng đổi thì bài kiểm `tests/test_bat_tu_vi_du_chon_dung_than.py` đỏ: chép khối `KET_QUA` mới vào tệp dữ liệu VÀ sửa các con số
  trong `LOI_DOI_CHIEU`, `do_vuong.LOI_KHOANG_GIUA`, `dung_than._cach_doc_thu_hai` (trang in các lời ấy). Đừng siết điều kiện cách cục
  bằng suy luận riêng: chạy `tests/test_bat_tu_cach_cuc.py` trước, lá mẫu của sách sẽ nói có được hay không.
- **Khi thay chuỗi trong tệp bằng kịch bản:** kiểm chuỗi cũ khác rỗng và xuất hiện đúng một lần trước khi ghi. Đợt năm, một lệnh
  `replace` nhận chuỗi rỗng đã chèn đoạn mới vào giữa từng ký tự của `so_doi_song.py` (đã khôi phục nguyên vẹn, chưa lưu vào git).
- **Đợt sáu (24/12, cùng nhánh, PR #121):** lá có cách đọc thứ hai thì mọi mục đời sống xét lại theo cách ấy (`engine/bat_tu/doc_hai.py`;
  `goi_muc` trả thêm `cach_doc_thu_hai`, Sự nghiệp có `nghe_cach_doc_thu_hai`, Lưu niên có `nam_cach_doc_thu_hai`); chương 23 có bảng
  `VI_DU_CHUONG_23` (sáu lá mới); chương 20 «Công danh» là mục `cong_danh` của sổ (28 câu), hiện trong phần Sự nghiệp; chương 17 để ngoài
  sổ (`CAU_DE_LAI["di_tu"]`). Tệp PDF Thiệu Vĩ Hoa gồm HAI phần: nhập môn 14 chương (tr. 7–216) và phần chính 24 chương (tr. 217–663).
- **Khi thêm một khoá vào kết quả `goi_muc`:** sửa cả bài kiểm đếm khoá ở `tests/test_bat_tu_luc_than.py`; chạy cả cổng, đừng chỉ chạy
  bài kiểm của tệp vừa sửa (đợt sáu cổng đỏ đúng chỗ này).
- **Đợt bảy (24/12):** `KET_QUA_DIEU_HAU` (46 lá: hành đầu bảng điều hầu trùng sách 26, phép tính điểm 19); `dung_than.dieu_hau` có thêm
  `hanh_dau`, `trung_cach_mot`, `trung_cach_hai`, `loi_o_la`, `loi_doi_chieu`; Sự nghiệp có `nghe_theo_dieu_hau`; Lục thân có
  `loi_bon_cung_nhap_mon`; `CAU_DE_LAI` nay mười hai loại. Dụng thần chính CHƯA đổi sang điều hầu: chờ CEO quyết.
- **Đợt tám (24/12):** `so_luan.LOI_DAI_VAN` đổi sang câu kết của tr. 284 (câu cũ là thuyết tác giả bác); `VI_DU_CHUONG_13` (15 lá), số đo điều
  hầu nay 31 trên 61, phép tính điểm 25 trên 61, đề nghị KHÔNG đổi dụng thần chính; `vi_du_khoi_van.py` + `dai_van.khoi_van_dem_hai_dau`;
  `luu_nien.LUC_HOP` Ngọ–Mùi hoá thổ. Máy thử `yi-tu-tru-thu` nay ở cổng 8817 (8794 có phiên khác dùng).
- **Đợt chín (24/12):** sổ có mục `muoi_than_tru`; `dung_than._thay_the_nhap_mon` (khoá `thay_the_theo_nhap_mon`); mốc đo thứ hai
  `vi_du_trich_thien_tuy.py` + `scripts/doi_chieu_trich_thien_tuy.py`. Sửa máy vượng nhược hay dụng thần thì chạy CẢ HAI kịch bản đối chiếu, rồi
  chạy lại `do_ty_le_so_doi_song.py` và `xuat_mau_giao_dien_bat_tu.py`. Bài luận chỉ còn các khoá có nơi hiện; thêm khoá thì thêm vào `MUC_HIEN_TREN_TRANG`.
- **Đợt mười (24/12):** `di_biet_sach.py` nay nhận giới tính và hành dụng thần, trả tới năm mục khác nhau mỗi lá; khoá mới `dong_dang_sach`; sửa câu
  trích thì chạy `scripts/doi_chieu_cau_di_biet.py <doc_gg>`. Câu nhiều vế trong sổ phải khai `ve=`. Quan hệ chi dùng chung `tam_hop_voi_la`.
- **Đợt mười một (24/12, cùng nhánh, PR #121):** `engine/bat_tu/suc_dung_than.py` (dụng thần có lực không), `luu_nien.chu_bi_chan` (vận, năm bị chặn, tr. 282),
  can với chi trong một vận (tr. 123); câu cùng nói, nói khác theo giới. Đã gộp PR #123–#125. Cổng 219 tệp, 3.886 test; giao diện 291 test. Phép chọn dụng thần
  giữ nguyên, lý do ở báo cáo mục 2l. **CEO duyệt gộp 24/12; PR #121 đã gộp + lên máy chủ 24/12 (`01600b1b`).**
- **Việc kế của Tứ Trụ:** máy hợp hôn trang Gieo Duyên chưa có nguồn từng dòng; nơi sinh (sửa cả hai trang Tử Vi, Tứ Trụ một
  lượt, đi cùng ADR-0033); lịch ngày: mười hai trực, hai mươi tám sao; Hà Lạc: lời hào đã soát, vận ngày.

## Phiên 2026-12-24 (rạng sáng): soát bài 99 xu với lá số — ADR-0036
- **Đọc trọn một bài 99 xu thật trên trang:** đặt sao nhầm cung, sai hợp xung, lộ chữ nội bộ. PR #120 vá.
- **CEO 24/12:** "Gộp dc gì thì gộp đi." PR #118, #119, #120 đã gộp; bản `7e8f8438` lên máy chủ sáng 24/12, trang đầu và ba lá thử đúng.
- **Đọc hai bài thật trên máy chủ sau đó:** còn ba lỗi (ADR-0036, phần bổ sung), vá ở PR #123, đã gộp và lên máy chủ 24/12 (`8687bc79`). Kho không đổi.
- **Đã làm:** `engine/tu_vi/soat_bai.py` so từng câu với lá; phần bốn trụ do mã viết; câu sách in kèm phải đúng nhánh của lá.
- **Năm khoản nợ của kế hoạch dọn sạch:** trả hết ở ADR-0038, xem mục trên.
- **Thêm điều gì cho máy viết:** mã biết chắc điều ấy thì thêm luật vào `soat_bai.py` kèm một câu sai và một câu đúng trong test.

## Phiên 2026-12-23 (nửa đêm): trang "Vũ trụ hiện tại" cho người mới — ADR-0034
- **CEO:** "học tập nghiên cứu, nâng cấp tối đa trang " vũ trụ hiện tại" làm sao để người mới vào thấy được mối liên hệ, hữu ích, trình bày thật đẹp nhé."
- **Nhánh `feat/vu-tru-hien-tai-ba-vong-quay`** (đã cập nhật lên `main` = `7e8f8438`): trang mới ở `client/webapp/src/components/vutru/`,
  số đo ở `engine/vu_tru_luc.py`, câu sách kèm trang ở `engine/vu_tru_can_cu.py`, cổng `POST /api/vu-tru/luc`. CEO duyệt gộp 24/12.
- **Bỏ khỏi trang:** nhãn Cát / Bình / Hung (lấy số dư chia ba), vòng sao Tử Vi mô phỏng, câu gợi ý viết sẵn, bảng điểm Thiên / Địa.
- **Sửa số đo:** tiết khí theo thời khắc chuyển tiết thật (phép cũ sai tiết ở 11,7% thời điểm thử), độ sáng trăng, Trực của ngày.
- **Cảnh 3D đã vẽ lại (khuya 23/12, CEO chê xấu):** `UniverseCore.vue` + phần toán `vutru/canh3d.js` (16 test). Sửa luôn lỗi bầu trời
  bị lật gương. Bảng "thật hay minh hoạ" ở cuối ADR-0034. Chưa đo tốc độ trên máy yếu.
- **Nút bật tắt tám phái trên cảnh 3D (24/12, CEO: "thêm nút tắt bật theo nhiều phái. Xong rồi duyệt gộp"):** `engine/vu_tru_phai.py` +
  `vutru/phai3d.js`. Thêm phái: một dòng có trang sách ở `PHAI_TREN_TROI`, một hàm tính ô, một màu ở `KIEU_VANH`.
- **Việc kế:** bảy việc ở mục "Việc lộ ra" của ADR-0034. Việc 7 (trụ tháng theo phút giao tiết) đã sửa ở ADR-0039, PR #125 đã gộp + lên máy chủ 24/12; mục 7 "Cùng chiêm nghiệm" thêm cùng ngày (ADR-0034, phần bổ sung); tuổi khởi đại vận Bát Tự đã có trong PR #121.
- **Khi thêm câu sách vào trang này:** thêm vào `engine/vu_tru_can_cu.py` kèm sách và số trang. Đổi hình dạng dữ liệu thì chép lại mẫu:
  `YI_UPDATE_MAU_VU_TRU=1 .venv/bin/python3 -m pytest tests/test_vu_tru_luc.py -q -k mau_cua_test`.
- **Lên máy chủ:** không cần chép tệp dữ liệu, kho không đổi.

## Phiên 2026-12-23 (đêm, sau cùng): dựng lại "Tìm lại giờ sinh" — ADR-0033
- **CEO:** "nghiên cứu làm kỹ cho anh tính năng tìm lại giờ sinh trong hệ thống em nhé."
- **Thấy gì ở bản cũ:** các bảng không có nguồn sách; phải có máy viết mới chạy (theo mã thì máy chủ khi ấy không chạy được, chưa đo
  trên máy chủ); khách bấm ở trang đầu gặp 401; cổng lưu kết quả không kiểm chủ hồ sơ.
- **PR #116, CEO duyệt gộp 23/12 ("Chưa gọi, gộp được"), lên máy chủ 23/12 (`0b58e9fa`), thử trên trang thật đúng:** lõi `engine/gio_sinh/tim_gio.py`, cổng `POST /api/gio-sinh/tim` mở cho khách,
  giao diện `TimGioSinh.vue` (trang đầu và mục Bát Tự), bảng đổi giờ `core/doi_gio.py`. Hai bản cũ và sáu cổng cũ đã gỡ.
- **Lỗi thật lộ ra thêm:** phép chỉnh giờ mặt trời thật lệch đúng một tiếng với người sinh miền Nam 1960–1975; đã sửa, Tử Vi và Bát Tự lùi như nhau.
- **Đã rõ:** lùi giờ cho mọi lá số 1943–1975 làm ở ADR-0040; ứng dụng chat chưa gọi cổng cũ, hợp đồng mục 4 đã viết lại theo cổng mới.
- **Khi thêm dấu hiệu tìm giờ:** phải có sách, trang, câu trích; sách có ví dụ làm trọn thì chép thành test (đã chép ví dụ tuổi Kỷ Mùi của «Tử Vi Giảng Minh»).
- **Bước mở lá số** báo lỗi ở máy thử vì thư mục phụ không có kho sách; trên trang thật chạy đúng.
- **Vào máy chủ** phải chỉ khoá `~/.ssh/yi_chronos_deploy`; khoá mặc định bị từ chối.

## Phiên 2026-12-23 (đêm): dọn sạch Tử Vi, đợt 5 — ADR-0032
- **CEO:** "/goal làm hết kế hoạch đã định.", rồi "Gộp cả ba". PR #110, #111, #113 đã gộp; bản `4606ca55` lên máy chủ 23/12 lúc 23:14, thử ba lá đúng.
- **Đợt 5 ở nhánh `feat/tu-vi-dot-5-nguyen-ly-don-ma`:** lời vì sao (`data/tu_vi/goc_khi.json`), gói `engine/tu_vi/phu_the/`, trang lá số ở
  `client/webapp/src/components/laso/`, bài 99 xu lưu riêng theo bảng Tứ Hóa (`analyzer._loai_theo_phai`).
- **Đã trả nợ 24/12:** đọc một bài 99 xu theo bảng Tứ Hóa khác mặc định do máy viết thật; ra nhiều lỗi, xem ADR-0036.
- **Sửa sau khi đọc lá thật:** câu mở đầu "Nếu Vũ Khúc Hóa Kỵ…" từng hiện cho lá Vũ Khúc không hóa Kỵ (`khop_la.neu_hoa`).
- **Thêm cổng `/api/tu-vi`:** phải có màn hình gọi, hoặc ghi lý do trong `tests/test_cong_tu_vi_co_nguoi_goi.py`.
- **CEO chốt:** "Giữ Trung Châu, ảnh gốc cất ở máy chủ công ty" → ADR-0025 bổ sung, ADR-0035 (nhánh `feat/hoa-linh-ghi-chu-va-anh-la-bai`).
- **Chờ CEO:** khoá máy viết riêng cho trang (trang và máy dev đang chung một khoá MiniMax).

## Phiên 2026-12-23 (đêm): dọn sạch Tử Vi, đợt 4 — ADR-0030
- **CEO:** "/goal làm hết kế hoạch đã định." Mỗi đợt một yêu cầu gộp, xếp chồng nhau; gộp vẫn chờ CEO.
- **Đợt 4 ở nhánh `feat/tu-vi-dot-4-sach-doc-tiep`** (đi từ đợt 3): sáu bảng chép tay từ sách, mã đọc ở `engine/tu_vi/{toan_thu_q3,toan_thu_q3_sau,tan_bien,loi_han,hoa_dieu}.py`.
- **Lên máy chủ:** ngoài hai tệp của đợt 3, chép tay `data/tu_vi/{toan_thu_q3,toan_thu_q3_sau,tan_bien_cung,ham_so_han,trung_chau_hoa_dieu}.json`. Kho không đổi.
- **Thêm sách mới:** soạn bảng `cung, sao, khi, loi, trang`, đọc bằng `toan_thu_q3.doc_bang`; bài kiểm phải dò chữ với trang sách.

## Phiên 2026-12-23 (khuya, tiếp): dọn sạch Tử Vi, đợt 3 — ADR-0029
- **Đợt 2 đã gộp (PR #106, `007a15e6`).**
- **Đợt 3 ở nhánh `feat/tu-vi-dot-3-kho-thu-vien`:** lời Toàn Thư quyển 2 dịch từ chữ Hán vào cung Mệnh và vận 10 năm (`engine/tu_vi/toan_thu_q2.py`,
  bảng `data/tu_vi/toan_thu_q2.json`); danh mục sách tự đếm (`engine/tu_vi/danh_muc.py`, `data/tu_vi/thu_vien.json`, tab Thư viện, chỉ chủ hệ thống xem).
  **Chờ CEO gộp.**
- **Thêm một cuốn vào kho:** thêm dòng ở `scripts/lap_danh_muc_tu_vi.py` rồi chạy lại; quên thì cổng đỏ.
- **Lên máy chủ:** chép tay `data/tu_vi/toan_thu_q2.json`, `thu_vien.json`. Kho không đổi.
- **Việc kế:** đợt 4, sách đọc tiếp: Toàn Thư quyển 3 từ chữ Hán, Trung Châu quyển 1.

## Phiên 2026-12-23 (đêm muộn): dồn cho người dùng thật đầu tiên — ADR-0031
- **CEO:** "Duyệt kết hoạch em đề xuất. Triển khai luôn, tự hành , không hỏi." Kế hoạch ba việc: đi thử như người mới; sửa chỗ làm người ta bỏ
  đi và gắn số đo; CEO gửi cho chừng 10 người quen. Tạm gác: thêm sách, trang tinh hoa, phái Thiên Kỷ, Tử Vi đợt 4–5.
- **Đã gộp (PR #112) và lên máy chủ 23/12** (`2c5982e1`): đi lại đường khách lạ trên trang thật, điện thoại và máy tính, không vướng.
- **Bài 99 xu tối 23/12 không viết được** (không trừ xu): MiniMax, khoá sống duy nhất, hết lượt khung 22:00–03:00 chỉ sau 41 phút; tuần còn 53%.
  Máy chủ và máy dev dùng chung khoá này (đã so dấu băm); chưa rõ việc nào đã rút hết. Xem còn bao nhiêu: `GET https://api.minimax.io/v1/api/openplatform/coding_plan/remains` kèm khoá.
  Máy miễn phí của OpenRouter không gánh được bài dài (nghẽn, hoặc quá 6 phút). **Nên có khoá riêng cho trang này trước khi mời khách.**
- **Phần đã làm:** trang đầu mới (`TrangChu.vue`, `LaSoLuoi.vue`, `ONgaySinh.vue`), lời mời thay cho lỗi 401 (`MoiDangKy.vue`),
  sổ đếm chín bước (`engine/buoc_di.py`, Admin → "Khách dừng ở đâu"), ô góp ý, lời thường ở mọi mục, ảnh chia sẻ.
- **Hai lỗi thật lộ ra khi đi thử:** báo cáo Bát Tự miễn phí có ba trên mười mục luôn rỗng; đại vận Hà Lạc khởi sai hào (310 trên 400 lá thử).
- **Việc kế:** sau khi có vài chục lượt ghé, mở bảng "Khách dừng ở đâu" và đọc ô góp ý, sửa đúng bước rơi nhiều nhất. Link gửi bạn bè:
  `https://kinhdich.online/?tu=ban-be` (bảng tách được lượt đến từ link này). Lời mời soạn sẵn: [LOI-MOI-BAN-BE](design/LOI-MOI-BAN-BE-2026-12-23.md).
- **Khi thêm lời cho khách:** lỗi đi qua `lib/loiDeHieu.js`, không in chữ của máy chủ; phần cần tài khoản dùng `MoiDangKy`.

## Phiên 2026-12-23 (khuya, tiếp): thử bài thật trên máy chủ, sửa năm bài trả xu — ADR-0028
- **CEO:** "đồng ý nhé" cho ba việc. (1) PR #105 đã gộp, `edf94899` đang chạy trên máy chủ. (2) Kho dữ liệu chính đã nối lại, có sao lưu. (3) Google: dịch
  nháp Hoàng Cực quyển hạ và đọc ô 114 lá số mẫu, ở PR #107 (đã gộp).
- **Thử bài thật** lộ ra sáu lỗi mà test không thấy (bảng ở ADR-0028). Sửa ở PR #108, CEO duyệt gộp 23/12
  ("Cả 2"), lên máy chủ `2c6fda4c`. Đọc lại sáu bài thật trên máy chủ: đúng lá, hết mục nội bộ; 14 bài khách đã mua mở ra sạch.
- **Đo người dùng 23/12:** 21 tài khoản, 90 ngày qua 2 tài khoản đăng nhập, 5 lượt lập lá (3 của quản trị); bài trả xu cuối 06/07, hội đồng cuối 24/06.
  Em đề xuất CEO ngừng thêm sách và tính năng, dồn cho người dùng thật đầu tiên. CEO đã duyệt (mục trên).
- **Cách thử lại:** chạy hàm với ngày sinh giả rồi ĐỌC trọn bài, ít nhất hai lá; test xanh không thay được việc này.
- **Khi thêm một môn vào hội đồng:** viết hàm dựng bảng trong `engine/ai/la_cho_sage.py` trước; không có bảng thì môn ấy không được mời.
- **Khi thêm bài mới cho khách:** gọi `bien_tap.viet`, đừng gọi `run_agent`; câu sách đi qua `bien_tap.loc_y` trước.
- **Lên máy chủ:** không cần chép tệp dữ liệu, kho không đổi. Lần khởi động đầu, mã tự gỡ lời nhắc sai của vai trọng tài.

## Phiên 2026-12-23 (khuya): PR #105 gộp, dùng nốt phần tiền Google CEO cho
- **CEO:** "đồng ý nhé" (gộp #105 và thử bài thật; nối lại kho chính có sao lưu; dùng Google thêm tối đa 500 nghìn). Đã tiêu chừng 18 USD.
- **Hoàng Cực quyển hạ:** 442 trang có bản dịch nháp, ngoài git ([bản đồ quyển hạ](design/HOANG-CUC-QUYEN-HA-BAN-NHAP.md)). Dịch kỹ thì bắt đầu từ chương 12.
- **114 lá số mẫu:** máy đọc 2.609 chỗ sao ([mục 3b](design/TOAN-THU-HAN-HINH-VA-LA-SO-MAU.md)). Máy an 23 sao trùng sách 99%.
  **Hỏa, Linh trong sách an theo chi năm, không đếm giờ (147/147 chỗ)**; máy đang theo lối Trung Châu, sổ luật gốc lại dẫn «Toàn Thư». CEO chốt giữ Trung Châu; đã sửa sổ và thêm ghi chú.

## Phiên 2026-12-23 (khuya): dọn sạch Tử Vi, đợt 2 — ADR-0025
- **Đợt 1 đã gộp (PR #104) và lên máy chủ** (`9eb230e8`, đẩy tay); thử ba lá trên trang thật, không còn ý đã loại lọt ra.
- **Đợt 2 ở nhánh `feat/tu-vi-dot-2-so-luat-goc`:** sổ luật gốc `data/tu_vi/so_luat_goc.json` (86 dòng, máy so với công thức của sách); sửa bốn bảng an sai;
  40 cách cục có trang sách, 14 cách sửa điều kiện; phái Tứ Hóa tới trang luận, chủ đề, chân dung; lời Hóa Kỵ xét chỗ sao đứng
  (`engine/tu_vi/hoa_ky.py`); khoá bài lưu sẵn thêm phụ tinh. **Đã gộp (PR #106) 23/12.**
- **Khi thêm sao, thêm cách cục:** thêm dòng vào sổ (hoặc `nguon` trong `cach_cuc_named.json`) cùng lúc, không thì cổng đỏ.
- **Lên máy chủ:** chép tay `data/tu_vi/so_luat_goc.json`, `cach_cuc_named.json` như các đợt trước. Kho không đổi.
- **Việc kế:** nối phái Tứ Hóa vào bài 99 xu sau khi PR #105 gộp; rồi đợt 3, dọn kho và thư viện.

## Phiên 2026-12-23 (đêm): hội đồng tra bản chữ Hán, bài 99 xu viết ở nền — ADR-0023, ADR-0024
- **CEO:** "Duyệt 1-4". (1) PR #103 đã gộp, đã lên máy chủ (`1c9e3066`, đẩy tay). (2) Đã xoá các dòng máy chế trong `concept_index`: 177 ở máy
  chủ, 127 ở máy phát triển. Sao lưu: `data/yi_wiki/wiki.sqlite3.bak-mayche-20261223*` ở mỗi máy (có tên người xem, không đưa vào git).
  Còn 182 đường nối mồ côi trong `atom_relations`, vô hại, chưa xoá.
- (3) và (4) ở nhánh `feat/hoi-dong-ban-han-bai-chay-nen`: `retriever.py` (`tim_ban_han`, `CHU_DE`, lan cạnh qua khái niệm), `doc_sau_nen.py`,
  `useBaiDocSau.js`. CEO đồng ý gộp 23/12 ("đồng ý nhé"). Lên máy chủ thì phải thay cả `docker-compose.yml` (máy viết chờ 5 phút trước khi tắt).
- **Kho dữ liệu chính (ADR-0027), cùng PR #105:** `docker-compose.prod.yml` ghi ba gạch nên trang web dùng một kho trống trong container, mất sau mỗi lần
  đưa bản mới lên; nay bốn gạch, dùng lại kho 283 MB ở `/opt/yi-chronos/data`. Sao lưu kho ấy trước khi đổi. Lùi lại = tệp compose cũ.
- **Chưa thử:** câu trả lời thật của hội đồng với bộ câu mới; bài 99 xu đi qua hàng đợi thật trên máy chủ (mới thử trên trang thật với máy viết giả).

## Phiên 2026-12-23 (tối): dọn sạch Tử Vi, đợt 1 — ADR-0022
- **CEO giao:** "Chốt kết hoạch 5 đợt. Triển khai luôn." ([kế hoạch](design/KE-HOACH-DON-SACH-TU-VI-2026-12-23.md))
- **Xong mã đợt 1** ở nhánh `feat/tu-vi-dot-1-cua-bai-luan`: ý đã loại không vào bài; 555 câu «Toàn Thư» bị loại oan được trả lại; 411 ý đã duyệt được
  mở cửa theo mục sách Trung Châu; nhãn "Diễn giải" đứng cạnh câu. Đã gộp, đã lên máy chủ.
- **Thứ tự khi lên máy chủ:** sao lưu kho → `ghim_nguon.py --tra-lai data/tu_vi/y_tra_lai_toan_thu.json --lo toan_thu_loai_oan-20261223` → chép
  `data/tu_vi/*.json` mới → đẩy mã. Làm y như vậy với kho máy phát triển.
- **Điều đáng nhớ:** 21.685 ý "đã duyệt" phần lớn là mẩu câu đọc riêng không hiểu; đừng lấy con số ấy làm đích.
- **Việc kế:** đợt 2, sổ luật gốc cho phép an sao và các bảng.

## Phiên 2026-12-23 (tối): bài đọc sâu dẫn câu sách thật — ADR-0021
- **CEO duyệt** ba việc. Hai việc kho đã xong: Toàn Thư quyển 2 lên máy chủ (126 trang, 2.799 ý, trùng dấu vân với máy phát triển); 6.998 ý
  phiên âm hạ về "cần soát lại" (lô `phien_am-20261223`, `scripts/ghim_nguon.py --ha-sach`). Sao lưu máy chủ:
  `wiki.sqlite3.bak-20261223-q2-hadau`.
- **Việc thứ ba** ở nhánh `feat/doc-sau-cau-sach-that`: `engine/tu_vi/cau_sach.py` chọn câu; `analyzer.py` tính sẵn bốn trụ và năm năm tới;
  `psychological_safety.py` hết báo động giả; `BaiDocSau.vue` hiện câu sách kèm nguồn. **Đã gộp** (PR #103).
- **Đọc gì trước khi làm tiếp:** bảng "lời nhắc đòi / máy viết ra" ở ADR-0021. Các bài còn lại nên soát theo đúng bảng ấy.

## Phiên 2026-12-23 (đợt 9): nguyên lý gốc của Tử Vi — ADR-0020
- **PR #101 (đợt 8) đã gộp và lên máy chủ** (`6af427ed`, đẩy tay; Tailscale vẫn hết phiên), đã thử trên trang thật.
- Nhánh `feat/tu-vi-nguyen-ly-goc`: `engine/tinh_hoa/goc_khi.py` + `data/tu_vi/goc_khi.json` (141 lối dẫn, 93 lối có câu sách); mục "Vì sao" trong
  phần Mười hai cung; tài liệu [vòng 5](design/NGUYEN-LY-GOC-vong-5-tu-vi.md) + hình (`scripts/ve_hinh_nguyen_ly_tu_vi.py`).
- **Lên máy chủ:** script đẩy tự chép `data/tu_vi/*.json` từ ảnh; vẫn nên chép tay `goc_khi.json` trước như các đợt trước.
- **Bản kho ở nhánh này** chưa có Toàn Thư chữ Hán; chạy `scripts/kiem_goc_khi.py` thì đặt `YI_WIKI_DB` trỏ tới kho chính.
- **Việc kế:** 56 ý chưa dẫn được (nhiều nhất ở Phu Thê), rồi gốc của Tứ Hóa.

## Phiên 2026-12-23 (đợt 8): chỗ các sách gặp nhau, bộ Nguyệt Đồ, câu bệnh nặng — ADR-0019
- **CEO giao:** "Đưa cả vào. Tinh thần của anh là học đồng dạng. Ý kiến di biệt thì bổ sung. Sau tìm nguyên lý gốc."
- Nhánh `feat/tu-vi-dot-8`: `engine/tinh_hoa/dong_dang.py` + `data/tu_vi/dong_dang.json` (1.008 mệnh đề đọc tay, xếp ý);
  `engine/tu_vi/nguyet_do.py` + `data/tu_vi/nguyet_do_dieu_kien.json` (sửa ở `scripts/bang_nguyet_do.txt` rồi chạy
  `scripts/dung_bang_nguyet_do.py`); luật 7 và 8 của `khop_la.py`; tên Việt đủ dấu cho sao nhỏ ở `viet_names.py`.
- **Lên máy chủ:** hai tệp JSON mới trong `data/tu_vi/` phải chép tay sang `/opt/yi-chronos/data/tu_vi/`.
- **Thêm câu vào bảng đồng dạng:** chạy `scripts/gom_ung_vien_dong_dang.py`, ĐỌC TAY, rồi đọc lại lần hai theo từng ý.
- **Việc kế:** tìm nguyên lý gốc (roadmap). Nguyên liệu là các ý nhiều phái gặp nhau.

## Phiên 2026-12-23 (chiều): gộp #95, #96, #97; Toàn Thư quyển 2 từ chữ Hán — ADR-0016
- **CEO giao:** "Duyệt gộp." và "Đọc sâu lại theo gợi ý của em." Ba PR đã gộp (`main` = `949b979d`), đã lên máy chủ (đẩy tay,
  Tailscale vẫn hết phiên). Kiểm trên trang thật: ba ngày sinh khác nhau ra ba danh sách cách cục khác nhau; khách không đăng nhập nhận 401.
- **Kho máy chủ:** đã áp hai gói (điều văn Thiết Bản, Toàn Thư quyển 1); dấu vân khớp bản diễn tập; 58.487 ý đã duyệt không đổi. Sao lưu:
  `/opt/yi-chronos/data/yi_wiki/wiki.sqlite3.bak-20261223-thietban-toanthu`.
- **PR #98, #100: CEO duyệt gộp 23/12** ("dong y"). #98 (ADR-0016, cổng 198 tệp) đổi cung của mọi bài vận tháng đã đọc; đổi lá số
  của người sinh từ ngày 16 trở đi trong tháng nhuận; sao Giải Thần đổi chỗ ở phần lớn lá.
- **Kho máy dev** có thêm lô `toan_thu_han_q2-20261223` (62 trang quyển 2, thay chữ 20 trang quyển 1). Lùi lại: `--khoi-phuc`. Gói mang lên máy chủ:
  `data/yi_publishing/dich_lai/tuvidauso-zh/goi_toan_thu_han_q2.json`, áp sau gói quyển 1, **đã áp 23/12**.
- **Đọc gì trước khi làm tiếp:** [nhật ký quyển 2](design/tu-vi-toan-thu-quyen-2-tu-chu-han.md) mục 2 (can năm sinh) và mục 6 (bản in thứ hai).
- **Việc kế:** quyển 3 (trang tệp 143 trở đi); so bản in thứ hai trước khi nhờ người soát.

## Phiên 2026-12-23 (trưa): bài khách trả tiền không bao giờ là bài mẫu — ADR-0018
- **PR #95, #96, #97 đã gộp và lên máy chủ** (`949b979d`, đẩy tay); hai gói dữ liệu (điều văn Thiết Bản, Toàn Thư quyển 1) đã áp vào kho máy chủ.
- **PR #100:** một chuỗi gọi máy viết chung `engine/ai/goi_chuoi.py`. Lỗi đã chạy trên máy chủ cho tới bản này: khóa DeepSeek
  chết nên luận cung và vận hạn trả bài "[MOCK]"; bài đọc sâu 99 xu báo lỗi với mọi khách. Chưa khách nào bị tính tiền cho bài mẫu.
- **Chỉ CEO làm được:** dán khóa DeepSeek hoặc Gemini mới ở ⚙️. Máy chủ hiện chỉ có MiniMax sống.
- **Còn yếu:** MiniMax tự chế câu phú nghe như cổ văn mà vô nghĩa trong bài đọc sâu; nên thay bằng câu sách thật (chờ CEO).

## Phiên 2026-12-23: Toàn Thư quyển 1 từ chữ Hán, cách cục theo sách — ADR-0015 (đã gộp PR #97, 23/12)
- **Mã:** `engine/tu_vi/cach_cuc_sach.py`, `data/tu_vi/cach_cuc_toan_thu.json`; bài lưu gắn dấu ngày sinh (`engine/tu_vi/analyzer.py`,
  `api/tu_vi_routes.py`); nạp sách mới vào kho (`scripts/nap_ban_dich_lai.py --sach-moi`). Lô `toan_thu_han_q1-20261223`: 64 trang, 1.472 ý.
- Bài luận ba tầng từng dùng máy cách cục riêng; PR #99 đã đưa về một nguồn (`cach_cuc_named.THEO_SACH`).

## Phiên 2026-12-23 (đợt 7): phần "Mười hai cung"
- PR #94 đã gộp và đã lên máy chủ (`51b1f847`, đẩy tay 08:03, không gián đoạn); đã thử viết bài dài ngay trong container.
- Nhánh `feat/tu-vi-dot-7` (PR #99, đã gộp và lên máy chủ): ADR-0017. `engine/tinh_hoa/loi_de.py` (bảng đổi chữ nghề), `doc_cung.py` (gom câu theo cung),
  `MuoiHaiCung.vue`; nhãn câu ở `data/tu_vi/nhan_cau_sach.json`, nạp sách mới thì chạy lại `scripts/phan_loai_cau_sach.py`.
- Cách cục ở trang luận ba tầng và `doc_tien_trinh` nay lấy theo `cach_cuc_sach` (`cach_cuc_named.THEO_SACH`): hết hai máy nói hai kiểu.
- **Đừng cho máy rẻ viết lại câu sách:** đã đo, sau ba lớp soát vẫn sai chừng 8 trên 26 câu. Đổi chữ theo bảng thì không bịa được.
- **MiniMax dùng chung hạn mức với trang thật:** chạy hàng loạt tối đa 3 lượt cùng lúc; 12 lượt là bị chặn (lỗi 429) và khách
  cũng không viết được bài trong lúc đó.
- PR #95, #96, #97 của phiên đọc sách đã gộp (`main` = `949b979d`) và đã ghép vào nhánh này.

## Phiên 2026-12-23 (sáng, phiên đọc sách): bảng điều văn Thiết Bản đánh lại số — ADR-0013
- CEO: "Gộp đi em. Tiếp tục làm theo hướng em gợi ý. Và không cần dừng lại hỏi nhiều lần nhé." PR #91 đã gộp (`main` = `feaad1c3`).
- **Nhánh `feat/thiet-ban-sua-dieu-van`.** Bảng tra trong kho từng mang câu của số khác ở 3.259 số; nay số lấy theo vị trí in trên trang.
  Trình `scripts/sua_dieu_van.py`; phán quyết soi mắt `data/thiet_ban/phan_quyet_anh.json`; gói sửa (ngoài git)
  `data/yi_publishing/doc_gg/thiet-ban-than-so-gg/goi_sua_dieu_van.json`.
- **Kho trên máy dev:** đã áp; bản sao lưu `data/yi_wiki/wiki.sqlite3.bak-dieuvan-20261223-015356`; trả lại bằng `khoi-phuc --ghi`.
- **Kho máy chủ:** đã áp 23/12. Thứ tự bắt buộc: gộp PR (mã mới) trước, áp gói sau. Mã cũ gặp số để trống thì hiện câu rỗng thay vì tra bản khác, và còn
  tra lời dịch theo số.
- **Sửa kèm:** phép đếm 先天命数 gói thiếu một đầu vòng 12, chừng 2% ngày sinh mở Thiết Bản là hỏng.

## Phiên 2026-12-23 (đợt 6): bài luận do máy viết
- PR #93 đã gộp (`main` = `2af86a70`). Nhánh `feat/tu-vi-dot-6`: ADR-0012.
- Máy viết hỏng im lặng từ khoảng tháng 7: khóa Gemini + DeepSeek hết hiệu lực, OpenRouter bỏ bản miễn phí, MiniMax M3 quá giờ.
  Nay chạy bằng MiniMax-M2.7-highspeed. Khóa mới chỉ CEO nhập được.
- Bẫy đã gặp: `vi_star` trả tên thiếu dấu cho nhiều phụ tinh ("Long Tri") → đừng dùng nó để dò chữ trong câu sách.
- Test quét mã `test_khong_cho_nao_lay_cau_sach_ma_quen_loc_theo_la`: ai gọi hàm lấy câu sách mà quên `la=` thì đỏ.
- Máy chủ chạy `feaad1c3` (PR #90–#93) từ 02:20 ngày 23/12. Vẫn phải đẩy tay vì Tailscale trên máy chủ hết phiên từ 18/12.
- Hai phiên cùng đẩy một lúc làm trang gián đoạn chừng một phút (hai lệnh `compose up` giành nhau container). Trước khi đẩy tay:
  `pgrep -fx "bash -s"` trên máy chủ, có thì chờ.

## Phiên 2026-12-22 → 23 (đêm, phiên đọc sách): đọc cả thư viện — ADR-0011 (PR #91, đã gộp 23/12)
- **CEO giao trước khi nghỉ:** "Bật chế độ tự hành dùng google đọc sách cho hiệu quả nhé. 10 tiếng nữa báo cáo anh kết quả… Một dev
  khác đang nâng cấp mảng tử vi, em có thể làm cùng phần đọc sách và xây từ điển cùng với bạn ấy."
- **Nhánh `feat/doc-sach-gg-dem-2212`** (xếp trên nhánh hình mẻ ba của PR #86; PR #91; đã gộp `main` có PR #90; cổng kiểm tra 192 tệp, xanh
  trên máy dev: 2.812 đạt, 6 bỏ qua như cũ). Không đụng `engine/`, `api/`, `client/`, `data/tu_vi/`, kho ý.
- **Chữ theo trang:** 72 cuốn lấy từ lớp chữ (18.173 trang), 41 cuốn bản quét đọc bằng hai máy Google trên máy chủ (15.677 trang,
  không lô nào hỏng; sổ dùng: Document AI 15.960 trang, Vision 15.961 trang, ước 47–48 USD tín dụng theo giá niêm yết). Tất cả ở `data/yi_publishing/doc_gg/<sách>/trang.jsonl` (ngoài git; mục lục `doc_gg/MUC-LUC.md`). Bản thô của
  máy chủ nằm ở thư mục `yi-gg/doc/` trong nhà của tài khoản chạy việc.
- **Công cụ:** `scripts/trich_lop_chu.py` (kiểm kê, trích, ghép, mục lục) · `scripts/doc_sach_gg.py` (đọc, hợp, thang độ đúng) ·
  `scripts/tu_dien_tu_vi.py` (độ sáng, thuật ngữ, song ngữ, neo chữ Hán) · `scripts/doi_chieu_dieu_van.py` ·
  `scripts/tim_trang_hinh.py` (thêm `--tho`, `--ten-hinh`) · `scripts/ve_hinh_tu_vi_toan_thu.py`.
- **Phát hiện cần nhớ:** (1) bảng điều văn Thiết Bản trong kho có lỗi (đêm ấy tưởng là một phần mười sai chữ; sự thật là trôi số,
  xem ADR-0013); (2) trong «Toàn Thư», hình độ sáng quyển 2 và danh sách quyển 3 khác nhau 18 trên 123 ô; (3) 114 lá số mẫu: máy an
  Mệnh, định Cục, an Tử Vi không sai ở lá nào, còn bản in lỗi ở 23 trên 113 lá (nhãn Cục, dòng sinh, ngày, sót chữ 紫微);
  (4) máy đọc không định vị được từng sao trong ô lá số (chữ dọc bị gộp qua ô); (5) dựng lại kho chữ bỏ phiếu từ mọi tệp thì lẫn
  chữ Hán (101 nghìn "từ" thay vì 28 nghìn) → đã trả về bản cũ, muốn dựng lại phải lọc theo bảng chữ cái tiếng Việt.
- **Bảng Tứ Hóa theo sách** (`docs/design/TU-HOA-THEO-SACH.md`): 22 tệp sách, sáu can như nhau và trùng máy; can Nhâm máy ghi Tả Phù, cả ba
  tệp «Toàn Thư» ghi Thiên Phủ; can Canh các bản «Toàn Thư» chép ngược nhau. Chưa sửa máy.
- **Phối hợp với phiên Tử Vi:** bốn thư trong hộp thư dự án và tệp `doc_gg/TRAO-DOI.md` chưa có hồi âm; hai bên gặp nhau qua kho mã
  (bảng «Tân Biên» hai bên chép độc lập trùng 168/168 ô; test của phiên này đọc `data/tu_vi/do_sang_toan_thu_zh.json`).
- **Chờ CEO:** cuốn nào tách ý / thêm vào danh mục; bản quét khác cho hai cuốn xấu;
  vẽ lại hình sách nào kế tiếp.

## 2026-12-23: chọn bảng Tứ Hóa theo phái — ADR-0014 (chờ gộp)
- CEO cho làm theo gợi ý trong báo cáo sáng 23/12. Nhánh `feat/tu-vi-tu-hoa-theo-phai`, tách từ `main` = `feaad1c3`.
- `engine/tu_vi/tu_hoa_phai.py` (năm bảng, nguồn từng ô) → `cast_la_so(tu_hoa_phai=…)` → `/cast`, `/van-han` → ô chọn
  `TuHoaPhaiChon.vue` dưới địa bàn. Không chọn thì đầu ra không đổi khóa nào.
- Chưa theo phái: `/3-layer`, chân dung, đọc sâu, hỏi đáp (màn hình có nói rõ).
- Không trùng tệp mã nào với PR #94 của phiên Tử Vi; đã báo qua hộp thư dự án.

## Phiên 2026-12-23 (đợt 5): bộ lọc câu sách và nhàn cung
- PR #92 đã gộp (`main` = `db876688`). Nhánh `feat/tu-vi-dot-5`: xem ADR-0010, bổ sung đợt 5.
- Cách đo dùng lại được: chạy `render_from_birth` trên 61 lá ở bản cũ và bản mới, so mã ý từng lá. Nhờ vậy bắt được "Mẹo
  cải thiện" bị hiểu thành chi Mão, thứ mà bài kiểm tra từng hàm không thấy.

## Phiên 2026-12-23 (tiếp): Tử Vi đợt 4 — CEO nói "Gộp và tiếp tục"
- PR #90 đã gộp (`main` = `f9d2e162`): bảng độ sáng mặc định = Tân Biên.
- Nhánh `feat/tu-vi-dot-4`: trang Tử Tức in đủ lời sách (ADR-0005, mục cuối); hai trang Tử Tức của lá mẫu soạn lại bằng
  MiniMax; 14 trang ghép lại theo bảng mới (chỉ nhãn mức đổi, không điều kiện nào đảo, không phải soạn lại).
- `test_tinh_duyen_api`: bài hỏng do conftest xoá khoá nên narrate bỏ qua mọi nhà cung cấp; nay dùng registry giả. Bài "chặn
  mock" bên cạnh trước đó xanh mà không kiểm gì, đã sửa cùng cách. Mã chạy cho khách không có lỗi.
- **Chờ CEO:** cung Tật Ách có in câu sách nêu bệnh nặng, tai nạn không; đưa trang tinh hoa lên màn hình.

## Phiên 2026-12-23: bảng độ sáng mặc định = Tân Biên; giữ lời sách về số con
- CEO: "Gộp đi. Duyệt đề xuất và làm tiếp." rồi chỉnh: "Chuyện số con cái, sách ghi sao em lại bỏ? Anh nghĩ là nên giữ lại,
  trừ khi sao này em phản biện được là sách sai." → **không bỏ** lời sách ở trang Tử Tức (ADR-0005, phần bổ sung 23/12).
- Nhánh `feat/tu-vi-bang-do-sang-tan-bien`: `mieu_vuong_ham.json` nay là bản chép nguyên của «Tân Biên» (ADR-0010, phần bổ
  sung 23/12). Bốn chỗ ghi nguồn "Q2 p0102" hiện cho khách đã sửa. Kết luận Đằng Sơn về tương quan độ sáng đã chạy lại.
- Nhánh này = PR #90, đã gộp 23/12.
- 14 trang tinh hoa của lá mẫu soạn theo bảng cũ: chữ "mức" trong đó cần soạn lại khi đưa lên màn hình.

## Phiên 2026-12-22 (đêm, tiếp): Tử Vi đợt 3 — sau khi CEO nói "Gộp. Và tiếp tục"
- **Đợt 2 đã gộp và đã lên máy chủ thật:** PR #88 → `main` = `313702ed`. Bước deploy của CI vẫn hỏng vì Tailscale trên máy
  chủ đăng xuất từ 18/12 → đẩy tay qua SSH địa chỉ công khai; kiểm trong container: nhãn bản = `313702ed…`, `khop_la` có,
  `muc_theo_hinh('Tử Vi','Mão')` = vượng; trang chủ 200, `/api/health` ok.
- **Đợt 3 (PR #89) đã gộp và đã lên máy chủ thật 23/12** (`main` = `c65f4b65`; đẩy tay, kiểm trong container: nhãn bản đúng,
  `CUNG_NHAY_CAM` có, `muc_theo_sach` chạy): (a) mục điểm nhấn bỏ nhãn phán "(hung)", "điểm cần lưu tâm",
  "nhất trong đời", ghi "sách xếp vào nhóm…"; (b) trang tinh hoa có luật cung nhạy cảm (`kiem.CUNG_NHAY_CAM`), ba trang
  Tật Ách / Tử Tức của lá mẫu đã soạn lại bằng MiniMax; (c) bảng độ sáng của «Tân Biên» đã chép
  (`data/tu_vi/do_sang_tan_bien.json`, `mieu_vuong_ham.muc_theo_sach`).
- **Phát hiện cần nhớ:** bảng độ sáng đang dùng không trùng sách nào (67/168 với Tân Biên, 66 với Toàn Thư), hai sách
  giống nhau 54/161. Ba bộ sách "chưa tới bài luận" bị giữ lại bởi bộ lọc khuôn chặt trong `build_mapping`
  (`extracted_by LIKE 'sub-agent%'`), không phải do thiếu dòng trong `SCHOOL_MAP`.
- **Chờ CEO:** chọn sách cho bảng độ sáng mặc định (đổi bảng = PR riêng, cần thêm mức "lợi" / "bất đắc" nếu chọn Toàn
  Thư, và sửa chỗ dò chữ `"đắc" in lv` ở `output_filler_v2` kẻo "bất đắc" bị tính là sáng); đọc 14 trang tinh hoa.

## Phiên 2026-12-22 (đêm): Tử Vi đợt 2 — ADR-0010 (đã gộp)
- **CEO giao trước khi đi ngủ:** "Gộp và làm tiếp theo kế hoạch em đưa ra. Dùng lá số của anh test ghim thẳng vào art."
- **Đợt 1 đã lên máy chủ:** PR #87 gộp (`main` = `858a6651`); CI dựng ảnh xong, bước deploy hỏng vì Tailscale máy chủ
  vẫn đăng xuất → deploy tay bằng khoá `~/.ssh/yi_chronos_deploy` qua IP công khai. Kiểm trong container: nhãn bản =
  `858a6651`, sinh 10/02/1950 ra Kỷ Sửu, Kim Tứ Cục. Cổng `/api/tu-vi/cast` đòi đăng nhập nên không gọi được từ ngoài.
- **Đợt 2 trên nhánh `feat/tu-vi-cau-sach-hop-la` (chờ CEO cho gộp, CHƯA lên máy chủ):**
  (a) `engine/tu_vi/khop_la.py`: câu sách phải hợp lá mới hiện, đọc điều kiện trên chữ, không dùng AI; màn hình ghi
  "Đã bỏ N câu không hợp lá này"; (b) lớp 1 thành bản đồ lá số bằng lời thường (`_loi_mo_dau`); (c) chép hình độ sáng
  của Toàn Thư từ ảnh 400 dpi thành `data/tu_vi/do_sang_toan_thu_zh.json` + `mieu_vuong_ham.muc_theo_hinh` /
  `so_voi_bang_dang_dung`. **Bảng độ sáng đang dùng CHƯA đổi** (66 ô giống hình, 95 ô khác): chờ CEO chọn theo phái.
- **Test khoá:** `tests/test_tu_vi_khop_la.py`, `tests/test_tu_vi_do_sang_hinh.py` (cả hai trong cổng; cổng nay 187 tệp).
- **Trang theo dõi cho CEO** (artifact "Rà soát trường phái Tử Vi") có lá số của CEO chạy trên bản mới: lời mở đầu
  trước/sau, câu bị gạt kèm lý do, bảng độ sáng 14 sao, 14 trang tinh hoa. Kịch bản dựng trang nằm ở thư mục tạm của
  phiên, không trong kho.
- **Chờ CEO quyết:** gộp nhánh đợt 2; bảng độ sáng theo sách nào; đưa trang tinh
  hoa lên màn hình; nối ba bộ đã tách ý mà chưa tới bài luận.
- **Chưa làm, đừng tưởng đã xong:** luật riêng cho cung Tật Ách / Tử Tức ở trang tinh hoa; nhãn phán "(hung)" ở mục
  điểm nhấn; câu dặn AI "tận dụng MỌI trích sách"; chữ «mức» trong 14 trang tinh hoa còn theo bảng độ sáng cũ.

## Phiên 2026-12-22 (tối): rà soát trường phái Tử Vi — ADR-0009 (đã gộp, đã lên máy chủ)
- **CEO giao:** nghiên cứu sâu trường phái Tử Vi, tìm sai sót, tìm vì sao khách chê khó hiểu và lặp, đo xem sách đã
  thành tri thức chưa, rồi nâng cấp. Báo cáo đầy đủ: [RA-SOAT-TU-VI-2026-12-22](design/RA-SOAT-TU-VI-2026-12-22.md).
- **Đã sửa** (nhánh `fix/tu-vi-ra-soat-nam-am-lich`, cổng kiểm tra xanh):
  lỗi năm sinh quanh Tết ở cổng `/api/tu-vi/cast` và chín chỗ khác (bản vá 06/11 mới sửa một hàm; 471 trên 23.011 ngày
  sinh ra sai Cục); tuổi mụ theo năm âm lịch (`from_birth.tuoi_mu`); nhãn 10 năm lưu niên của Chiếu Đởm Kinh lệch một
  năm; mỗi câu sách chỉ nêu một lần trên một lá; "Nhân Cung" sửa thành nhàn cung và ghi đúng nguồn (đã xem tệp PDF gốc
  trang 63–64); xưng hô theo giới; ô giới tính nhận "nu".
- **Test khoá:** `tests/test_tu_vi_lunar_year_boundary.py` (có test QUÉT MÃ: phần Tử Vi không được dùng `ganzhi.year`),
  `tests/test_tu_vi_paradigm_engine.py`. Đã chạy bộ test mới trên mã cũ: 20 ca đỏ; trên mã mới: xanh.
- **Dừng ở đâu / chờ CEO:** (1) cho gộp nhánh; (2) có làm rộng trang tinh hoa không, vì đó là chỗ xử lý câu có điều
  kiện, phần sách cổ còn dài chừng 250 nghìn ký tự mỗi lá, và lời mở đầu còn thuật ngữ; (3) nhập lại bảng độ sáng từ
  ảnh quét; (4) sổ nối thư viện với kho ý.
- **Chưa làm, đừng tưởng đã xong:** chưa đụng giao diện (nhãn `[nhan_cung]` vẫn hiện khoá thô); chưa sửa câu dặn AI viết
  "tận dụng MỌI trích sách"; chưa sửa các ý trong kho còn chữ "nhân cung"; kênh Nguyệt Đồ chưa tới được bài luận (khoá
  có dấu); máy chủ thật chưa có bản sửa.
- **Dụng cụ đo:** chạy `render_from_birth` trên nhiều ngày sinh rồi đếm `atom_id` trong `lop_3_sach_co`. Trong worktree,
  `data/yi_wiki` là đường dẫn tắt tới một bản sao chỉ-đọc ở thư mục tạm (đã ghi vào `.git/info/exclude`), không phải kho thật.

## Phiên trước đó (2026-12-20 → 22: trang tinh hoa — ADR-0005; nguyên lý gốc vòng 1 → 4; đọc sâu 4 vòng; dịch lại từ chữ Hán — ADR-0006, đã lên máy chủ; vẽ lại hình — ADR-0007; đọc cả cuốn bằng hai máy Google — ADR-0008)
- **CEO giao 22/12: dùng công cụ Google cùng việc vẽ lại hình để tạo tài sản cho kho**
  ([ADR-0008](decisions/0008-chu-han-sach-quet-hai-may-doc-bo-phieu.md)). Đã đọc trọn 487 trang Hoàng Cực quyển thượng
  bằng Document AI và Vision (chạy trên máy chủ, chừng 0,8 USD tín dụng), hợp nhất có bỏ phiếu với chữ MinerU và luật chữ
  nghề: 275.114 chữ, còn 955 chỗ gắn cờ. Lệnh: `scripts/doc_sach_gg.py` (`doc` chạy trên máy chủ, `hop` chạy ở đâu cũng
  được), `scripts/tim_trang_hinh.py` (sàng trang có hình, ra tờ tổng để xem bằng mắt). Đã xem bằng mắt cả cuốn và lập
  [danh mục hình](design/HOANG-CUC-DANH-MUC-HINH.md): 29 trang hình vẽ, 34 trang bảng. Vẽ thêm năm hình: hình 8 (Hà Đồ, Lạc
  Thư, số cỏ thi và số quẻ; tr.306–308), hình 9 (tám quẻ Tiên Thiên: phép chẻ đôi và vòng phương vị; tr.389, 399), hình 10
  (64 quẻ Tiên Thiên: hoành đồ và vòng tròn một năm; tr.390, 397, 439), hình 11 (trăng tròn khuyết đọc bằng sáu quẻ, phép nạp
  giáp; tr.413–414), hình 12 (quẻ chính và quẻ biến: tám quẻ dùng sáu, 64 quẻ dùng 36; tr.422–425).
  **CEO 22/12: "Gộp cả hai rồi vẽ tiếp mẻ kế".** PR #84 và PR #85 đã gộp vào `main` (`bc2e475a`); lượt deploy tự động
  hỏng ở bước đẩy lên máy chủ qua Tailscale như các lần trước, không cần đẩy tay vì hai PR chỉ đổi tài liệu, `scripts/`,
  `tests/` (không nằm trong ảnh Docker). Mẻ thứ ba (nhánh `feat/hinh-hoang-cuc-me-3`): hình 13 (một nhà tám quẻ: Tiên Thiên
  con gái đứng cạnh cha, Hậu Thiên con trai theo cha; tr.409–410), hình 14 (vòng 56 quẻ đi trái và vòng 48 quẻ đi phải,
  bậc thang số 36, 32, 28, 24, máy đối chiếu vòng tròn với hai hình vuông in; tr.426–433). Số hình từ nay là số theo thứ
  tự vẽ, không đổi về sau; tập để đọc xếp theo trang sách. Bản SVG mười bốn hình ở `docs/hinh/hoang-cuc/`.
  Dữ liệu (không vào git): `data/yi_publishing/doc_gg/hoang-cuc-kinh-the-kim-thuyet-thuong/` (`tho/`, `han/`,
  `bao_cao_hop.json`, `hinh/`), bản sao trên máy chủ ở `~/yi-gg/hoang-cuc-thuong/`.
  **Dừng ở đâu:** còn 9 trang hình vẽ, 24 trang bảng; mẻ kế tiếp: Hình 1-5 đến 1-7 (tr.355–356), hình của lời dẫn
  (tr.43, 44, 62), Hình 4-1 đến 4-3 (tr.470, 475), đối chiếu hai bản in ở tr.315 và tr.460. Những khuyên tròn nhỏ quanh
  Hình 2-12 chưa rõ nghĩa nên chưa vẽ. Hình 2-11 (tr.424) bản quét mờ, cách chia 18 / 18
  chưa đọc được, cần ảnh quét tốt hơn hoặc bản «Thích nghĩa» mà sách dẫn; chữ Hán mới chưa thay chữ MinerU
  trong bước dịch lại; không chạy dịch máy cả cuốn (đã có bản dịch cũ, dịch máy chỉ là nháp).
- **CEO chỉnh 22/12: sách có hình thì phải chăm hình trước, chỉ dịch chữ là phí công.** Đã vẽ lại bảy hình cho 71
  trang Hoàng Cực đã dịch lại ([ADR-0007](decisions/0007-sach-co-hinh-ve-lai-hinh-truoc.md)): mười hai thần (tr.77),
  vòng và bảng tứ tượng (tr.80, 81), Thái Cực đồ (tr.89), phương đồ 64 quẻ (tr.92), mười sáu ngôi bảy bậc (tr.104–105,
  281–283), mười sáu loại vật (tr.273). Bộ vẽ `scripts/ve_hinh_hoang_cuc.py` (tự kiểm với bảng 64 quẻ và phép nhân);
  ảnh, `index.html`, tệp PDF ở `data/yi_publishing/dich_lai/hoang-cuc-kinh-the-kim-thuyet-thuong/hinh/` (không vào git);
  ba tệp đọc song ngữ đã có hình ngay dưới số trang. Đã gửi CEO tệp PDF và ảnh.
  **Dừng ở đâu:** CEO đã xem hình và cho gộp 22/12 (PR #84, #85). Cách làm
  từ nay: trang có hình thì xem ảnh quét 300–400 dpi, hiểu rồi vẽ bằng mã, chân hình ghi nguồn và chỗ in sai.
- **Bối cảnh:** CEO thấy luận giải các phái "rất khó hiểu", hỏi kho đã chiết được tinh hoa chưa. Đo: kho là mảnh
  trích rời (~9% ý có giải nghĩa, 1,3% có "vì sao"). CEO chọn "Thử trang tinh hoa".
- **Đã làm:** gộp PR #82 + deploy tay (CI deploy hỏng vì Tailscale máy chủ đăng xuất) + đồng bộ bảng ghim lên máy
  chủ. Nhánh `feat/tinh-hoa-thu`: `engine/tinh_hoa/` (nguyên liệu → soạn bằng MiniMax → máy kiểm → trình bày),
  `scripts/tinh_hoa_thu.py`, `tests/test_tinh_hoa.py` vào cổng (181 tệp). Máy kiểm điều kiện hai cách độc lập; chỉ
  ✅/⬜ khi kiểm TRỌN lời "khi", điều kiện theo năm/vận ghi riêng. Nháp + báo cáo ở `data/tinh_hoa/` (gitignore).
- **Kết quả thử** (chi tiết ADR-0005): 14/14 trang qua máy kiểm; 83 điều kiện → lá có 6 / không 63 / tùy vận 6 /
  chưa kiểm 8. Sách gần như toàn nói theo tổ hợp sao → "Một câu" rút từ sách mỏng (lý do nên có phần Gốc). Thêm
  mục "Riêng lá này" (`engine/tinh_hoa/rieng.py`, máy nhặt câu khớp đúng lá). Sửa 3 lỗi chấm điều kiện (miếu có dấu,
  cặp sao, "nhóm sao sát"). Còn nợ: luật riêng cho "Một câu" ở cung nhạy cảm (Tật Ách / Tử Tức nêu lời sách như sự thật).
- **Dừng ở đâu:** đã gửi CEO bản so trước/sau 14 trang lá founder (`data/tinh_hoa/bao_cao_truoc_sau.html`, không
  vào git); chờ CEO quyết làm rộng hay chỉnh, và duyệt 2 đề xuất dưới.
- **CEO hỏi thêm (20/12):** nguyên lý gốc, chín tháng trong bụng mẹ, vì sao giờ sinh nói nhiều. Đã trả lời; đề xuất
  chờ duyệt: (1) thêm phần **Gốc** do máy suy (hành / âm dương / sinh khắc sao–cung) vào mỗi trang tinh hoa;
  (2) thêm **Thai Nguyên** vào máy Bát Tự (công thức khớp 3 sách; hiện engine không tính). Phép dưỡng thai theo tháng
  (Từ Chi Tài) chưa có trong kho — muốn đưa vào thì nạp 《千金要方》 quyển 2 / 《醫心方》 quyển 22.

- **CEO giao 21/12: "đi tìm hiểu nguyên lý gốc của vũ trụ".** Vòng 1 xong →
  [`docs/design/NGUYEN-LY-GOC-vong-1.md`](design/NGUYEN-LY-GOC-vong-1.md): sáu gốc + một tiên đề, số máy tự đo
  (`scripts/do_goc_troi.py`, lịch thiên văn DE440s), kho dày "lý / số" nhưng trống phần "trời".
- **CEO giao tiếp 21/12: "Tiếp tục nghiên cứu các luật gốc mà em phát hiện ra".** Vòng 2 xong →
  [`docs/design/NGUYEN-LY-GOC-vong-2.md`](design/NGUYEN-LY-GOC-vong-2.md) + hình
  `docs/design/nguyen-ly-goc-vong-2-doi-xung-12-chi.svg`. Cách làm: đặt quy tắc ngắn, máy sinh lại bảng, so với bảng
  đang chạy (`scripts/do_goc_luat.py`, khớp 100%); đo khí hậu ERA5 (`scripts/do_goc_khi_hau.py`). **Chỗ không khớp
  phải nhớ:** trục ẩm của mô hình nhiệt × ẩm trong `engine/tu_vi/ngu_hanh_nen.py` không đúng theo mùa ở Hoàng Hà —
  CHƯA sửa máy, chờ CEO duyệt. Ba chỗ còn ở mức lưu truyền (trục lục hợp, lục hợp hóa theo thất chính, nạp âm theo
  âm luật) cần cổ thư — nạp sách do CEO quyết.
- **CEO giao tiếp 21/12: "Tìm luật gốc trong kinh dịch xem."** Vòng 3 xong →
  [`docs/design/NGUYEN-LY-GOC-vong-3-kinh-dich.md`](design/NGUYEN-LY-GOC-vong-3-kinh-dich.md) + hai hình
  `nguyen-ly-goc-vong-3-*.svg`; chạy lại bằng `scripts/do_goc_kinh_dich.py` (phần lời hào cần bản phục dựng Ngô
  Tất Tố, không nằm trong git). Lớp hình khớp 100%; lớp lời: cát dồn về hào 2–5, hung dồn về hào 3–6, "ở giữa"
  có tác dụng còn "đúng ngôi" thì không. **Phải nhớ:** máy Mai Hoa lấy lời hào động từ bảng tra nhanh chỉ có
  9/384 hào (`engine/yi_wiki/hexagrams_64.py`); tệp `data/seeds/hexagram_texts_ngotatto.json` không nằm trong
  git và lẫn lời Văn Ngôn — CHƯA sửa, chờ CEO duyệt. Bản Ngô Tất Tố trong máy có lỗi chữ (2 chỗ nhầm âm dương,
  7 nhãn hào hỏng) — chỉ ghi nhận, chưa sửa. Đây là phân tích cấu trúc + đếm, KHÔNG phải đọc thâm nhuần.
- **CEO chỉnh hướng 21/12 (PHẢI NHỚ):** "Em phải xem từ cách gieo quẻ, cấu trúc quẻ, rồi vì sao người xưa lại đoán
  biết được sự vật hiện tượng, chứ đi soi từng chữ đo đúng sai làm gì ?" → "nguyên lý gốc" là **cơ chế**, không
  phải thống kê bề mặt. Vòng 4 →
  [`docs/design/NGUYEN-LY-GOC-vong-4-vi-sao-doan-biet.md`](design/NGUYEN-LY-GOC-vong-4-vi-sao-doan-biet.md) + hình
  `nguyen-ly-goc-vong-4-tu-gieo-toi-biet.svg`: gieo = ghim khoảnh khắc lên lưới (gieo theo giờ là đọc đồng hồ); quẻ
  = bản đồ một việc; biết được nhờ bốn trụ (luật biến, mầm việc, bản đồ đủ mặt, gạt cái ta) + một tiên đề (cái nhỏ
  mang hình cái lớn). Tổng hợp từ kho có số ý, CHƯA đọc thâm nhuần. Còn đề xuất chờ CEO: làm cùng mạch cho Tử Vi.
- **CEO chọn "1 đọc sâu" 21/12.** Bốn vòng xong, 82 trang đọc trọn theo lệ 20 trang →
  [`docs/design/doc-sau-vi-sao-nguoi-xua-doan-biet-duc-ket.md`](design/doc-sau-vi-sao-nguoi-xua-doan-biet-duc-ket.md)
  (gom) + bốn bản đúc kết `mai-hoa-q3-tam-yeu-thap-ung-vong-{1,2}-*.md`, `hoang-cuc-quan-vat-noi-thien-vong-{3,4}-*.md`
  + ba hình `*.svg`. Câu trả lời của hai sách là sáu mắt xích (người xem → bỏ cái ta → có động → đặt vào khuôn →
  so, không đọc thẳng → thấy vật ở đoạn nào của thịnh – suy) và bốn chỗ sách tự dừng. **Phải nhớ:**
  (1) Hoàng Cực đã đối được với nguyên văn chữ Hán nằm sẵn trong kho
  (`data/yi_publishing_mineru/hoang-cuc-kinh-the-kim-thuyet-thuong/auto/*_content_list.json`; tệp gộp trang, phải
  lọc theo nội dung). Bản Việt của sách này do máy tại chỗ dịch, sai ở chính các câu then chốt; dấu ghim "nguyên
  văn" chỉ có nghĩa là khớp bản Việt đang lưu. (2) Thiên Quan Vật Nội Thiên kết ở tr.296, lần đọc tháng 6 dừng ở
  tr.294. (3) Máy Mai Hoa gọi sai tên "Tam Yếu" và cộng điểm dấu ngoài theo từ khóa — CHƯA sửa, chờ CEO.
  (4) Nguyên văn chữ Hán của Mai Hoa quyển 3 không có dạng chữ trong kho. Chưa đọc lại: Nội Thiên tr.115–274.
- **CEO ra lệnh 21/12: "dịch lại từ chữ Hán các chương nguyên lý đi".** Xong ở kho máy dev →
  [ADR-0006](decisions/0006-dich-lai-tu-chu-han-chuong-nguyen-ly.md) (đủ số, cách soát, việc còn nợ) +
  [hướng dẫn dịch](design/DICH-LAI-TU-CHU-HAN-huong-dan.md). 71 trang Hoàng Cực (tr.73–115, 269–296).
  - **Đường làm:** `scripts/dich_lai_tu_chu_han.py` (tách chữ Hán theo trang thật → ghép song ngữ + cổng máy → xuất tệp
    đọc) rồi `scripts/nap_ban_dich_lai.py` (đo → `--ghi` có sao lưu → `--tach-y` → `--xuat-goi` / `--ap-goi`;
    `--khoi-phuc` trả lại theo lô). Bản dịch + sổ soát + gói nằm ở
    `data/yi_publishing/dich_lai/hoang-cuc-kinh-the-kim-thuyet-thuong/` (không vào git, sách có bản quyền); tệp đọc ở
    thư mục con `doc/`.
  - **Kho máy dev đã ghi** (lô `dich_lai_hc-20261221`, sao lưu `data/yi_wiki/wiki.sqlite3.bak-dichlai-20261221-225205`):
    1.070 ý cũ nghỉ, 1.525 ý mới "chờ duyệt".
  - **Máy chủ đã áp 22/12** (CEO: "Gộp"): PR #83 gộp, `main` = `f4791c56`, deploy tay (Tailscale máy chủ vẫn đăng
    xuất), áp gói TRONG container `yi-chronos` (chép script + gói vào `/tmp` của container, chạy `--ap-goi`).
    Sao lưu trên máy chủ: `/opt/yi-chronos/data/yi_wiki/wiki.sqlite3.bak-dichlai-20261222-070327`. Kho máy chủ
    khớp kho máy dev ở mọi mục của lô (ADR-0006 mục "Đưa lên máy chủ"). Ảnh máy chủ không có `json_repair`.
  - **Nguồn lực mới 22/12 (CEO giao cho dev):** lệnh `oz-gg` đọc sách quét và dịch máy bằng tín dụng Google Cloud
    của công ty (hạn 23/03/2027). Bốn chế độ: `doc` (Vision), `dich` (dịch cơ bản), và hai chế độ chỉ chạy trên máy
    chủ nội bộ: `doc --docai` (Document AI), `dich --llm` (Translation LLM). Hướng dẫn + giá: kho `oz-infra-codex`,
    `tools/google-cloud/README.md`; thư của quản trị nằm trong hộp thư dự án (ai-memory, `oz` / `yi-chronos`).
    Thử 22/12 trên 7 trang Hoàng Cực (≈ 0,08 USD): (a) `dich --llm` đọc trôi, giữ phần lớn thuật ngữ, nhưng tự chêm
    chú thích sai nghĩa ("phản quan" = "quay nhìn lại chính mình", trái với lời sách ngay câu sau), đọc sai tên
    (黄畿 → "Hoàng Cơ"), dịch một chữ 处 ba kiểu trong cùng trang, dồn thơ thành văn xuôi → chỉ làm bản nháp; các
    chương nguyên lý vẫn phải Sonnet + đọc đối chiếu. (b) `doc --docai` và Vision đọc chữ Hán sạch hơn bản MinerU
    (hết ô nhiễu, sửa đúng phần lớn chỗ đã ghi ngờ), mỗi máy sai một kiểu (Vision rớt chữ, Document AI nhầm
    噬嗑 / 贲) → đọc bằng hai máy rồi so, chỗ lệch mới cần soát. Cả hai không trả cấu trúc bảng, chỉ trả khối chữ
    kèm toạ độ. (c) Xem ảnh quét: chữ 虫 ở bảng tr.92 và các dãy số thiếu 万 ở tr.104 là **sách in vậy**, không phải
    quét sai → sửa bằng phép tính của hệ số, không phải đọc lại.
  - **Phải nhớ:** (1) dịch cổ văn bằng MiniMax hỏng, phải Sonnet + đọc đối chiếu; cổng máy không bắt được lỗi nghĩa.
    (2) Câu hỏi do máy tách ý viết còn lỗi (gán nhầm người nói, đảo chiều) → không duyệt mù lô ý mới.
    (3) Câu gốc của Iron #8 có hai cách ngắt; ba nhà chú xưa đọc "mệnh là cái đặt để lý và tính" — chờ CEO quyết lời
    Iron #8. (4) `-1` nay còn mang nghĩa "nghỉ vì trích từ bản dịch cũ"; xem sổ `atom_ghim_ha_dau` theo lô.
    (5) Sao lưu kho đang chạy WAL phải dùng lối sao lưu của SQLite (`nap_ban_dich_lai.sao_luu`), không chép tệp trơn.
    (6) Còn các bản sao kho ~620 MB trong thư mục nháp của phiên và một bản sao lưu trong `data/yi_wiki/`: giữ bản
    sao lưu tới khi máy chủ áp xong.

## Phiên trước (2026-12-19: GĐ 1 ghim nguồn)
- **Đã làm:** gộp PR #81 (kế hoạch + ADR-0004). Dựng GĐ 1 trên nhánh `feat/ghim-nguon`, PR #82:
  `engine/atomization/ghim.py` + bảng `atom_ghim` / sổ `atom_ghim_ha_dau`; sage tách `>` lời sách / `~` diễn giải;
  2 bảng giao diện hiện nhãn "Diễn giải"; tách ý mới ghim ngay khi ghi; `test_ghim_nguon.py` vào cổng (180 tệp).
  **Kho Mac đã ghi** (sao lưu `data/yi_wiki/wiki.sqlite3.bak-ghim-20261219-001347`): 67.503 ý có trạng thái,
  hạ dấu 3.423 ý, lô `ghim_v1-20261219`.
- **Dừng ở đâu:** (đã xong 20/12) gộp → deploy → đồng bộ máy chủ.
- **Việc tiếp theo:** sau deploy, đồng bộ máy chủ: sao lưu DB máy chủ → chép 2 bảng `atom_ghim` + `atom_ghim_ha_dau`
  (dump từng bảng, KHÔNG chép cả DB vì bảng sqlite-vec) → trong container chạy
  `engine.atomization.ghim.ap_dung_lo(conn, "ghim_v1-20261219")` (ảnh Docker không có `scripts/`) → kiểm số.
  Rồi GĐ 2 theo ADR-0004.

## Phiên trước (2026-12-18: "học hs-code-api, nâng cấp kho tri thức")
- **Đã làm:** đọc hs-code-api (ADR-0002/0005/0011/0012/0013/0014/0017/0020, `lib/tri-thuc/`); đo kho yi bằng
  `scripts/do_ghim_trich.py` (chỉ đọc); CEO chốt [ADR-0004](decisions/0004-nang-cap-tri-thuc-ghim-nguon.md): đi 5 giai
  đoạn theo thứ tự, hạ dấu duyệt 3.433 ý không ghim được (có sổ khôi phục), giữ 2.032 ý kho nội-dung-sao.
  Gộp PR #80 (bản đồ tiến độ). Đăng ký việc GPU #133/#134 (tách ý 286 đoạn Tử Vi) trên bảng việc .131.
- **Còn treo:** khi QT duyệt và chạy xong GPU #133/#134 thì nhập kết quả **qua bước ghim**, embed bge-m3, đồng bộ máy chủ.

## Phiên trước nữa (2026-12-04 → 05: "tối ưu dự án")
- **Đã làm:** PR #79 (34 commit) gộp vào `main` bằng fast-forward ở `d1e85c88`, deploy xanh. Kiểm trên trang
  thật: `/` no-cache; asset gzip + immutable; asset không có → 404; Kp `NOAA_SWPC` số thật (3.0), không stale;
  planet-positions 5,03 s → 0,18 s lần hai; khách bị chặn ở `/api/yi-hermes/context/founder` (403) và
  `/api/auth/persons` (401); restored-books 200; container healthy; nhật ký 30 phút 0 lỗi; van an toàn không bật
  (Traefik chuyển đúng địa chỉ khách); Celery đủ 6 việc.
- **Đã bỏ hẳn auto-sync trên Mac** (CEO chốt, ADR-0002). Mac đang ở `main` sạch.
- **Dừng ở đâu:** bản đồ tiến độ này (nhánh `docs/ban-do-tien-do`, PR riêng).
- **Việc tiếp theo:** sáng 2026-12-06 xem lại máy chủ (mục 7 bước 15 của `docs/design/TOI-UU-2026-12-04.md`);
  rồi làm theo các quyết định CEO đưa ra ở mục 5.

## Lưu ý cho phiên sau
- **Mọi đẩy lên `main` đều deploy thật** (kể cả chỉ sửa test/script). Làm trên nhánh + PR.
- Lùi phiên bản nếu cần: image `ghcr.io/ozvietnam/yi-chronos:sha-b275ac8` là bản trước PR #79 (mục 7 bản ghi).
- Plugin claude-mem có thể tự chèn khối `<claude-mem-context>` vào `AGENTS.md` / `CLAUDE.md` trên Mac — đừng commit khối đó (kho công khai).
- Máy dev `.venv` thiếu `fpdf2` + `redis` → 6 test của cổng bị bỏ qua ở Mac; CI chạy đủ.

## Câu hỏi đang mở (cần người quyết)
- Ba việc sau đợt đọc sâu 21/12 (bảng ở cuối `docs/design/doc-sau-vi-sao-nguoi-xua-doan-biet-duc-ket.md`): đổi nhãn
  "TAM YẾU" trên màn gieo quẻ; cho máy đọc dấu ngoài theo lối Thập Ứng; gắn cờ ý #1080239. (Việc thứ tư, dịch lại từ
  chữ Hán, CEO đã cho làm: ADR-0006.)
- Sau ADR-0007 (vẽ lại hình): CEO xem bảy hình rồi cho ý; có đưa hình lên web / vào sách xuất bản không; vẽ lại hình
  cho sách nào tiếp (Mai Hoa quyển 3, Tử Vi quyển 1, Thiết Bản, phần còn lại của Hoàng Cực).
- Sau ADR-0006 (PR #83 đã gộp, máy chủ đã áp 22/12): có sửa lời Iron #8 không; có dịch tiếp 414 trang còn lại không;
  nếu dịch tiếp: đọc lại chữ Hán cả cuốn bằng `oz-gg` (hai máy, ước dưới 1 USD) rồi nháp bằng `dich --llm` (ước ~16 USD
  tín dụng) và soát bằng Sonnet, hay vẫn dịch thẳng bằng Sonnet như 71 trang đầu;
  phản biện rồi duyệt 1.525 ý mới; dọn hai bản sao lưu `bak-dichlai-*` (máy dev + máy chủ) khi CEO cho.
- 16 việc ở mục 5 của `docs/design/TOI-UU-2026-12-04.md` (DB path, xoay khoá, cron Mac, số worker, Vercel dựng trùng,
  dọn ~11 GB Mac, lịch sử git, bản wiki gốc, tách main.py…).
