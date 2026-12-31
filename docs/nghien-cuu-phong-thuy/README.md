# Viện Nghiên Cứu Thực Chứng — Phong Thủy Dương Trạch, Phi Tinh, Trạch Nhật & Vật Lý Kiến Trúc

Thư mục lưu trọn bộ số liệu thực nghiệm, báo cáo phản biện và kiểm thử tái lập cho phân hệ **Phong Thủy & Trạch Nhật** trên nền cổ thư phạm vi công cộng (*Hiệp Kỷ Biện Phương Thư*, *Bát Trạch Minh Cảnh*, *Huyền Không Phi Tinh*) kết hợp vật lý bức xạ Mặt Trời và gió mùa Việt Nam.

## Mục Lục 3 Chuyên Khảo

| Chuyên khảo | Báo cáo | Số liệu JSON | Script tái lập | Kiểm thử |
| --- | --- | --- | --- | --- |
| **01 — Dương Trạch & Trạch Nhật `2026`** (`PT1–PT3`: ma phương Lạc Thư, `Z₂³` Bát Trạch, `365` ngày năm `2026`) | [01-GIAI-PHAU-PHONG-THUY-DUONG-TRACH-VA-TRACH-NHAT.md](01-GIAI-PHAU-PHONG-THUY-DUONG-TRACH-VA-TRACH-NHAT.md) | [so-lieu-phong-thuy.json](so-lieu-phong-thuy.json) | `scripts/phong_thuy_lab/kiem_chung_phong_thuy.py` | `tests/test_phong_thuy.py` |
| **02 — Đại Tam Nguyên `180` năm Phi Tinh** (`PT4–PT5`: `1864–2043`, `2.160` đồ bàn, *Nhị Ngũ giao gia*, `1.200 − giao`) | [02-GIAI-PHAU-TAM-NGUYEN-180-NAM-PHI-TINH-VA-NHI-NGU-GIAO-GIA.md](02-GIAI-PHAU-TAM-NGUYEN-180-NAM-PHI-TINH-VA-NHI-NGU-GIAO-GIA.md) | [so-lieu-phi-tinh-180y.json](so-lieu-phi-tinh-180y.json) | `scripts/phong_thuy_lab/kiem_chung_phi_tinh_180y.py` | `tests/test_dot164_phi_tinh_180y.py` |
| **03 — Vật lý kiến trúc `5` đô thị & La Bàn `24` Sơn** (`PT6–PT7`: `360° × 5` đô thị VN, lưới `36.000` điểm `0,01°`) | [03-VAT-LY-KIEN-TRUC-5-DO-THI-VA-LECH-PHA-BAT-TRACH.md](03-VAT-LY-KIEN-TRUC-5-DO-THI-VA-LECH-PHA-BAT-TRACH.md) | [so-lieu-vat-ly-kien-truc-5-do-thi.json](so-lieu-vat-ly-kien-truc-5-do-thi.json) | `scripts/phong_thuy_lab/kiem_chung_vat_ly_5_do_thi.py` | `tests/test_dot167_vat_ly_5_do_thi.py` |

## 5 Phát Hiện Cốt Lõi

1. **Bất biến đại số:** Lạc Thư là ma phương chuẩn `3×3` tổng `15` (định thức `360`); toàn bộ `64/64` cặp *Bát Trạch* lập nhóm đối xứng XOR 3-bit (`Z₂³`) nên mỗi tuổi luôn có đúng `4/8` (`50%`) hướng hợp.
2. **Không có đồ bàn Phi Tinh sạch (`1864–2043`):** `0/2.160` đồ bàn sạch cả `8/8` hướng (luôn có `3–5/8` hướng mang cờ · `{3: 900, 4: 840, 5: 420}`, trung bình `3,78/8 = 47,22%`); `180/180` năm đều có `1–3` lần *Nhị Ngũ giao gia* (`55,56%` số năm có `3` lần, gồm năm Đinh Mùi `2027`).
3. **Bất đối xứng phương vị `1.200 − giao`:** **Càn (Tây Bắc)** chịu cờ nhiều nhất (**`1.200/2.160 = 55,56%`**, phần giao `0`), Khảm & Đoài `50,00%`, `5` hướng còn lại `44,44%`.
4. **Đông Tứ áp đảo Tây Tứ `+44,10 → +45,62` điểm khí hậu:** trên cả `5` đô thị (*Hà Nội, Huế, Đà Nẵng, TP.HCM, Cà Mau*), đỉnh đạt **`90,0@135°`**, đáy **`5,3@258°`** (lệch `7°` khỏi đỉnh nắng Tây `265° = 5,8`); trong khi `5/9 (55,56%)` số tuổi thuộc *Tây Tứ Mệnh*.
5. **Quy luật đóng của độ lệch từ (`36.000` điểm `0,01°`):** quên trừ độ lệch từ `δ` (`|δ| ≤ 15°`) gây đổi sơn đúng hệ thức **`|δ| / 15°`** (`3,33% → 13,33%`) và đổi cung quái **`|δ| / 45°`** (`1,11% → 4,44%`).
