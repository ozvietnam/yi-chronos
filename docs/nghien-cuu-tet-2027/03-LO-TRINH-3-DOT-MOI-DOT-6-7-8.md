# Đợt 5 — Lộ Trình 3 Đợt Mới Nối Mạch (`Đợt 6 → Đợt 7 → Đợt 8`)

Trạng thái đầu vào hiện tại (chiến dịch 5 đợt Đón Tết `bg-mya6e0it-065j`, gốc `origin/main @ 4dbc331fc` — **các PR chưa gộp `main`**, cần gộp theo đúng thứ tự phụ thuộc bên dưới):
- **Đợt 1:** `PR #236` (`OPEN`, `agy/tet-2027-gieo-que-xuat-hanh-dot1` @ `aa23f7a8`, auditor `ĐẠT`).
- **Đợt 2:** nhánh `agy/tet-2027-than-so-barnum-dot2` (mở rộng `base_rate_empirical.json` `188/188 → 217/217` với `hiem=20, thuong_gap=114, pho_bien_nen=83`, sửa 3 khoá Đại Lục Nhâm; `Jaccard` trên đủ `LP 1..9`: full JSON `0,9574`, string-only `0,9538`, varied-name `0,7955`; bất đồng Pytago/Chaldean `90,0%`).
- **Đợt 3:** nhánh `agy/tet-2027-don-css-3-panel-dot3` @ `92b4f40a` (dọn `142` var CSS cũ ở `VuTruLucNay.vue`, `LienHoaPanel.vue`, `LucHaoResultPage.vue`, auditor `ĐẠT`).
- **Đợt 4:** nhánh `agy/tet-2027-ast-bat-tu-ky-mon-dot4` (`4` thẻ AST Bát Tự/Kỳ Môn Lập Xuân `2027-02-04 08:46 +07:00` / `01:46 UTC`, `0` bắn trùng lá thường, trích dẫn kiểm chứng nguyên văn từ pack có sẵn; đồng bộ `base_rate_empirical.json` sau khi Đợt 2 gộp `main`).

Ba đợt kế tiếp sẵn sàng nối mạch (`A ∩ B = ∅`, `0-LLM`, `PUBLIC-DOMAIN`):

## Đợt 6 — Bảng *Hạc Thần (`鹤神`)* 60 Hoa Giáp & Nối Giao Diện Tết 2027
- **Phụ thuộc:** sau khi `PR #236` (Đợt 1) gộp `main` (hoặc tạo module độc lập `engine/phong_thuy/hac_than.py` trước).
- **Mục tiêu:** Hiện thực bảng 60 Hoa Giáp *Hạc Thần* chuẩn *Hiệp Kỷ Biện Phương Thư* (tách hẳn khỏi bảng 10 Can `hy_than`/`tai_than`) và vá lỗi thiếu nhánh `震` (`range(0, 8)` thay vì `range(0, 9)`, mất 5 ngày) đã phát hiện trong `engine/ky_mon/vendored/kinqimen/kinqimen.py:315-319`.
- **Cổng bác bỏ / nghiệm thu:** `60/60` trụ khớp nguyên bản cổ tịch (`16` ngày tại thiên `癸巳→戊申` + `44` ngày hạ giới), `pytest` xanh, `ADR-0040` sạch.
- **Tệp dự kiến:** `engine/phong_thuy/hac_than.py` (hoặc nối vào `tet_xuat_hanh.py` sau gộp `#236`), `tests/test_hac_than.py`.

## Đợt 7 — Hạ Jaccard Barnum *Thần Số Học* (`0,9538 / 0,7955 → < 0,45`) & Nhãn Riêng *Chaldean*
- **Phụ thuộc:** sau khi Đợt 2 (và `PR #237` đang sửa `ThanSoPanel.vue`) gộp `main`.
- **Mục tiêu:** Từ phát hiện Đợt 2 (`string_values_only = 0,9538`, `varied_names = 0,7955`, `pythagorean_vs_chaldean = 90,0%`), tách phần lời bình đặc thù từng số khỏi khối tĩnh (`paradigm_note`/`cycles_hint`/`plain_summary` lặp) và gắn nhãn rõ `Pythagorean` vs `Chaldean` trên đầu ra `engine/than_so/`.
- **Cổng bác bỏ / nghiệm thu:** `string_values_only` (và `varied_names`) `Jaccard` trên đủ `LP 1..9` giảm xuống `< 0,45`; `100%` `pytest` `tests/test_than_so*` xanh.
- **Tệp dự kiến:** `engine/than_so/interpretation.py`, `scripts/bat_tu_lab/kiem_chung_than_so_barnum.py`, `tests/bat_tu_lab/test_than_so_barnum.py`.

## Đợt 8 — Dọn Nợ CSS Cũ Thật (`BatTuPanel` / `ChiemNghiem` / `NguHanhDoHinh`) & Vá 3+1 Lỗi Động Cơ Đã Xác Minh
- **Phụ thuộc:** độc lập trên `origin/main` (tránh `ThanSoPanel.vue` đang ở `PR #237`). *(Lưu ý: `KyMonPanel.vue` và `HoangCucPanel.vue` đã `0` alias cũ trên `origin/main @ 4dbc331fc`.)*
- **Mục tiêu:**
  1. Dọn sạch nợ `--bg-*`/`--text-*`/`--border-*`/`--accent-*` trên 3 panel còn nợ thật (`BatTuPanel.vue` `66`, `vutru/ChiemNghiem.vue` `35`, `NguHanhDoHinh.vue` `27` — tổng `128` lượt).
  2. Khép các lỗi thực chứng tồn kho đã kiểm đúng số dòng:
     - `engine/sky.py:283-286` (trong `_ascendant_midheaven`, đảo dấu `y/x` gây lệch `180°` Ascendant/Descendant — đã kiểm mặt trời mọc Hà Nội `2027-03-21`: `Sun 0,11°` vs `ASC 178,50°`!). **Cảnh báo:** `tests/test_natal_universe.py:21` đang ghim cứng `"virgo"` (kết quả của phép đảo `180°`), phải cập nhật kèm bằng chứng thiên văn thật.
     - `engine/solar_arc.py:32-38` (bảng `ASPECTS` thiếu cả **3 góc waning**: `240°`, `270°`, `300°`, không riêng `270°`).
     - `engine/life_timeline.py:27-37` (kiểm lại danh sách góc `270°` hồi quy/đối chiếu cho các hành tinh chậm).
     - `engine/family_system.py:73-78, 110-111, 206, 242, 380` (dùng năm dương thay vì năm âm lịch trước Tết dù dòng `113` đã gọi `calculate_chronos_state`).
- **Cổng bác bỏ / nghiệm thu:** `vitest` + `vite build` xanh; `pytest` chứng minh `before/after` thật trên từng lỗi động cơ; `oz-pr-auditor` **`ĐẠT`**.
