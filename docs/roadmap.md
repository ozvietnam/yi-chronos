# 🗺️ Roadmap Tổng 12 Môn — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử cũ tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-02 (`origin/main` @ `9a38e12e9`) · **Live `https://kinhdich.online`:** Wave 38 `assets/index-CHvgc0y9.js` (`/api/health` → `200`, `5/5` container healthy; `Wave 39` `9a38e12e9` / run `53176554894` đang dựng GHCR — thay thế `1e5a468da` đã bị hủy). **Thư viện:** `360` thư mục (`363` mục) `data/restored_books/` · `303` PDF `data/published/` · `EXPECTED_FILES=352` (lô `#1939` nâng `361`).

## 🎯 Bảng Tiến Độ Tổng 12 Môn (2027 Đinh Mùi)

| # | Môn | Trạng thái trên `main` / Live `CHvgc0y9` | Bước kế tiếp (Chế độ Về Đích Tết) |
| ---: | :--- | :--- | :--- |
| 1 | **Tử Vi Đẩu Số** | `chu-de/doi-tam` `2.038/2.038` slug sạch (`#1887`), `luu-nguyet`/`bac-phai` (`#1913`), xóa cứng `2026` (`#1915`, `#1924`) | Lên Wave 39 đóng `[376-TV-CHUDE-01]`; gắn `LuuNguyet2027Card` (`#1938`) sau `#1932` |
| 2 | **Bát Tự Tứ Trụ** | `410` PR luồng `yi-bat-tu` (`51/51` liên tiếp `ĐẠT 0/0/0`), `luc-than` sạch `**` (`#1900`), `hư_phù` đồng bộ (`#1903`) | Đồng bộ nốt `trich_sach[0]` (`#1932`) & kiểm `bat-tu/luan-giai` |
| 3 | **Kinh Dịch (64 quẻ)** | `64/64` quẻ sạch `Insight`/khởi nghiệp (`#1872`), `insight_cot` `52/64` | Gộp `#1930` dọn nốt `SCOPE/Freelancer/demo/repetition` |
| 4 | **Mai Hoa Dịch Số** | Xanh `24tab` Desktop/Mobile (Ca 377), sạch `mai_hoa_ux_leak` | Đón PR `#1934` gieo quẻ theo giờ & 12 canh giờ |
| 5 | **Lục Hào (Kinh Phòng)** | 64×60 đối chiếu tất định, sạch cảnh báo `NFD` | Duy trì ổn định cổng `test_luc_hao*` |
| 6 | **Liên Hoa Độn Pháp** | Đã vá `97%` `[359-LH-01]` và sạch `24tab` | Đón PR `#1935` đối chiếu chéo Bát Tự |
| 7 | **Hoàng Cực Kinh Thế** | Phép năm-quẻ duy nhất (`Kinh Thế`), sạch lỗi `429` | Phối hợp soát mốc năm động hậu Tết 2027 |
| 8 | **Thiết Bản Thần Số** | Khóa bản quyền `403` fail-closed; `thiet-ban` sạch Việt hóa (`#1845`) | Giữ khóa cứng cho tới khi rõ bản quyền gốc |
| 9 | **Kỳ Môn Độn Giáp** | Đối chiếu Sách Bổ / Đặt Nhuận Tết Đinh Mùi 2027 (Mùng 1–7 đồng thuận `100%`) | Duy trì PDF *Độn Giáp Diễn Nghĩa* & nhãn Việt |
| 10 | **Đông Y · Vận Khí** | `cau-noi-suc-khoe` gập Tầng 3 (`#1912`, `#1923`); làm dịu `cau_noi[0]` | Lên Wave 39 đóng `[376-SK-01]`; bỏ default `2026` (`#1937`) |
| 11 | **Phong Thủy · Trạch Nhật** | Cẩm nang Tết Đinh Mùi 2027 PDF (`10x p95 = 542ms`), `paradigm` `0` hit | Bỏ default `survey_year=2026` (`#1937`) |
| 12 | **Nhân Tướng · Chiêm Tinh** | Cặp `#117–#118` (`#1886`, `#1889`) đã gộp; `universe-now` `307ms` đơn lẻ (`10x: 1.53s`) | Vá `"Nô Bộc"` ở `vu-tru/luc` (`#1926`); đón `#1936` Phòng Tự Soi cục bộ |

## ⚡ Hiệu Năng & Hạ Tầng (Thử Tải Sống `10x`)

- `GET /api/tu-vi/luu-nguyet?year_start=2027&year_end=2027`: `10/10` mã `200`, **`p50 = 340 ms`, `p95 = 389 ms` (`< 500 ms`)**.
- `GET .../trach-nhat-xong-dat-tet-2027/export-pdf`: `10/10` mã `200`, `309 KB`, `p95 = 542 ms`.
- `GET /api/universe-now`: đơn lẻ `307 ms`; `10x` đồng thời `p95 = 1.529 ms` (điểm cần bộ đệm nhẹ sau).
- `ET._namespace_map`: sửa mất prefix SVG sau `import weasyprint` tại `#1926` (`test_w06_tnow_import.py:164`).

## 📚 Khóa Bản Quyền & Sách Cổ Công Cộng

- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa `403` fail-closed cho tới khi rõ bản quyền gốc; **`0` tệp non-PD trong `Dockerfile`**.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).
- Tiêu hóa cuốn chiếu PR sách cổ `PUBLIC-DOMAIN`: đã gộp `#1891` (`w199`); lô `#1939` (`w190..w203`, **18 cuốn**) đã kiểm toán nội bộ `ĐẠT 0/0/0/0`; tiếp tục gom lô `15–20` PR xanh CI mỗi nhịp.

## ⏭️ Đích Tiếp Theo (Thứ Tự Ưu Tiên)
1. Deploy **Wave 39** (`9a38e12e9`, run `53176554894`) → xác minh đóng `[376-SK-01]`, `[376-TV-CHUDE-01]`, `[373-MONO-01]`.
2. Gộp tuần tự các PR đã qua kiểm toán nội bộ + chờ CI xanh: `#1926`, `#1930`, `#1932` (`[377-TD-01]` P1), `#1937` (xóa cứng `2026`), `#1938` (`LuuNguyet2027Card`), `#1939` (18 sách cổ).
3. Gắn `LuuNguyet2027Card` vào dải Tết Đinh Mùi 2027 trên `TrangChu.vue` sau khi `#1932` & `#1938` gộp xong.
4. Gom lô tiếp `w173..w187` (15 PR / 30 cuốn) và `w158..w172` (15 PR / 30 cuốn) ngay khi kiểm toán xong.
