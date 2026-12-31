# Viện Nghiên Cứu Thực Chứng — Tam Thức (`Đại Lục Nhâm` · `Thái Ất`) & `Thiết Bản Thần Số`

Thư mục lưu **chuyên khảo giải phẫu đại số** cho *Đại Lục Nhâm* (`720` khóa & `8.640` toàn không gian), *Thái Ất Thần Số* (chu kỳ `72` cục / `360` năm) và *Thiết Bản Thần Số* (`18.767` điều văn thực trong cơ sở dữ liệu tri thức, khung *Khảo Khắc* `60/60` trụ năm).

- **Ấn bản PDF tổng hợp liên quan:** [thiet-ban-ky-mon-thuc-chung-tong-hop-v1.0.pdf](../../data/published/thiet-ban-ky-mon-thuc-chung-tong-hop-v1.0.pdf) (`10` trang A4, `34` mục lục, `PUBLIC-DOMAIN`).
- **Tuyến mã nguồn chính:** `engine/tam_thuc/dai_luc_nham.py`, `engine/tam_thuc/thai_at.py`, `api/thiet_ban_tam_thuc_routes.py`.
- **Ranh giới nhận thức (`ADR-0002`):** chỉ chứng minh bất biến vòng quay lịch pháp (`mod 12 / 24 / 60 / 72 / 360`) và tính toàn vẹn kho điều văn; không phán định cát hung cá nhân hay quốc gia.

## Mục Lục

| Chuyên khảo | Báo cáo | Số liệu JSON | Script tái lập | Kiểm thử |
| --- | --- | --- | --- | --- |
| **01 — Đại Lục Nhâm `720` · Thái Ất `360` Năm · Thiết Bản `18.767` Điều Văn** | [01-GIAI-PHAU-DAI-LUC-NHAM-720-THAI-AT-VA-THIET-BAN.md](01-GIAI-PHAU-DAI-LUC-NHAM-720-THAI-AT-VA-THIET-BAN.md) | [so-lieu-tam-thuc.json](so-lieu-tam-thuc.json) | `scripts/tam_thuc_lab/kiem_chung_tam_thuc.py` | `tests/test_tam_thuc_thiet_ban_pack.py`, `tests/test_tam_thuc_thiet_ban_strata12.py` |
| **02 — Va Chạm `720` Khóa, Tam Truyền `3,40×` & Thái Ất `5×72` (Ảnh chụp `2027`)** | [02-GIAI-PHAU-THAI-AT-360-NAM-VA-DAI-LUC-NHAM-720-SO-TRUYEN.md](02-GIAI-PHAU-THAI-AT-360-NAM-VA-DAI-LUC-NHAM-720-SO-TRUYEN.md) | [so-lieu-tam-thuc-dot2.json](so-lieu-tam-thuc-dot2.json) | `scripts/tam_thuc_lab/kiem_chung_tam_thuc_dot2.py` | `tests/test_dot204_tam_thuc_dot2.py` |

## 5 Phát Hiện Định Lượng Chính

1. **Đại Lục Nhâm (`720` khóa & `8.640` bàn):** đủ `10` nhánh của `9 Tông Môn` (*Trọng Thẩm* `218`, *Nguyên Thủ* `119`, *Tỷ Dụng* `81`, *Thiệp Hại* `76`, *Dao Khắc* `72`, *Phục Ngâm* `60`, *Phản Ngâm* `60`, *Mão Tinh* `16`, *Biệt Trách* `9`, *Bát Chuyên* `9`). Trên `8.640` bàn có **`623`** chữ ký `(Tứ Khóa, Tam Truyền)` phân biệt (đã vá `33/76` ca *Thiệp Hại* hướng `thượng khắc hạ`); đối xứng chiều xoay *Quý Nhân* đúng **`4.320 / 4.320` (`50,00% / 50,00%`)**.
2. **Thái Ất Thần Số (`1864–2223`, `360` năm):** quét đủ `72/72` cục và `60/60` Hoa Giáp (`lcm(72, 60) = 360`). Phân bố `8` cung ngoại vi đều tuyệt đối **`45` năm/cung** (Trung Cung `5 = 0`); năm `2044` khởi `cuc_72 = 1` (*Giáp Tý Nguyên*). *Chủ Toán / Khách Toán* và *Thủy Kích* hiện là chỉ số đại số rút gọn, chưa áp trọng số cổ điển *Vô Thiên / Vô Địa / Vô Nhân*.
3. **Thiết Bản Thần Số (`18.767` điều văn):** gồm `12.009` điều văn *Thiết Bản Thần Số* và `6.758` điều văn bản *Đồ Giải* (đọc chỉ-đọc từ `wiki.sqlite3`). Khung *Khảo Khắc* phủ **`60/60` (`100,0%`)** trụ năm (`48` hào *Phụ Mẫu* hiện + `12` *Phục Thần*, `96` sơ khắc + `120` tiểu khắc).
4. **Phủ 12 tầng cổ số (`strata12_ratchet --strict`):** nâng `pack_tu_vi.json` (`15 → 18` chuyên khảo) và `pack_menh_so_chu_ky.json` (`31 → 34` chuyên khảo); mọi hình vẽ sơ đồ hợp lệ XML và sạch màu tím AI.
5. **Va chạm `623`, lệch Tam Truyền `3,40×` & Thái Ất `2027`:** trên `720` khóa Đại Lục Nhâm có `526` chữ ký đơn (`73,06%`) + `97` cặp trùng (`13,47%` cặp dư, `194/720 = 26,94%` khóa thuộc cặp trùng, `0` bộ ba), *Trung Truyền* `Hợi = 102` vs `Thìn = 30` (`3,40×`), *Sơ Truyền* bất biến trên cả `12/12` *Nguyệt Tướng*; Thái Ất lặp đúng `5×72` (*Chủ > Khách* `180/360 = 50,00%`, *Đinh Mùi `2027`*: `Cục 56/72`, *Cấn `3`*, `13 / 9 / 22`).
