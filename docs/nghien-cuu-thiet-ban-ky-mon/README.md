# Viện Nghiên Cứu Thực Chứng — Mũi 2: Thiết Bản Thần Số & Kỳ Môn Độn Giáp

Thư mục lưu toàn bộ số liệu thực nghiệm, báo cáo phản biện và bộ kiểm thử tái lập cho 2 bộ môn bổ sung ngoài Bát Tự / Tử Vi (chạy song hành trên nhánh `agy/vien-thiet-ban-ky-mon-thuc-chung`, độc lập tuyệt đối với Mốc 5 Mũi A).

## Mục Lục Tài Liệu & Mã Nguồn

| Chuyên đề | Báo cáo | Số liệu JSON | Script tái lập | Test |
| --- | --- | --- | --- | --- |
| **Thiết Bản Thần Số** (`TB1–TB3`: `18.767` điều văn, hàm nén, bí ẩn `"lệch ~1/3"`, `N=100`) | [01-GIAI-PHAU-THIET-BAN-THAN-SO-18767-DIEU-VAN-VA-DO-LECH-TUOI.md](01-GIAI-PHAU-THIET-BAN-THAN-SO-18767-DIEU-VAN-VA-DO-LECH-TUOI.md) | [so-lieu-thiet-ban.json](so-lieu-thiet-ban.json) | `scripts/thiet_ban_ky_mon_lab/kiem_chung_thiet_ban.py` | `tests/thiet_ban_ky_mon_lab/test_kiem_chung_thiet_ban.py` |
| **Kỳ Môn Độn Giáp** (`KM1–KM3`: `10.000` mốc, `chabu` vs `zhirun`, `JPL DE440s`, 2 lỗi P0, `N=100`) | [02-GIAI-PHAU-KY-MON-DON-GIAP-1080-CUC-CACH-CUC-VA-JPL.md](02-GIAI-PHAU-KY-MON-DON-GIAP-1080-CUC-CACH-CUC-VA-JPL.md) | [so-lieu-ky-mon.json](so-lieu-ky-mon.json) | `scripts/thiet_ban_ky_mon_lab/kiem_chung_ky_mon.py` | `tests/thiet_ban_ky_mon_lab/test_kiem_chung_ky_mon.py` |
| **Thiết Bản Đợt 2** (`TB4–TB5`: `749/749` đối cực, vá `正刻\|700`, `32/288` khuyết, `0/144` *Cung Mệnh*) | [03-KIEM-TOAN-BANG-KHOI-SO-DOI-XUNG-749-VA-DINH-LY-CUNG-MENH.md](03-KIEM-TOAN-BANG-KHOI-SO-DOI-XUNG-749-VA-DINH-LY-CUNG-MENH.md) | [so-lieu-thiet-ban-dot-2.json](so-lieu-thiet-ban-dot-2.json) | `scripts/thiet_ban_ky_mon_lab/kiem_chung_thiet_ban_dot_2.py` | `tests/thiet_ban_ky_mon_lab/test_kiem_chung_thiet_ban_dot_2.py` |
| **Thiết Bản Đợt 3** (`TB6–TB7`: `60` Hoa Giáp *Khảo Khắc*, `27/64` quẻ, `Dần/Thân/Dậu = 0/60`, `χ² = 36,40`) | [04-KIEM-TOAN-KHAO-KHAC-60-HOA-GIAP-VA-THIEN-LECH-CON-GIAP.md](04-KIEM-TOAN-KHAO-KHAC-60-HOA-GIAP-VA-THIEN-LECH-CON-GIAP.md) | [so-lieu-kao-khac-60.json](so-lieu-kao-khac-60.json) | `scripts/thiet_ban_ky_mon_lab/kiem_chung_kao_khac_60.py` | `tests/thiet_ban_ky_mon_lab/test_kiem_chung_kao_khac_60.py` |

## 7 Phát Hiện Đinh (Đọc Trong 25 Giây)

1. **Giải mã dứt điểm `"bảng tuổi lệch ~1/3"` Thiết Bản (`TB3`):** Khớp tuyệt đối **`64,60%`** (lệch `35,40%`), nhưng đỉnh dịch chỉ số **`Δseq = 0`** (`1.369` vs `4–42` — bảng **không trôi**!) và khớp trong biên **`±1` tuổi đạt `87,66%`** (`100,00%` trên `436` câu chữ Hán!). Phần lệch chủ yếu là câu song niên / chênh tuổi mụ.
2. **Hàm nén cực đoan Thiết Bản (`TB2`):** `本命数` nén `518.400 × 2` lá sinh xuống **`750` giá trị** (`1.382,4 : 1`), `basic_so` (`van_nien.py`) nén xuống **`81` giá trị** (`6.400 : 1`). *(Ghi chú hậu Phục Thần: `kao_khac_cha_me` đã phủ `60/60`, xem mục 7.)*
3. **Thiên văn Kỳ Môn rất chuẩn, nhưng 2 phái lệch nhau mạnh (`KM1`):** `core/tiet_khi.py` (`sxtwl`, `UTC+7`) chỉ lệch **`JPL DE440s`** trung bình **`18,72` giây** (cực đại `-57,11` giây, `100%` trong `1` phút); trong khi `chabu` (*Sách Bổ*) và `zhirun` (*Đặt Nhuận*) cho cục khác nhau ở **`39,35%`** số bàn!
4. **Phát hiện 2 lỗi P0 trong `engine/ky_mon/` (`KM2`):**
   - `cast.py:227` phóng đại `"Phi Điểu Trật Huyệt"` **`5,93×`** (`53,04%` vs `8,94%` thật, gắn nhầm `"Đại cát"` cho `4.410` bàn hung/khác!).
   - `personal_reading.py` bắn cứng **`10/26` insight ở `100,0%`** mọi bàn sinh, rò rỉ dữ liệu mẫu `1988` lên mọi người dùng!
5. **Bác bỏ thống kê mù `N = 100` danh nhân (`death_year <= 2015`, `MC = 20.000`):** Thiết Bản **`p = 0,5897`**; Kỳ Môn **`0/4` chỉ số đạt `Bonferroni`** (`p = 0,2729–0,6190`).
6. **Toàn vẹn bảng khởi số Thiết Bản (`TB4–TB5`, hậu `#940`):** **`749/749`** cặp `初刻 ↔ 正刻` đối cực chuẩn, sửa lỗ hổng duy nhất `正刻|700` (`临 → 遁`); **`256/288`** (`88,89%`) cấu hình *Bản mệnh* đủ `4` mục (`32` ô khuyết); lưu niên `1..80` đủ **`1.600/1.600` (`100%`)**; *Nạp Âm* khớp **`60/60`** nhưng *Tiên Thiên Mệnh Số* và *Cung Mệnh* Bát Tự trùng **`0/144`** theo định lý chênh lẻ `(2m − 3) mod 12`.
7. **Thiên lệch *Khảo Khắc* 60 Hoa Giáp (`TB6–TB7`):** quy tắc chẵn–lẻ khóa cứng hạ quái ở **`4/8`** quái (`Cấn = 25/60`), chỉ sinh **`27/64` (`42,19%`)** quẻ và **`0/60`** cung Khảm (hành Thủy); bổ sung *Phục Thần* (`48 + 12 = 60/60`) giúp *Mão* đạt `3/60` nhưng **`Dần, Thân, Dậu` vẫn `0/60`**, riêng *Tỵ/Ngọ/Hợi* chiếm **`30/60` (`50,00%`, `χ² = 36,40`, `p = 0,000145`)**; hai bảng lưu độ cách đều cố định **`602`** (`9003..9553` vs `9605..10155`).
