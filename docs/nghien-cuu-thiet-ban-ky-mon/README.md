# Viện Nghiên Cứu Thực Chứng — Mũi 2: Thiết Bản Thần Số & Kỳ Môn Độn Giáp

Thư mục lưu toàn bộ số liệu thực nghiệm, báo cáo phản biện và bộ kiểm thử tái lập cho 2 bộ môn bổ sung ngoài Bát Tự / Tử Vi (chạy song hành trên nhánh `agy/vien-thiet-ban-ky-mon-thuc-chung`, độc lập tuyệt đối với Mốc 5 Mũi A).

## Mục Lục Tài Liệu & Mã Nguồn

| Chuyên đề | Báo cáo | Số liệu JSON | Script tái lập | Test |
| --- | --- | --- | --- | --- |
| **Thiết Bản Thần Số** (`TB1–TB3`: `18.767` điều văn, hàm nén, bí ẩn `"lệch ~1/3"`, `N=100`) | [01-GIAI-PHAU-THIET-BAN-THAN-SO-18767-DIEU-VAN-VA-DO-LECH-TUOI.md](01-GIAI-PHAU-THIET-BAN-THAN-SO-18767-DIEU-VAN-VA-DO-LECH-TUOI.md) | [so-lieu-thiet-ban.json](so-lieu-thiet-ban.json) | `scripts/thiet_ban_ky_mon_lab/kiem_chung_thiet_ban.py` | `tests/thiet_ban_ky_mon_lab/test_kiem_chung_thiet_ban.py` |
| **Kỳ Môn Độn Giáp** (`KM1–KM3`: `10.000` mốc, `chabu` vs `zhirun`, `JPL DE440s`, 2 lỗi P0, `N=100`) | [02-GIAI-PHAU-KY-MON-DON-GIAP-1080-CUC-CACH-CUC-VA-JPL.md](02-GIAI-PHAU-KY-MON-DON-GIAP-1080-CUC-CACH-CUC-VA-JPL.md) | [so-lieu-ky-mon.json](so-lieu-ky-mon.json) | `scripts/thiet_ban_ky_mon_lab/kiem_chung_ky_mon.py` | `tests/thiet_ban_ky_mon_lab/test_kiem_chung_ky_mon.py` |

## 5 Phát Hiện Đinh (Đọc Trong 20 Giây)

1. **Giải mã dứt điểm `"bảng tuổi lệch ~1/3"` Thiết Bản (`TB3`):** Khớp tuyệt đối **`64,60%`** (lệch `35,40%`), nhưng đỉnh dịch chỉ số **`Δseq = 0`** (`1.369` vs `4–42` — bảng **không trôi**!) và khớp trong biên **`±1` tuổi đạt `87,66%`** (`100,00%` trên `436` câu chữ Hán!). Phần lệch chủ yếu là câu song niên / chênh tuổi mụ.
2. **Hàm nén cực đoan Thiết Bản (`TB2`):** `本命数` nén `518.400 × 2` lá sinh xuống **`750` giá trị** (`1.382,4 : 1`), `basic_so` (`van_nien.py`) nén xuống **`81` giá trị** (`6.400 : 1`), `kao_khac_cha_me` thiếu `父母爻` ở `12/60` năm và không bao giờ ra `4/12` con giáp (`Dần, Mão, Thân, Dậu`).
3. **Thiên văn Kỳ Môn rất chuẩn, nhưng 2 phái lệch nhau mạnh (`KM1`):** `core/tiet_khi.py` (`sxtwl`, `UTC+7`) chỉ lệch **`JPL DE440s`** trung bình **`18,72` giây** (cực đại `-57,11` giây, `100%` trong `1` phút); trong khi `chabu` (*Sách Bổ*) và `zhirun` (*Đặt Nhuận*) cho cục khác nhau ở **`39,35%`** số bàn!
4. **Phát hiện 2 lỗi P0 trong `engine/ky_mon/` (`KM2`):**
   - `cast.py:227` phóng đại `"Phi Điểu Trật Huyệt"` **`5,93×`** (`53,04%` vs `8,94%` thật, gắn nhầm `"Đại cát"` cho `4.410` bàn hung/khác!).
   - `personal_reading.py` bắn cứng **`10/26` insight ở `100,0%`** mọi bàn sinh, rò rỉ dữ liệu mẫu `1988` lên mọi người dùng!
5. **Bác bỏ thống kê mù `N = 100` danh nhân (`death_year <= 2015`, `MC = 20.000`):** Thiết Bản **`p = 0,5897`**; Kỳ Môn **`0/4` chỉ số đạt `Bonferroni`** (`p = 0,2729–0,6190`).
