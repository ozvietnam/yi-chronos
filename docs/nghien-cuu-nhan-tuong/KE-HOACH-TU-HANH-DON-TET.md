# Kế Hoạch Tự Hành Dọn Tết — 5 Đợt Nối Mạch (YI-Chronos)

> **Mã giao nhận:** `bg-mya6e0cc-f32n` · **Trạng thái tự nối ca:** giữ `autoResume: true` trong `.oz-commander-state.json`.
> **Nguyên tắc bất biến:**
> - **Mỗi đợt = 1 nhánh `agy/...` độc lập tách từ `origin/main` + 1 PR có số đo trước/sau + `oz-pr-auditor` `ĐẠT` + bật `gh pr merge --squash --auto` (Mode A).**
> - **Cấm tuyệt đối:** chạm `styles/main.css` hoặc `VuTruLucNay` / `LienHoa` / `LucHao` ở các lô không được giao, rò PII hoặc màu tím AI (`#6366f1/#8b5cf6/#a855f7/#7c3aed/#c4b5fd/#6a4a9c`).
> - **Chuẩn giao diện:** dùng 100% token `--read-*` (đồng bộ 3 nền: *Sơn Mài Hắc Kim*, *Tống Bản Giấy Dó*, *Đài Quan Tượng Đêm*), thuần Việt sạch, có kiểm thử tự động `vitest` + `vite build`.

---

## Đợt 1 — P0 UI Thần Số Học Pytago & Dọn Tím AI (`#237`, **ĐÃ GỘP `623aaa15b`**)
- **Phạm vi tệp:** `ThanSoPanel.vue`, `ThanSoPanel.test.js`, `GieoDuyenPanel.vue`, `SchoolIcon.vue`, `KE-HOACH-TU-HANH-DON-TET.md`.
- **Kết quả đo được:**
  1. Đưa `ActivePersonBar` ra ngoài lưới `.ts-form` 4 cột; khôi phục `<input v-model="form.birthDate" type="date" />`.
  2. Thay toàn bộ biến CSS cũ (`--accent-*`, `--border-soft/medium/accent`, `--bg-input`, `--text-primary/secondary/muted/faint`) và `rgba(255,255,255,0.035)` sang `--read-*`.
  3. Việt hóa sạch `Read/Gap/Improve`, `Essence`, `Duality`, `Transit P/M/S`, `Personal Month`, `PY/PM/PD`, `Inclusion`, `Balliett`, `Minor`, `Cornerstone/Capstone/First Vowel/Age Digit`, `Method A/Shortcut/Flat`.
  4. Đưa thẻ **Chu kỳ năm mới & hiện tại** lên ngay sau thẻ **Số Đường Đời**.
  5. Gỡ sạch màu tím AI ở `GieoDuyenPanel.vue` (`--gd-purple*` → `--gd-han*`) và `SchoolIcon.vue` (`violet`/`indigo` → `gold`).
- **Bổ trợ đã gộp cùng phiên:** `#233` (`6f15dd6bc`, dọn gọn toàn web `360/390/1440px`, khung đầu di động `263 → 105.8 px`, `-60%`), `#250` (`b8fa57179`, `GieoDuyenPanel` `#8a7079` + các composable tím AI).
- **Cổng ra:** `55/55` tệp (`404/404` ca) Vitest xanh + `vite build` xanh + `oz-pr-auditor ĐẠT`.

---

## Đợt 2 — Nhân Tướng Thực Chứng: Sạch Mã Máy & Ma Trận Ánh Sáng (`#252`, **ĐÃ GỘP `eead072d2`**)
- **Kết quả đo được:**
  1. Xóa sạch mã máy (`card-nt-*`, `bytes_zeroized=`, `storage_persisted=`, `Zero-Storage`, `Iron Rule #3/#8/#9`, `ADR-0042`, `t_now`, `t_0`, `AU4`) khỏi toàn bộ văn bản người dùng trên `NhanTuongPanel.vue`, `cross_ref.py`, `face_channel.py`, `demeanor_channel.py` (không sửa JSON pack).
  2. Thay bằng tên sách tiếng Việt `title_vi` và cam kết bảo mật tiếng Việt ngắn gọn.
  3. Bổ sung kiểm thử ma trận 5 tình huống ánh sáng tổng hợp (tối, cháy sáng, ngược sáng, lệch trái–phải, selfie 30 cm Ward 2018) xác nhận `bytes_zeroized=True` & `Cache-Control: no-store`.
