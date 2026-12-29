# Kiểm Định Toán Học Thực Chứng 6 Môn Còn Lại (Chiến dịch Mốc 7–8 — Mũi B)

- **Ngày đo:** `2026-12-29`
- **Nhánh:** `agy/m7-tuoi-mu-adr0040-6schools-audit` (tách sạch từ `origin/main @ 4142fd45`)
- **Nguồn số liệu tái lập:** [so-lieu-6-mon.json](so-lieu-6-mon.json) sinh trực tiếp từ `scripts/audit_6_schools_lab/kiem_chung_6_mon.py` (`EXIT=0`).
- **Nguyên tắc:** Giữ ranh giới khoa học rõ ràng — chỉ khẳng định **phần tính toán đại số / lịch pháp kiểm chứng được**; gắn cờ minh bạch chỗ mã lỗi, chỗ giữ biên trung thực (không bịa số ngoài phạm vi sách), và chỗ chưa kiểm chứng thực nghiệm ngoài đời.

---

## 1. Bảng tổng hợp đo đạc 6 môn

| Môn | Không gian quét | Kết quả kiểm chứng | Lỗi / Phát hiện chính |
|---|---|---|---|
| **1. Lục Hào** (`engine/luc_hao/`) | `64` quẻ × `8` cung × `60` Hoa Giáp | `8` cung × `8` quẻ cân bằng (`64/64` Nạp Giáp đủ 6 hào, `64/64` \|Thế−Ứng\|=3, `64/64` Phục thần bù đủ 5 Lục Thân). **Tuần Không:** `10/60 → 60/60`. **`def luc_than_of`:** `1` định nghĩa (dòng `223`). | **P0 đã vá:** Tuần Không sai `50/60` ngày.<br>**P1 đã dọn:** xóa hàm `luc_than_of` trùng.<br>**P1 mở:** `cast_luc_hao` gán cứng `the_line=3, ung_line=6`. |
| **2. Mai Hoa** (`engine/mai_hoa/`, `engine/yi_wiki/cast.py`, `core/yi64/`) | `8×8 = 64` cặp Thể–Dụng; `64×6 = 384` trạng thái Hỗ/Biến | Đối xứng ngược Thể–Dụng: **`64/64`**. Khớp chéo Hỗ/Biến giữa 2 động cơ (`cast.py` ↔ `core/yi64`): **`384/384`**. Càn/Khôn mượn Hỗ từ Biến: **`12/12`**. Tháng 6 nhuận `2025-07-30T09:00`: **`đạt`** (`Ất Tỵ`, tháng `6` nhuận, ngày `6`, giờ `Tỵ`). | Không phát hiện lỗi P0/P1. |
| **3. Hoàng Cực** (`engine/hoang_cuc/`) | `129.600` năm (`-67016` → hết chu kỳ 1 Nguyên) | Bất biến phân cấp Nguyên–Hội–Vận–Thế: **`129.600/129.600`** năm (`12` Hội, `360` Vận, `4.320` Thế). Mốc neo năm `304` CN = Thế `2245`, Vận `188`, Hội `7`, năm `1` trong Thế: **`đạt`**. Ngoài biên Nguyên ném `ValueError`: **`đạt`**. Biên trung thực `nam_que` `1988–2019`: **`32/32` trả `None`**, cờ `suspect` ở `2043–2044`: **`đạt`**. | **INFO:** `nam_que.py` giữ đúng biên trung thực, không suy ngoại. |
| **4. Liên Hoa** (`engine/lien_hoa/`) | `64` cặp `(P, T)` × `2` giới = **`128`** bộ | Tất định (lặp lại cho kết quả y hệt): **`128/128`**. Ngũ hành tham chiếu TA: **`128/128`**. Gắn nhãn Lục Thân Không Thời: **`128/128`**. Số lượng Không Thời quan sát: `[5, 9, 13]`. | Không phát hiện lỗi P0/P1. |
| **5. Thần Số** (`engine/than_so/`) | Chuẩn hóa tên Việt, Master `11/22/33`, Pythagorean/Chaldean, bản quyền Campbell `1931` | Chuẩn hóa dấu (`Đ → D`): **`3/3`**. Bất biến chỉ số Expression có dấu ↔ không dấu: **`3/3`**. Giữ/rút Master `11/22/33`: **`đạt`** (`[11,22,33]` / `[2,4,6]`). Pythagorean `26` chữ (`1..9`) & Chaldean `26` chữ (`1..8`, không có `9`): **`đạt`**. Rào chắn bản quyền Campbell `1931` (`locked_clean`): **`có`**, rò nguyên văn dài (`>220` ký tự): **`0`**. | Không phát hiện lỗi P0/P1; giữ nguyên khoá Campbell `1931`. |
| **6. Đông Y** (`engine/dong_y/ngu_van_luc_khi.py`) | `60/60` Hoa Giáp (Ngũ Vận & Lục Khí theo *Tố Vấn*) | Ngũ Vận hợp hóa hợp lệ: **`60/60`**. Thái Quá (can dương): **`30/60`**. Bất Cập (can âm): **`30/60`**. Đối xung cặp chi `+6 mod 12` cùng Tư Thiên: **`60/60`**. Phép đối hợp (*involution* — áp 2 lần trở về chính nó) Tư Thiên ↔ Tại Tuyền `+3 mod 6`: **`60/60`**. | **P1 đã bổ sung:** thêm `phan_loai_van_khi_nam()` và 3 trường mặc định `thai_qua_bat_cap`, `tu_thien`, `tai_tuyen` trên `NguVanLucKhiResult` (tương thích ngược 100%). |

---

## 2. Chi tiết các lỗi đã vá và phát hiện còn mở

