# Kế Hoạch Tự Hành Dọn Tết — 5 Đợt Nối Mạch (YI-Chronos)

> **Mã giao nhận:** `bg-mya6e0cc-f32n` · **Trạng thái tự nối ca:** giữ `autoResume: true` trong `.oz-commander-state.json`.
> **Nguyên tắc bất biến:**
> - **Mỗi đợt = 1 nhánh `agy/...` độc lập tách từ `origin/main` + 1 PR có số đo trước/sau + `oz-pr-auditor` `ĐẠT`**.
> - **Cấm tuyệt đối:** tự gộp `gh pr merge` khi chưa có lệnh anh Thắng, chạm `styles/main.css` hoặc `VuTruLucNay` / `LienHoa` / `LucHao` ở Đợt 1, rò PII hoặc màu tím AI (`#6366f1/#8b5cf6/#a855f7/#7c3aed/#c4b5fd/#6a4a9c`).
> - **Chuẩn giao diện:** dùng 100% token `--read-*` (đồng bộ 3 nền: *Sơn Mài Hắc Kim*, *Tống Bản Giấy Dó*, *Đài Quan Tượng Đêm*), thuần Việt sạch, có kiểm thử tự động `vitest` + `vite build`.

---

## Đợt 1 — P0 UI Thần Số Học Pytago & Dọn Tím AI (`bg-mya6e0cc-f32n`, đang chạy)
- **Phạm vi tệp:** `ThanSoPanel.vue`, `ThanSoPanel.test.js`, `GieoDuyenPanel.vue`, `SchoolIcon.vue`, `KE-HOACH-TU-HANH-DON-TET.md`.
- **Cấm chạm:** `styles/main.css`, `VuTruLucNay`, `LienHoa`, `LucHao`.
- **Mục tiêu đo được:**
  1. Đưa `ActivePersonBar` ra ngoài lưới `.ts-form` 4 cột; khôi phục `<input v-model="form.birthDate" type="date" />`.
  2. Thay toàn bộ biến CSS cũ (`--accent-*`, `--border-soft/medium/accent`, `--bg-input`, `--text-primary/secondary/muted/faint`) và `rgba(255,255,255,0.035)` sang `--read-*`.
  3. Việt hóa sạch `Read/Gap/Improve`, `Essence`, `Duality`, `Transit P/M/S`, `Personal Month`, `PY/PM/PD`, `Inclusion`, `Balliett`, `Minor`, `Cornerstone/Capstone/First Vowel/Age Digit`, `Method A/Shortcut/Flat`.
  4. Đưa thẻ **Chu kỳ năm mới & hiện tại** lên ngay sau thẻ **Số Đường Đời**.
  5. Gỡ sạch màu tím AI ở `GieoDuyenPanel.vue` (`--gd-purple*` → `--gd-han*`) và `SchoolIcon.vue` (`violet`/`indigo` → `gold`).
- **Cổng ra:** `ThanSoPanel.test.js` + toàn bộ `vitest run` xanh + `vite build` xanh + `oz-pr-auditor ĐẠT`.

---

## Đợt 2 — Nhân Tướng Thực Chứng: Đồng Bộ Ảnh Di Động & Kiểm Thử E2E Ánh Sáng
- **Điều kiện kích hoạt tự động:** Đợt 1 mở PR xong và sạch hàng đợi lỗi P0.
- **Mục tiêu:**
  1. Kiểm thử chuỗi ảnh thật (synthetic fixture không PII) trên iOS Safari / Android Chrome cho `NhanTuongPanel.vue` (độ sáng, góc nghiêng, cảnh báo selfie ~30 cm theo Ward et al. 2018).
  2. Rà soát bộ kiểm `tests/test_nhan_tuong_*.py` đảm bảo xóa trắng 100% buffer RAM sau trích xuất và giữ `Cache-Control: no-store`.
  3. Bổ sung bảng đối chiếu `Hình < Khí < Thần < Tâm` liên kết *Băng Giám* (7 thiên) và *Tâm Tướng Thiên* dưới dạng thẻ dễ đọc trên di động `360px` / `390px`.
- **Cổng ra:** `pytest tests/test_nhan_tuong_*.py` xanh, `strata12_ratchet --strict` `ĐẠT`, ảnh chụp màn `360px` & `390px` không tràn ngang.

---

## Đợt 3 — Quét Sạch Biến CSS Cũ & Màu Tím AI Trên Toàn Bộ Panel Phụ
- **Điều kiện kích hoạt tự động:** Đợt 2 hoàn tất PR.
- **Mục tiêu:**
  1. Chạy `rg` lập danh sách toàn bộ panel còn biến `--text-primary/--border-soft/--accent-gold` cũ (ngoài vùng khóa `styles/main.css` và các panel đang bảo vệ).
  2. Chuyển dần từng lô nhỏ (`<= 3` panel / PR) sang `--read-*`, kèm test khóa cứng không tái phát.
  3. Kiểm tương phản sáng/tối trên cả 3 nền đọc (`sepia`, `paper`, `dark`).
- **Cổng ra:** `0` tím AI, `0` lỗi tương phản chữ trên `paper` (nền giấy sáng).

---

## Đợt 4 — Nối Hàng Đợi QA Ca 299 (`P1-02..P1-04` & `P2`)
- **Điều kiện kích hoạt tự động:** Đợt 3 hoàn tất hoặc khi có lệnh ưu tiên Ca 300.
- **Mục tiêu (bám sát `docs/roadmap.md`):**
  1. `P1-02`: Kỳ Môn Đàm Liên đọc đúng giờ sinh hồ sơ thay vì giờ hiện tại.
  2. `P1-03`: Đồng bộ `YI_ZI_CONVENTION=late` xuống `engine/yi_wiki/lich_conversion.py`.
  3. `P1-04`: Mở luồng xem trước thân thiện cho khách vãng lai (`Chân dung / Tử Vi / Bát Tự`).
  4. `P2`: Khắc phục tràn ngang Mai Hoa `390px`, bỏ lặp đoạn mô tả, thống nhất tuổi mụ / tuổi dương.
- **Cổng ra:** Mỗi mục có regression test riêng (Đỏ → Xanh), đo trước/sau thực tế.

---

## Đợt 5 — Tổng Duyệt Đón Tết & Nghiệm Thu Trực Tiếp `kinhdich.online`
- **Điều kiện kích hoạt tự động:** Đợt 1–4 đã sẵn sàng và có lệnh duyệt gộp của CEO.
- **Mục tiêu:**
  1. Kiểm chứng cổng CI tổng (`gate.sh` + `vitest run` + `npm run build`) xanh trên `main`.
  2. Chạy kiểm tra sống sau deploy trên desktop (`1440×900`) và điện thoại (`360×800`, `390×844`) cho các luồng chính: Trang đầu → Lá số / Năm mới Pytago → Gieo Duyên → Nhân Tướng → Trang Hội Tụ 12 môn.
  3. Cập nhật `docs/roadmap.md` và `docs/activeContext.md`, chỉ tắt `autoResume: false` sau khi hoàn tất cả 5 đợt và được nghiệm thu.

---

## Quy Tắc Tự Nối Mạch (`autoResume: true`)
1. Xong 1 đợt → ghi lại `checkpoint` (mã PR, commit, kết quả test) và chuyển sang đợt kế tiếp còn mở trong tài liệu này.
2. Gặp Đèn Đỏ (đụng dữ liệu thật, CI đỏ 2 vòng liên tiếp, hoặc xung đột tệp với nhánh đồng nghiệp) → dừng nhánh đó, ghi rõ lý do và không tự ý gộp mã.
