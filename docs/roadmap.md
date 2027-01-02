# 🗺️ Roadmap — YI-Chronos (Tổng 12 môn)

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-02 (`origin/main` @ `8690026b8`) · **Live `https://kinhdich.online`:** **Wave 51** (`bcb324387`, `assets/index-BeIZCLLL.js`, **`689` sách PD công khai**, `case-studies` `482/482` `0` trùng). **`origin/main`:** `EXPECTED_FILES = 539`, **`740` thư mục sách cổ PD** (`W205–W210`), `INVARIANT = 2`.

## 🎯 Bảng đích 4 trụ (`decisions/0052–0058`)

| Trụ đích | Trạng thái đo thật (`8690026b8` / live `BeIZCLLL`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Kho sách PD (`740` bộ)** | **`740` thư mục `data/restored_books`** · xong `8/8` lô cũ (`342` cuốn) + **`W205–W210`** (`#2036`, `#2042`, `#2051`, `#2057`, `#2062`, `#2082` — `36` cuốn bổ sung); live **Wave 51** **`689` sách PD công khai** | Đưa `W210` lên Wave 52+ (`LIVE_BOOKS=695`); giữ `0` rò non-PD | `#2036`, `#2042`, `#2051`, `#2057`, `#2062`, `#2082` |
| **2. Trải nghiệm 3 tầng & Tết 2027** | Đã gộp `5/5` PR `decisions/0058` (`#2064` Việt hóa Tổng Vận 2027, `#2065` PNG Hội Tụ, `#2068` OpenGraph/JSON-LD/`llms.txt`/`og-tet-2027.png`, `#2069` PNG Tết 2027, `#2081` benchmark `20x` + zero-downtime); `#2078` (`128` Định Lý Gốc), `#2084` (3 tầng Đại Lục Nhâm & Thái Ất) | Deploy **Wave 52+** & kiểm sống `og-tet-2027.png`, `llms.txt` | `#2064`, `#2065`, `#2068`, `#2069`, `#2078`, `#2081`, `#2084` |
| **3. Bảo mật, quyền riêng tư & PDF sạch** | `POST /api/nhan-tuong/phan-tich-anh` → **`410`**; Phòng Tự Soi cục bộ 4 kênh; **`#2063`** (`GIEO-DUYEN.pdf`), **`#2087`** (`cards/daily` + `401` Mai Hoa), **`#2090`** (`Hoàng Cực` phồn thể PD), **`#2095`** (`Vũ Trụ` phồn thể Tầng 1) | Theo dõi `GIEO-DUYEN.pdf` live Wave 52+; gộp `#2106/#2107` & xử lý `bao-menh-pdf` | `#2063`, `#2087`, `#2090`, `#2095`, `#2106`, `#2107` |
| **4. Kiểm định & hạ tầng** | **`EXPECTED_FILES = 539`** (`tests/gate_files.txt`), **`INVARIANT = 2`**; `case-studies` `482/482` `0` trùng (`#2059`); `11` PR đã `ĐẠT` audit chờ CI xanh | Chờ CI xanh & gộp `11` PR; tách PR sửa `test_mono_373_clean.py:66` (`#2031`) | `#2059`, `#2081`, `#2093–#2107`, `scripts/ci/gate.sh` |

## 📚 Tổng quan 12 môn trên `kinhdich.online`

| Nhóm môn | Trạng thái nổi bật | Trọng tâm kế tiếp |
| :--- | :--- | :--- |
| **Tử Vi & Đẩu Quân** | `63` thẻ/cung, **`#2078`** mở rộng `63→128` Định Lý Gốc (`14/14` môn `>=8`), **`#2094`** thêm `year_note_vi` cho `POST /api/tu-vi/dau-quan` (`[384-2026-DQ-01]`) | Đóng Ca 394 `yi-tu-vi` (`24/63` thiếu `mon`); tách PR vá `test_mono_373_clean.py:66` |
| **Bát Tự (Tứ Trụ)** | `53` thẻ AST PD (`#2076`), nhãn nguồn chuẩn `Ca 387` (`#2061`), sạch thuật ngữ Tầng 1 cơ sở | Đóng Ca 394 `yi-bat-tu` (`luan-giai` T1 + `bao-menh-pdf` `0.4146`) |
| **Kỳ Môn, Đại Lục Nhâm & Thái Ất** | Đủ đọc 3 tầng 2027 (`#2077`, `#2070`, `#2072`); **`#2084`** hiển thị 3 tầng Đại Lục Nhâm & Thái Ất (`0058`) | Deploy Wave 52+ & hậu kiểm sống |
| **Hà Lạc & Hoàng Cực** | `384/384` lời hào PD, sàn `2027`; **`#2090`** chuyển chữ Hán giản thể → phồn thể & nguồn PD (`[385-HC-GIANTHE-01]`) | Chờ CI `#2100` (`ha-lac` Jaccard4 `< 0.35`) |
| **Mai Hoa, Lục Hào, Liên Hoa** | Mai Hoa `12` canh giờ & Liên Hoa × Bát Tự live; **`#2087`** xóa `**` ở `cards/daily` & chặn `401` khách trên Mai Hoa (`[392-KD-CARDS-01]`) | Chờ CI `#2101` (`than-so`, `lien-hoa` Jaccard4 `< 0.35`) |
| **Đông Y, Gia Đạo & Vũ Trụ** | Đủ `5/5` hành Đông Y, `FamilySystemPanel` sạch; **`#2095`** chuyển Hán giản thể → phồn thể & rà nhãn Tầng 1 (`[393-VU-TRU-01]`) | Duy trì `0` chữ Hán giản thể / `0` rò Tầng 1 |
| **Gieo Duyên & Nhân Tướng** | **`#2063`** làm sạch nguồn non-PD trên `/GIEO-DUYEN.pdf`; Phòng Tự Soi cục bộ `4` kênh (`#2066/#2067/#2071/#2073/#2074/#2083`) | Theo dõi Wave 52+ `GIEO-DUYEN.pdf`; chờ CI `#2093` |
| **Phong Thủy, Thiết Bản, Thần Số** | Sàn `2027`, Tết `2027`, `Thần Số` sạch số chủ `11/22/33`, `36` thẻ AST Trạch Nhật (`#2075/#2088`) | Chờ CI `#2096` (`thiet-ban` `vi:null`) & PR Thần Số PDF Jaccard |
| **Thư viện PD & Yi Wiki** | **`740` thư mục sách cổ PD** (`W205–W210`), Wave 51 live **`689` sách**, `case-studies` `482/482` `0` trùng (`#2059`) | Đưa `W210` lên Wave 52+ (`LIVE_BOOKS=695`); chờ CI `#2097/#2098/#2104/#2105/#2107` |

## 🔒 Khóa bản quyền cứng

- Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*, giữ khóa `thiet-ban-than-so` (`403`), chặn `ha-lac-xuan-cang` trong `engine/yi_wiki/store.py` (`#1085`). *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`).

## 🟢 0 mục chờ CEO · ⏭️ Việc tiếp theo
1. Theo dõi CI xanh & gộp **11 PR đã `ĐẠT` audit**: `#2093`, `#2096`, `#2097`, `#2098`, `#2100`, `#2101`, `#2102`, `#2104`, `#2105` V2, `#2106`, `#2107`.
2. Theo dõi **Wave 52+** deploy (`LIVE_BOOKS=695`, `GIEO-DUYEN.pdf`, `og-tet-2027.png`, `llms.txt`).
3. Phối hợp đội bạn đóng các mục **Ca 394**: `yi-tu-vi` (`24/63` thiếu `mon`), `yi-bat-tu` (`luan-giai` T1 + `bao-menh-pdf` `0.4146`), PR Thần Số PDF Jaccard.
4. Tách PR sửa assertion cũ `tests/test_mono_373_clean.py:66` (`ở` → `sau hiệu chỉnh đa kiểm định`, lệch từ `#2031`).
