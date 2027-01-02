# Đợt 2 & Đợt 7 — Kiểm Chứng 12 Tầng & Chống Barnum: Thần Số Học Pytago / Chaldean (*Balliett ~1908 & Cheiro 1926 PD*)

- **Nhánh gốc Đợt 2:** `agy/tet-2027-than-so-barnum-dot2` (đã gộp `PR #240`) · **Nhánh Đợt 7:** `agy/dot7-than-so-giam-jaccard` (nền `origin/main @ 795b02e33`)
- **Kịch bản:** [`scripts/bat_tu_lab/kiem_chung_than_so_barnum.py`](../../scripts/bat_tu_lab/kiem_chung_than_so_barnum.py) · **Số liệu:** [`so-lieu-than-so-barnum-dot2.json`](so-lieu-than-so-barnum-dot2.json) · **Kiểm thử:** [`tests/bat_tu_lab/test_than_so_barnum.py`](../../tests/bat_tu_lab/test_than_so_barnum.py)
- **Mở rộng nền tỷ lệ `base_rate_empirical.json`:** **`188/188 → 217/217`** chuyên khảo (`15` trường phái, `0` fail-closed: `hiem=20, thuong_gap=114, pho_bien_nen=83, chua_do=0`).
  - *Đã sửa lỗi tra khoá Đại Lục Nhâm* trong `scripts/measure_monograph_base_rates.py:1509-1512`: `dln-tu-khoa-va-quan-he-chu-khach` `0 → 337/720 (46,81%, pho_bien_nen)`, `dln-cuu-tong-mon-tac-ke-va-ti-dung` `0 → 157/720 (21,81%, thuong_gap)`, `dln-dao-khac-mao-tinh-va-biet-trach` `0 → 97/720 (13,47%, thuong_gap)`.

## 1. Số Đo Thực Nghiệm Thật (`3.652` ngày `1970–1979` · `120` tên tổ hợp Zero-PII)

| Chỉ số kiểm định | Số đo | Wilson 95% | Đánh giá khoa học (`ADR-0002`) |
|---|---|---|---|
| Master Number (`11/22/33`) | `385 / 3.652` | **`10,54%`** `[9,59% – 11,58%]` | **`thuong_gap`** — cứ ~9 người có 1 người, không phải "rất hiếm" |
| Karmic Debt (`13/14/16/19`) | `870 / 3.652` | **`23,82%`** `[22,47% – 25,23%]` | **`thuong_gap`** — gần 1/4 mẫu ngày kiểm |
| Lệch giữa chuẩn cộng tách phần (cách A) & shortcut ngày sinh | `902 / 3.652` | **`24,70%`** `[23,33% – 26,12%]` | Sai lệch lớn khi web/app cộng gộp sai công thức |
| Shortcut che mất Karmic Debt trung gian | `791 / 3.652` | **`21,66%`** `[20,35% – 23,02%]` | Cần hiển thị vết tính `steps` minh bạch |
| **Bất đồng Pythagorean vs Chaldean (Expression)** | `108 / 120` | **`90,00%`** `[83,33% – 94,19%]` | **Hai hệ ra số khác nhau 9/10 lần** — bắt buộc ghi nhãn trường phái |
| Lệch chuẩn cộng tách phần (họ–đệm–tên) vs cộng phẳng | `13 / 120` | **`10,83%`** `[6,44% – 17,66%]` | Giữ chuẩn tách phần họ–đệm–tên |
| Trùng lặp token `reading` JSON (tên cố định, 9 ngày đủ `LP 1..9`) | `36` cặp | **`mean = 0,8645` (`max = 1,0`)** | Sau Đợt 7: `0,9574 → 0,8645`; `string_values_only`: `0,9538 → 0,8522` (`warning_gt_0_65 = true`); `varied_names`: `0,7955 → 0,6638` |
| **Độ phân biệt 9 nguyên mẫu `1..9` (`single_number_1_to_9_jaccard`)** | `36` cặp | **`mean = 0,1357` (`max = 0,1848`)** | **`< 0,45` ĐẠT**; cả 12 số (`1..9, 11, 22, 33`, `66` cặp): **`0,1275` (`max = 0,2083`)** |
| **Trung bình `role_matched` 9 hồ sơ khác nhau (`13` vai trò)** | `36` cặp/vai | **`mean = 0,2762`** | **`< 0,45` ĐẠT** (`role_matched_warning_gt_0_65 = false`); có gắn `system_label_vi` |

## 2. Giải Thích Trung Thực Độ Trùng `Jaccard` & Giới Hạn Còn Lại
- Đợt 7 rút gọn `describe_compact()` cho `karmic_lessons`, `hidden_passion`, `bridges`; lược lặp văn bản thừa ở `plain_summary` (vẫn giữ `master_note` trên `bullets` và xoá từ `"predict"` ở `cycles_hint`); và gắn `system` + `system_label_vi` (`Pythagorean` ghi rõ biến thể cộng tách phần hệ Pytago hiện đại riêng với nền `Balliett ~1908`; `Chaldean` ghi rõ `Cheiro 1926 PD` chỉ áp cho số tên, Đường Đời & Chu kỳ giữ Pythagorean).
- **Lý do đáy trùng tập giá trị (`sample_core_value_set_jaccard`):** 6 số cốt lõi rút **CÓ hoàn lại** từ `{1..9}` (có thể dính `11/22/33`); trên 9 hồ sơ mẫu (`kích thước tập = [6, 5, 5, 5, 5, 5, 5, 3, 4]`), Jaccard thuần tập giá trị đã là **`0,3345` (`max = 0,6667`)**.
- **Chi tiết `13` vai trò trên 9 hồ sơ khác nhau (`varied_names`):** `attitude 0,1335 (max 0,1652)` · `personal_year 0,1335 (max 0,1652)` · `core.birthday 0,1394 (max 0,1810)` · `core.life_path 0,1480 (max 0,1810)` · `hidden_passion 0,1963 (max 1,0)` · `core.expression 0,2120 (max 1,0)` · `core.maturity 0,2107 (max 1,0)` · `core.soul_urge 0,2157 (max 1,0)` · `core.personality 0,2326 (max 1,0)` · `karmic_debts 0,2710 (max 0,9512)` · `karmic_lessons 0,3625 (max 0,7778)` · `plain_summary 0,5764 (max 0,7801)` · **`bridges 0,7593 (max 1,0)`** *(6 vai trò có `max = 1,0` khi 2 hồ sơ trùng đúng cùng 1 số; riêng `bridges` trên tên cố định tăng `0,5934 → 0,6603` vì `describe_compact` cắt bớt từ đặc trưng nhưng giữ nguyên `name_vi` lặp)*.

> *Bản quyền:* Tư liệu nền `PUBLIC-DOMAIN` (*Balliett ~1908* & *Cheiro 1926*); công thức cộng tách phần hiện đại (thuộc bản quyền hiện đại) được ghi chú tách bạch rõ. Không dữ liệu cá nhân thật, `0` LLM trả phí.