- **Cổng ra:** `26/26` `pytest tests/test_nhan_tuong_*.py`, `strata12_ratchet --strict` `ĐẠT` (`packs=15 | diamond=229/229 | cards=266 | schools=12/12`), `55/55` Vitest (`404/404`), `vite build` xanh, `oz-pr-auditor ĐẠT`.

---

## Đợt 3 — Quét Sạch Biến CSS Cũ & Màu Tím AI Trên Toàn Bộ Panel Phụ
- **Lô 1 (`#243`, ĐÃ GỘP `60e58149f`):** `BatTuPanel.vue` (`66`), `NguHanhDoHinh.vue` (`26`, ánh xạ `--text-secondary` → `--read-text-soft` đạt AAA/AA 3 nền), `YiTimelineNarrativePanel.vue` (`#7a5ab0` + 6 `ROLE_COLOR` → `--read-*`, Việt hóa `Timeline narrative` & `method_id`).
- **Lô 2 (`#255`, ĐÃ GỘP `3564985cb`):** `HexagramDetailModal.vue` (`15`, vá gradient modal dùng `--read-surface-elevated`), `BuocDiPanel.vue` (`7`), `AuspiciousDayPanel.vue` (`3`, `.ln-nut` dùng `--read-btn-bg`/`--read-btn-fg`). **39/39 cặp tương phản PASS WCAG AA (`5.32:1` – `15.56:1`).**
- **Phần còn lại (nhường PR anh em tránh chồng tệp):** `#248` (`ChiemNghiem.vue`, `VongNgay.vue`, `logic.js`), `#249` (`GiaDaoPanel`, `HoangCucPanel`, `LunarReturnsPanel`, `TransitTimelinePanel`, `NavDropdown`...).

---

## Đợt 4 — Đo Nhịp Giọng 5 Giây Cục Bộ (`yi-nhan-tuong`, `#262`) & Vá P2 `#252`
- **Trạng thái:** đã hoàn tất và kiểm toán xong ở `PR #262` (chờ xác nhận gộp tự động Mode A).
- **Kết quả:** thêm `nhanTuongVoiceMeter.js` (thu mẫu PCM liên tục bằng `ScriptProcessorNode`, trung vị `F0`/`clarity` trên đa cửa sổ hữu thanh, `samples.fill(0)`, `AbortSignal` giải phóng micro khi rời tab), dòng **Khai Xuân Dưỡng Thần** (*Băng Giám* ch.1 & ch.7), vá 2 P2 `#252`.
- **Ghi chú chéo:** các mục `QA Ca 299` thuộc `yi-chronos`/`yi-bat-tu` (`Kỳ Môn`, `lich_conversion`) tiếp tục do nhánh sở hữu tương ứng xử lý để tránh chồng tệp.

---

## Đợt 5 — Kiểm Định E2E `N=64` Ca × Wilson 95% & Nghiệm Thu 5 Đợt Đón Tết
- **Trạng thái:** **ĐÃ HOÀN TẤT** kiểm định tất định `N=64` ca — chi tiết tại [05-BAO-CAO-NGHIEM-THU-5-DOT-DON-TET.md](05-BAO-CAO-NGHIEM-THU-5-DOT-DON-TET.md).
- **Số đo thực tế:** `zeroize = 64/64`, `Cache-Control: no-store = 64/64`, `rò mã máy = 0/64`, `max_retest_delta = 0.0000` (`[0.24, 0.526, 0.234]`), `max_warning_rate = 50.0% < 60%`.
- **Vận hành tiếp theo:** giữ nguyên `autoResume: true` trong `.oz-commander-state.json`; đợi máy chủ `kinhdich.online` kéo image `main` mới nhất theo `ADR-0026` để kiểm sống lần cuối.

---

## Quy Tắc Tự Nối Mạch (`autoResume: true`)
1. Xong 1 đợt → ghi lại `checkpoint` (mã PR, commit, kết quả test) và chuyển sang đợt kế tiếp còn mở trong tài liệu này.
2. Gặp Đèn Đỏ (đụng dữ liệu thật, CI đỏ 2 vòng liên tiếp, hoặc xung đột tệp với nhánh đồng nghiệp) → dừng nhánh đó, ghi rõ lý do và không tự ý gộp mã.
