# ADR-0056: Phủ kín Cặp Hình Tượng Kép đời thường 2027 trên toàn bộ bảng cổ Bát Tự

- **Trạng thái:** Đã hoàn tất và gộp `main` (`#1383`..`#1561`, riêng `#1555` chỉ mục hợp nhất & `#1566` dọn `TU_HINH` đang mở chờ CI).
- **Ngày:** 2027-01-01
- **Nền tảng kế thừa:** `ADR-0052` (Tầng 1 đời thường), `ADR-0053` (10×12 mùa sinh), `ADR-0054` (Cặp Hình Tượng Kép 2027), `ADR-0055` (đồng bộ Chu Dịch × Đông Y + giữ `HTTP 401`).

## Bối cảnh
Sau khi dựng xong cặp hình tượng cho 10 Nhật Chủ × 12 mùa sinh và 12 quẻ Tiêu Tức, người dùng vẫn gặp nhiều nhãn cổ dễ gây hoang mang hoặc khó hiểu ở các bảng phụ trên `BatTuPanel.vue` (`Kình Dương cách`, `Bệnh`, `Tử`, `Mộ`, `Tuyệt`, `Thập Ác Đại Bại`, `Cô Thần`, `Quả Tú`, `Tứ Phế`, Nạp Âm, Tiết Khí, Địa Chi giờ sinh) và ở tầng cơ sở (Thập Thần, Thiên Can, Ngũ Hành, Sinh/Khắc).

## Quyết định
Xây dựng các bảng từ điển **tất định, 0 LLM, bất biến bằng `MappingProxyType` / `Object.freeze`** không nhập vòng với engine lõi và không biến đổi dữ liệu đầu vào:

| Bảng dữ liệu | Tệp | Số mục chuẩn | Rào bảo vệ chính | PR |
| :--- | :--- | ---: | :--- | :--- |
| 10 Nhật Chủ × 12 mùa | `seasonal_imagery.py` + `modern_metaphors_2027.py` | 120 | 0 trùng cặp, 0 phong kiến | `#1383`, `#1391` |
| Chu Dịch × Đông Y | `seasonal_bridges.py` | 120 | Khớp 12 quẻ Tiêu Tức, rào y khoa | `#1436` |
| Cách cục phổ thông | `client/webapp/src/lib/batTuPlainVi.js` | 10 (+2 biến thể) | Khớp `THAP_THAN_TO_CACH` (gồm `Kình Dương`) | `#1477`, `#1556` |
| Vòng Trường Sinh | `truong_sinh_plain.py` | 12 | Rào rõ `Bệnh` / `Tử` / `Tuyệt` / `Mộ` | `#1479` |
| Thần Sát | `than_sat_plain.py` | 39 | Khớp 1:1 `SO_LUAT`, rào 12 sao nặng + `Thiên Y` | `#1480` |
| Cách đặc biệt | `special_pattern_plain.py` | 13 | 5 chuyên vượng + 5 hóa khí + 3 tòng | `#1482` |
| Nạp Âm | `nap_am_plain.py` | 30 (+4 dị bản) | Ghi chú *Trích Thiên Tủy* không đoán vận | `#1490` |
| Tiết Khí thiên văn | `tiet_khi_plain.py` | 24 | Khớp `SOLAR_TERMS`, rào y khoa | `#1491` |
| Địa Chi giờ sinh 24h | `chi_gio_plain.py` | 12 | Biên `Tý` `23:00–00:59`, rào y khoa | `#1493` |
| Thập Thần & Thiên Can | `thap_than_plain.py` | 20 (+3 alias) | 10 Thập Thần + 10 Thiên Can nguồn Python | `#1542` |
| Ngũ Hành & Sinh/Khắc | `ngu_hanh_plain.py` | 15 | 5 hành + 10 quan hệ đặt ranh giới lành mạnh | `#1545` |

Tổng cộng **`415` mục chuẩn** (`405` Python + `10` JS Cách cục; kèm `+9` tên biến thể/dị bản), toàn bộ chuẩn hóa `NFC`, `0` ẩn dụ phong kiến, `0` đoán vận, `0` chẩn đoán/kê đơn y khoa, `0` tên tác giả hiện đại có bản quyền.

## Đường nối API & giao diện
- `POST /api/bat-tu/holistic` (giữ nguyên `HTTP 401`, route inventory và chữ ký `verify_holistic_bat_tu`) bổ sung cộng thêm 9 khóa: `truong_sinh_plain`, `than_sat_plain`, `special_pattern_plain` (`#1487`), `nap_am_plain`, `tiet_khi_plain`, `chi_gio_plain` (`#1499`), `day_master_plain`, `day_element_plain`, `pillars_thap_than_plain` (`#1558`).
- `BatTuPanel.vue` tái sử dụng biến màu `--read-*`, `0` hex cứng, `0` tím AI, hiện thêm khối `battu-daymaster-plain` (`#1559`, `0` dòng CSS mới).
- `holistic_verifier.py` nâng đến **`v5`** (`#1515`, `#1532`, `#1561`): Tam Hợp, Tam Hội, Bán Hợp, Lục Xung, Lục Hợp, Ngũ Hợp thiên can, Tam Hình, Nhị Hình (`Tý–Mão`), Tự Hình (`luu_nien.TU_HINH`), Lục Hại, Lục Phá, Thiên Can Tứ Xung và Phục Ngâm.

## Hệ quả & ràng buộc
- Mọi thay đổi tương lai trên `SO_LUAT`, `TRUONG_SINH_PHASES`, `NAP_AM_NAMES`, `SOLAR_TERMS`, `EARTHLY_BRANCHES`, `THAP_THAN_TO_CACH`, `THAP_THAN_PLAIN` hoặc `HEAVENLY_STEMS` bị khóa 1:1 bởi bộ test Python (`#1556` khóa cả JS `batTuPlainVi.js`).
