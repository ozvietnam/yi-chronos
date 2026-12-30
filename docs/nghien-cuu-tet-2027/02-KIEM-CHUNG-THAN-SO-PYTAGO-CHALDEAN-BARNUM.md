# Đợt 2 — Kiểm Chứng 12 Tầng & Chống Barnum: Thần Số Học Pytago / Chaldean (*Balliett & Cheiro PD*)

- **Nhánh:** `agy/tet-2027-than-so-barnum-dot2` (nền `origin/main @ 4dbc331fc`)
- **Kịch bản:** [`scripts/bat_tu_lab/kiem_chung_than_so_barnum.py`](../../scripts/bat_tu_lab/kiem_chung_than_so_barnum.py) · **Số liệu:** [`so-lieu-than-so-barnum-dot2.json`](so-lieu-than-so-barnum-dot2.json) · **Kiểm thử:** [`tests/bat_tu_lab/test_than_so_barnum.py`](../../tests/bat_tu_lab/test_than_so_barnum.py)
- **Mở rộng nền tỷ lệ `base_rate_empirical.json`:** **`188/188 → 217/217`** chuyên khảo (phủ đủ **15 trường phái**, `0` fail-closed: `hiem=20, thuong_gap=114, pho_bien_nen=83, chua_do=0`).
  - *Đã sửa lỗi tra khoá Đại Lục Nhâm* trong `scripts/measure_monograph_base_rates.py:1509-1512` (từ khoá chữ thường sang đúng khoá `audit_720_khoa()`): `dln-tu-khoa-va-quan-he-chu-khach` `0 → 337/720 (46,81%, pho_bien_nen)`, `dln-cuu-tong-mon-tac-ke-va-ti-dung` `0 → 157/720 (21,81%, thuong_gap)`, `dln-dao-khac-mao-tinh-va-biet-trach` `0 → 97/720 (13,47%, thuong_gap)`.

## 1. Số Đo Thực Nghiệm Thật (`3.652` ngày `1970–1979` · `120` tên tổ hợp Zero-PII)

| Chỉ số kiểm định | Số đo | Wilson 95% | Đánh giá khoa học (`ADR-0002`) |
|---|---|---|---|
| Master Number (`11/22/33`) | `385 / 3.652` | **`10,54%`** `[9,59% – 11,58%]` | **`thuong_gap`** — cứ ~9 người có 1 người, không phải "rất hiếm" |
| Karmic Debt (`13/14/16/19`) | `870 / 3.652` | **`23,82%`** `[22,47% – 25,23%]` | **`thuong_gap`** — gần 1/4 dân số |
| Lệch giữa Decoz Method A & shortcut ngày sinh | `902 / 3.652` | **`24,70%`** `[23,33% – 26,12%]` | Sai lệch lớn khi web/app cộng gộp sai công thức |
| Shortcut che mất Karmic Debt trung gian | `791 / 3.652` | **`21,66%`** `[20,35% – 23,02%]` | Cần hiển thị vết tính `steps` minh bạch |
| **Bất đồng Pythagorean vs Chaldean (Expression)** | `108 / 120` | **`90,00%`** `[83,33% – 94,19%]` | **Hai hệ ra số khác nhau 9/10 lần** — bắt buộc ghi nhãn trường phái |
| Lệch Decoz tách họ–đệm–tên vs cộng phẳng | `13 / 120` | **`10,83%`** `[6,44% – 17,66%]` | Giữ chuẩn Decoz tách phần |
| Trùng lặp token `reading` JSON (9 ngày đủ **`LP 1..9`** `[1..9]`) | `36` cặp | **`mean = 0,9574` (`max = 1,0`)** | `string_values_only = 0,9538`; đổi sang 9 tên khác nhau vẫn **`0,7955`** (`> 0,65`) |

### Giải thích trung thực độ trùng `Jaccard` (phản biện phương pháp)
- Khoá JSON **không** phải nguyên nhân chính (`full JSON = 0,9574` gần sát `string_values_only = 0,9538`).
- Nguyên nhân thực gồm 3 lớp: (1) tên cố định `"HO SO MAU"` giữ nguyên `karmic_lessons`/`hidden_passion`/tên (đổi 9 tên vẫn còn `0,7955`); (2) khối tĩnh lặp nguyên văn (`karmic_debts mean = 1,0`, `paradigm_note`, `cycles_hint`); (3) thước `bag-of-words set Jaccard` sụp khi các vai trò hoán vị cùng tập văn bản nguyên mẫu.
- **Đo tách từng khoá (`string_values_only`, `36` cặp):** `attitude = 0,1343` (`max 0,1719`) · `personal_year = 0,1343` (`max 0,1719`) · `bridges = 0,5934` (`max 1,0`) · `core = 0,6543` (`max 0,9123`) · `plain_summary = 0,8289` (`max 0,9299`) · `karmic_debts = 1,0` (`max 1,0`).

> *Bản quyền:* 100% `PUBLIC-DOMAIN` (*Balliett* & *Cheiro 1897*; chỉ dùng tư liệu hết hạn bản quyền trước 2026). Không dữ liệu cá nhân thật, 0 LLM trả phí.