### 2.1. P0 ĐÃ VÁ — Tuần Không (旬空) Lục Hào chỉ đúng `10/60` ngày
- **Nguyên nhân gốc:** `engine/luc_hao/cast.py` gọi `VOID_BRANCHES_BY_DAY_STEM.get(day_stem, ())`, tức là chỉ tra theo **10 Thiên Can** thay vì **6 Tuần Giáp trong 60 Hoa Giáp**.
- **Hậu quả trước bản vá:** Chỉ khớp `10/60` (`16,67%`) ngày Hoa Giáp; **`50/60` (`83,33%`) ngày sai cặp Tuần Không**, và cặp **`(Tý, Sửu)`** (Tuần Giáp Dần) không bao giờ xuất hiện.
- **Bản vá (không phá hợp đồng cũ):** Thêm `void_branches_for_day_pillar(day_stem, day_branch)` vào `engine/luc_hao/constants.py` tính trực tiếp `chi_dau_tuan = (chi_idx - can_idx) % 12`, trả `((chi_dau_tuan + 10) % 12, (chi_dau_tuan + 11) % 12)` → khớp **`60/60`**. Giữ nguyên bảng `VOID_BRANCHES_BY_DAY_STEM` để không phá caller cũ trong `casting.py`.

### 2.2. P1 ĐÃ DỌN — Trùng lặp `def luc_than_of` trong `engine/luc_hao/jingfang.py`
- Đã xóa định nghĩa chết đầu tiên (bản nháp có ánh xạ sai ở comment `wait check`), chỉ giữ lại **1** định nghĩa chuẩn Kinh Phòng duy nhất tại dòng `223`.

### 2.3. P1 CÒN MỞ (chưa sửa trong PR này) — `cast_luc_hao` gán cứng `the_line = 3, ung_line = 6`
- Trong `engine/luc_hao/cast.py` (dòng `106–107`), `the_line` và `ung_line` đang bị gán cứng thay vì rút từ `primary_jingfang.shih_yao_position` / `ying_yao_position`.
- Giữ nguyên ở PR này để không làm vỡ hợp đồng đầu ra v1 hiện tại (`test_luc_hao_*`). Cần 1 PR riêng khi đội sản phẩm đồng bộ lược đồ (schema) đầu ra Lục Hào.

### 2.4. P1 ĐÃ BỔ SUNG — Thiếu phân loại Thái Quá / Bất Cập & Tư Thiên / Tại Tuyền trong Đông Y
- Đã thêm hàm `phan_loai_van_khi_nam(can_nam, chi_nam)` và 3 trường tương thích ngược trên `NguVanLucKhiResult` (`thai_qua_bat_cap`, `tu_thien`, `tai_tuyen`) khớp quy luật *Hoàng Đế Nội Kinh — Tố Vấn (Thiên Nguyên Kỷ Đại Luận)*:
  - `Tý–Ngọ` (*Thiếu Âm Quân Hỏa*) ↔ `Mão–Dậu` (*Dương Minh Táo Kim*)
  - `Sửu–Mùi` (*Thái Âm Thấp Thổ*) ↔ `Thìn–Tuất` (*Thái Dương Hàn Thủy*)
  - `Dần–Thân` (*Thiếu Dương Tướng Hỏa*) ↔ `Tỵ–Hợi` (*Quyết Âm Phong Mộc*)

### 2.5. Ghi chú ranh giới bản quyền & chống bịa số
- **Thần Số học (`Campbell 1931`):** Trạng thái `locked_clean` được xác nhận (`campbell_1931_locked_clean_guard = true`, `0` đoạn nguyên văn dài rò rỉ trong `engine/than_so/`). Không chạm vào các tệp dữ liệu bị khóa trước năm 2027.
- **Hoàng Cực (`nam_que.py`):** Giữ nguyên `32/32` năm `1988–2019` trả `None` và gắn cờ `suspect` ở `2043–2044` theo đúng chuẩn trung thực nguồn sách.

---

## 3. Đồng bộ nền tảng đi kèm (Tuổi mụ âm lịch & ADR-0040)

Cùng PR này đã khóa thêm 2 bất biến nền tảng trước khi mở khóa thu tiền:
1. **Đồng bộ `nam_am_lich` / `tuoi_mu` trên 10 tệp** (`do_nam_svg.py`, `cdk_cung_analyzer.py`, `doc_tien_trinh.py`, `van_han.py`, `loi_han.py`, `analyzer.py`, `cau_sach.py`, `chan_dung.py`, `personal.py`, `life_overview.py`): xóa toàn bộ kiểu cắt `int(birth[:4])` và xóa fallback cứng `1988`; giữ nhánh an toàn cho chuỗi `YYYY` 4 chữ số. Người sinh trước Tết (`1990-01-20T10:00:00`, năm âm `1989` Kỷ Tỵ) xem trong năm âm `2026` Bính Ngọ đều ra **`tuổi mụ = 38`** nhất quán.
2. **ADR-0040 trên `engine/vu_tru_luc.py`:** Mọi `ZoneInfo(...)` động đi qua `doi_gio.mui_dung(...)` / `doi_gio.mui_hien_tai(...)`; quét toàn bộ `api/`, `core/`, `engine/` còn **`0`** lời gọi `ZoneInfo(bien_mui_gio)` trực tiếp ngoài `doi_gio`.

---

## 4. Hướng dẫn tái lập kiểm chứng

```bash
PYTHONPATH=. .venv/bin/python3 scripts/audit_6_schools_lab/kiem_chung_6_mon.py
PYTHONPATH=. .venv/bin/python3 -m pytest tests/test_m7_tuoi_mu_adr0040_and_6schools.py -q
```
