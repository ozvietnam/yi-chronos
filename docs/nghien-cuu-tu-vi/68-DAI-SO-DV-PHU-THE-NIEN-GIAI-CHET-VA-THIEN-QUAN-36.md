# Chuyên khảo 68 — Đại số `dai_van_luu_nien_phu_the.py` (`518.400 × 12` ĐV, nhánh `Niên Giải` chết vì chẵn–lẻ), 36 hình mẫu `thien_quan_typology.py`, `cdk_noi_tam.py` & `6` trường phái

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-158-dv-phu-the-thien-quan-cdk.json`](so-lieu-dot-158-dv-phu-the-thien-quan-cdk.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_158.py`](../../scripts/tu_vi_lab/kiem_chung_dot_158.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_158.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_158.py).
> Lưu ý: kết quả thuần toán học tổ hợp & kiểm tra hợp đồng dữ liệu (`0-LLM`, không dùng dữ liệu đời tư); các nhận định cổ tịch được xem là kinh nghiệm cổ nhân kèm tỷ lệ nền (*base rate* — tần suất xảy ra tự nhiên).

## 1. Tóm tắt 4 phát hiện cốt lõi

1. **Nhánh chết chẵn–lẻ (`0/240 = 0,00%`) trong `luu_nien_phu_the_markers()` và tỷ lệ nền cảnh báo `90,72%` trên `518.400` lá × `12` Đại Vận (`engine/tu_vi/dai_van_luu_nien_phu_the.py`)**:
   - **Định lý bất khả thi chẵn–lẻ (*parity impossibility*):** Mọi năm được lọc vào `luu_nien_phu_the_markers()` đều thỏa `Hồng Loan ∈ {Mệnh, Mệnh−2, Mệnh+4, Mệnh+6} (mod 12)` — tức cùng tính chẵn/lẻ với cung `Mệnh`. Trong khi đó `Niên Giải = (10 − chi năm) mod 12 ≡ (Hồng Loan + 7) mod 12`, luôn **khác tính chẵn/lẻ** với `Mệnh` và `Phu Thê` (`Mệnh − 2`). Hệ quả: điều kiện *"Niên Giải đồng cung Mệnh/Phu Thê"* trong `luu_nien_phu_the_markers()` là **mã chết tuyệt đối (`0 / 240 = 0,00%`)**.
   - Trên **`720` trạng thái** (`12` vị trí Mệnh × `60` năm Hoa Giáp): `Hồng Loan`/`Thiên Hỷ` kích hoạt đúng **`240/720 = 33,33%`** (`4/12` năm); trong số đó `Lưu Văn Xương` và `Lưu Văn Khúc` mỗi sao chạm **`32/240 = 13,33%`**.
   - Trên toàn không gian **`518.400` lá × `12` Đại Vận = `6.220.800` ô Đại Vận** (đã xác nhận bất biến theo `6` chi cùng chẵn/lẻ với mỗi Thiên Can):
     - **`470.304 / 518.400 = 90,7222%`** lá số có ít nhất `1` Đại Vận dính `canh_bao` tại Phu Thê (phân bố số ĐV có cảnh báo/lá: `0: 48.096 · 1: 230.400 · 2: 183.456 · 3: 52.704 · 4: 3.744`).
     - **`299.520 / 518.400 = 57,7778%`** lá số dính *"Đại vận Hóa Kỵ nhập cung Phu Thê đại vận"*.
     - Tính theo ô Đại Vận (`6.220.800`): `770.400 (12,3843%)` có `canh_bao`, `412.992 (6,6389%)` là ĐV Hóa Kỵ tự nhập, `155.520 (2,5000%)` là cảnh báo riêng `3` sao (*Vũ Khúc / Thái Dương / Liêm Trinh*).
