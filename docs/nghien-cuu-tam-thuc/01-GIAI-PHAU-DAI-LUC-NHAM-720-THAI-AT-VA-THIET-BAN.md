# Giải Phẫu Đại Số Tam Thức (`Đại Lục Nhâm` · `Thái Ất`) & `Thiết Bản Thần Số` Độc Lập

- **Ngày đo:** `2026-12-29`
- **Bản nền:** `origin/main @ 5851ddeba`
- **Nguồn số liệu tái lập:** [so-lieu-tam-thuc.json](so-lieu-tam-thuc.json) · Kịch bản: [kiem_chung_tam_thuc.py](../../scripts/tam_thuc_lab/kiem_chung_tam_thuc.py) (`EXIT=0`).
- **Bản quyền nguồn:** `PUBLIC-DOMAIN` — *Lục Nhâm Đại Toàn* (`六壬大全`), *Thái Ất Kim Kính Thức Kinh* (`太乙金鏡式經`), *Thiết Bản Thần Số* & *Đồ Giải* (*Tứ Khố Toàn Thư*).
- **Ranh giới nhận thức (`ADR-0002`):** Báo cáo chỉ chứng minh các **bất biến toán học vòng quay lịch pháp** (`mod 12 / 24 / 60 / 72 / 360`) và **tính toàn vẹn kho điều văn / Phục Thần**; tuyệt đối không phán định cát hung cá nhân hay quốc gia.

---

## 1. Đại Lục Nhâm (`engine/tam_thuc/dai_luc_nham.py`) — `720` Khóa & `8.640` Toàn Không Gian

1. **Phép quét `720` khóa (`60` Hoa Giáp × `12` giờ tại `Nguyệt Tướng = Hợi`):**
   - Đủ cả **`10` nhánh của `9 Tông Môn`** kinh điển (tách rõ *Trọng Thẩm* và *Nguyên Thủ* trong *Tặc Khắc*):
     - `Tặc Khắc (Trọng Thẩm)`: **`218`** · `Tặc Khắc (Nguyên Thủ)`: **`119`** · `Tỷ Dụng`: **`81`** · `Thiệp Hại`: **`76`** · `Dao Khắc`: **`72`** · `Phục Ngâm`: **`60`** · `Phản Ngâm`: **`60`** · `Mão Tinh`: **`16`** · `Biệt Trách`: **`9`** · `Bát Chuyên`: **`9`** (tổng = **`720`**).
2. **Phép quét toàn không gian `8.640` bàn (`60` Hoa Giáp × `12` Nguyệt Tướng × `12` giờ):**
   - **Phát hiện đại số:** dù không gian `(60 × 12 offset)` có `720` khóa danh nghĩa, số chữ ký **`(Tứ Khóa, Tam Truyền)` phân biệt thực sự là `623`** (sau khi vá chiều xét `_thiep_hai_depth` cho `thuong_khac_ha` — `上克下` trên `33/76` ca Thiệp Hại; bản nháp trước đếm sai hướng là `621`).
   - **Đối xứng tuyệt đối chiều xoay `12` Thiên Tướng (`Quý Nhân`):** `thuận = 4.320` (`50,00%`), `nghịch = 4.320` (`50,00%`).

---

## 2. Thái Ất Thần Số (`engine/tam_thuc/thai_at.py`) — Chu kỳ `72` Cục & `360` Năm

1. **Kiểm chứng trọn 1 Kỷ Nguyên `360` năm (`1864–2223`):**
   - *Lưu ý mốc khởi:* năm `1864` (Giáp Tý) thuộc **`cuc_72 = 37` (`Mậu Tý Nguyên`)**; mốc khởi **`cuc_72 = 1` (`Giáp Tý Nguyên`)** gần nhất là năm **`2044` (Giáp Tý)**.
   - Số cục duy nhất: **`72 / 72`**.
   - Số Hoa Giáp duy nhất: **`60 / 60`** (`lcm(72, 60) = 360`, đồng bộ `5` Nguyên × `72` năm = `360` năm).
   - Phân bố `8` cung Cửu Cung ngoại vi (bỏ Trung Cung `5`): **mỗi cung đúng `45` năm tuyệt đối** (`1, 2, 3, 4, 6, 7, 8, 9` = `45` mỗi cung; `Trung Cung 5 = 0`).
   - Bất biến chu kỳ: **`period_72_exact = true`**, **`period_24_exact = true`**, **`period_360_sync_with_60_hoa_giap = true`**.
2. **Mốc mẫu năm `2026` (`Bính Ngọ`):**
   - `Thượng Nguyên Tích Niên = 10.155.943` · `Cục = 55 / 72` (`Nhâm Tý Nguyên`) · `Thái Ất` tại **cung `3` — `Cấn (艮)`** (năm `1/3`) · `Chủ Toán = 12` / `Khách Toán = 11` / `Định Toán = 23`.
   - **Giới hạn phép toán (`ghi_chu_phap`):** `Chủ Toán / Khách Toán` và `Thủy Kích` hiện tại là **chỉ số đại số rút gọn (chưa phải trọng số cổ điển `無天 / 無地 / 無人`)** của *Kim Kính Thức Kinh*.

---

## 3. Thiết Bản Thần Số Độc Lập (`ThietBanPanel.vue` + `api/thiet_ban_tam_thuc_routes.py`)

1. **Kho điều văn thật trong `wiki.sqlite3` (chỉ-đọc `?mode=ro`):**
   - **`thiet-ban-than-so`:** **`12.009`** điều văn.
   - **`thiet-ban-than-so-tujie`:** **`6.758`** điều văn.
   - **Tổng cộng: `18.767` điều văn.**
2. **Khung `Khảo Khắc` trên `60/60` trụ năm Hoa Giáp:**
   - Độ phủ: **`60 / 60 = 100,0%`** (`48` hào Phụ Mẫu hiện + `12` Phục Thần, `0` thiếu).
   - Cấu trúc khắc: **`96` sơ khắc (`8 × 12`, `15` phút/khắc)** và **`120` tiểu khắc (`10 × 12`, `12` phút/khắc)**.

---

## 4. Phủ 12 Tầng Tử Vi & Cổ Số (`strata12_ratchet --strict`)

- **`pack_tu_vi.json` (`W-STRATA-02`):** nâng từ `15 → 18` chuyên khảo 12 tầng & thẻ luật AST (`Hỏa–Linh 3 lối an đa thanh`, `101 dị bản đảo cực Toàn Thư`, `kiểm định N=600 cân bằng kép & khử Barnum Đôi`).
- **`pack_menh_so_chu_ky.json` (`W-STRATA-04`):** nâng từ `31 → 34` chuyên khảo 12 tầng & thẻ luật AST (`Thiết Bản Khảo Khắc 60/60`, `Hoàng Cực 129.600 năm & biên trung thực 1988–2019`, `Hà Lạc 384 hào & định lý 4 quẻ bất khả thi`).
- Tất cả SVG `image_schema` hợp lệ XML và **sạch màu tím AI**.
