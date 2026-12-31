# Viện Nghiên Cứu Thực Chứng — Tình Duyên & Liên Môn (`Chặng 2`)

Thư mục lưu **báo cáo kiểm định đối chiếu trước → sau** cho các bộ chấm cặp và liên môn *Bát Tự × Tử Vi* (`engine/bat_tu/gieo_duyen.py`, `engine/tinh_duyen/cham_cap.py`, `engine/cross_paradigm/hon_nhan_song_phai.py`).

> **Lưu ý số liệu gốc:** Tệp [so-lieu-chang-2.json](so-lieu-chang-2.json) lưu số đo **TRƯỚC vá** (`10.000` cặp `_pair_score`, `600` lá `cham_cap`, `10.000` cặp ghép đôi, `200` lá `hon_nhan_song_phai`) để đối chiếu minh bạch với số sau vá trong báo cáo [01-GIAI-PHAU-TINH-DUYEN-LIEN-MON.md](01-GIAI-PHAU-TINH-DUYEN-LIEN-MON.md).

## Mục Lục

| Chuyên khảo | Báo cáo | Số liệu JSON (trước vá) | Script tái lập | Kiểm thử |
| --- | --- | --- | --- | --- |
| **01 — Giải Phẫu Tình Duyên · Liên Môn · `gieo_duyen._pair_score`** | [01-GIAI-PHAU-TINH-DUYEN-LIEN-MON.md](01-GIAI-PHAU-TINH-DUYEN-LIEN-MON.md) | [so-lieu-chang-2.json](so-lieu-chang-2.json) | `scripts/tinh_duyen_lab/kiem_chung_chang_2.py` | `tests/test_c2_tinh_duyen_lien_mon.py`, `tests/test_cham_cap.py`, `tests/test_hon_nhan_song_phai.py` |

## 4 Phát Hiện Định Lượng Chính (Trước → Sau Vá)

1. **Diệt bất đối xứng thứ tự tham số `_pair_score(a, b)`:** trên `10.000` cặp trộn `classical/balanced`, tỷ lệ lệch khi đảo chiều giảm từ **`2.513 / 10.000` (`25,13%`) → `0 / 10.000` (`0,00%`)**; ma trận Nạp Âm `5×5` đối xứng sẵn (`0/25`).
2. **Tỷ lệ nền `cham_cap` (`600` lá = `300` nữ + `300` nam):** không lạm phát `L4+L5` (nữ `1,00%`, nam `2,00%`, cặp `2,82%`); đối chiếu chéo hạ cấp đúng `31/600` (`5,17%`).
3. **Giảm ảo giác gắn cờ `ranh_gioi`:** hạ từ **`463 / 600` (`77,17%`, gồm `248` lá `L1`) → `214 / 600` (`35,67%`)**, giảm `41,50` điểm % cảnh báo tràn lan.
4. **Diệt `đồng_tham` / `dị_tham` ảo trên `hon_nhan_song_phai` (`200` lá):** sửa cả nhánh điều kiện chết dòng `451` lẫn việc gán hướng trên văn bản rỗng:
   - Mục `5` (*lực Thê tinh*): `đồng_tham` **`186 → 6 / 200`** (`187/200` báo trung thực `một_phía`).
   - Mục `6` (*Hợp đôi*): `đồng_tham` **`200 → 75 / 200`** (`125/200` báo `một_phía`).
   - Mục `8` (*Con cái*): `đồng_tham` **`111 → 106 / 200`** (`5/200` báo `một_phía`, `dị_tham 89`).
   - Mục `12` (*Định khắc giờ sinh*): `dị_tham 143 / đồng_tham 57` → **`dị_tham 6 / đồng_tham 47`** (`147/200` báo `một_phía`).