2. **Dữ liệu nháp lộ trực tiếp qua cổng sống `GET /api/tu-vi/q4/thien-quan-archetype/{hour}/{khac}` (`engine/tu_vi/thien_quan_typology.py`)**:
   - Trong trọn **`36` hình mẫu** (`12` giờ × `3` khắc):
     - **`24 / 36 (66,67%)`** mang nhãn `cung_name` chưa đặt tên (`"(chưa định danh)"`, `"(unnamed)"`, `"(chưa định danh — sau tiêu đề Tử Vi Đẩu Số tại Q4 p0269 r015)"`).
     - **`1 / 36`** lộ mã trang/dòng nội bộ (`p0269 r015`) ngay trong `cung_name`.
     - **`36 / 36 (100,0%)`** còn giá trị `khac_phu_mau` dạng thô (`None`, `tiên_khắc_mẫu`, `tiên_khắc_phụ`, `tiên_khắc_vô (= mẹ?)`, `vô_khắc_phá`, `(không rõ — bất đắc lực)`).
     - Phản hồi JSON vẫn trả trực tiếp hai khóa nội bộ `iron_rule_note` và `paradigm_note`.
3. **Độ khớp hoàn hảo `19/19` sao ở `engine/tu_vi/cdk_noi_tam.py`**:
   - Tập sao `CHAT` khớp khít **`19/19` (`0` sai lệch hai chiều)** với đầu ra `cast_chieu_dom_kinh()`.
   - Chỉ riêng sao `"Không"` không có mặt trong `_cuc()` (`chieu_dom_kinh_18_phi_tinh.json` có `"Hồng"`, đã ánh xạ sang `"Loan"`), nên `_the("Không", ...)` rơi về nhánh hợp lệ `"đứng riêng, không tính thuận nghịch"`.
4. **Kiểm chéo `6` trường phái trong `engine/tu_vi/so_sanh_6_phai_hop_tuoi.py`**:
   - **`0 / 240`** ô Tứ Hóa (`6` phái × `10` Can × `4` Hóa) rơi ra ngoài `3` nhóm `chinh_tinh / phu_tinh / sat_tinh`.
   - Độ đồng thuận độ sáng giữa `3` bảng khớp tuyệt đối với đo đạc đầu kỳ: *Tân Biên ↔ Toàn Thư Hán* **`54/161 (33,54%)`**, *Tân Biên ↔ Trung Châu* **`61/168 (36,31%)`**, *Toàn Thư Hán ↔ Trung Châu* **`102/161 (63,35%)`**.

## 2. Phân bố số Đại Vận có cảnh báo Phu Thê trên `518.400` lá số

| Số Đại Vận có `canh_bao` / lá | Số lá số | Tỷ lệ |
| ---: | ---: | ---: |
| 0 | 48.096 | 9,2778% |
| 1 | 230.400 | 44,4444% |
| 2 | 183.456 | 35,3889% |
| 3 | 52.704 | 10,1667% |
| 4 | 3.744 | 0,7222% |
| **Tổng ≥ 1** | **470.304** | **90,7222%** |

> **Ý nghĩa chống phóng đại cảnh báo:** Hơn **9 trên 10 lá số (`90,72%`)** đều có ít nhất một đại vận chạm `canh_bao` Phu Thê khi quét trọn đời. Vì vậy giao diện cần nêu rõ tần suất nền này thay vì trình bày như dấu hiệu hiếm gặp.

## 3. Khuyến nghị sửa lỗi kế tiếp (ngoài phạm vi PR tài liệu này)

- **`thien_quan_typology.py` / `GET /api/tu-vi/q4/thien-quan-archetype/{hour}/{khac}`** (ưu tiên cao nhất): Việt hóa sạch `khac_phu_mau` (bỏ `snake_case`, `None`, `(= mẹ?)`), ẩn hoặc gắn nhãn thân thiện cho `24/36` `cung_name` chưa định danh (gỡ mã `Q4 p0269 r015`), và xem xét đổi tên/loại hai khóa `iron_rule_note` / `paradigm_note` sang khóa hiển thị chuẩn (sau khi kiểm giao diện).
- **`dai_van_luu_nien_phu_the.py`**: gỡ hoặc ghi chú rõ nhánh chết chẵn–lẻ `Niên Giải` trong `luu_nien_phu_the_markers()` (nếu muốn kiểm `Niên Giải` hội chiếu tam phương tứ chính thay vì đồng cung, cần đổi phép kiểm rõ ràng và cập nhật mô tả).
