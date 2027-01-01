# 🗺️ Roadmap — YI-Chronos (Tổng 12 môn)

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-02 (`origin/main` @ `853583e81`) · **Live `https://kinhdich.online`:** **Wave 44** (`455b1db6e`, `assets/index-BnblVtsl.js`, `5/5` container healthy, `/api/health = 200`, Tổng Vận Đinh Mùi 2027 `10×` đồng thời `p50=63,8ms · max=467,6ms < 500ms`).

## 🎯 Bảng đích 4 trụ (`decisions/0052–0057`)

| Trụ đích | Trạng thái đo thật (`853583e81` / live `BnblVtsl`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Kho sách PD (`716` bộ)** | **`716` thư mục `data/restored_books`** · đã về đích **`8/8` lô sách cổ** (`#1939`, `#1957`, `#1986`, `#1968`, `#1974`, `#1981`, `#1985`, `#1980` + **`#2036` W205**, **`#2042` W206** — **`354` cuốn / đóng `179` PR lẻ**), **`0` PR `w*-pd-*`** | Duy trì khóa kiểm duyệt & bổ sung 12 môn sạch | `#1939`, `#1957`, `#1968`, `#1974`, `#1980`, `#1981`, `#1985`, `#1986` |
| **2. Trải nghiệm 3 tầng & Tết 2027** | **Tổng Vận Đinh Mùi 2027** + **Lưu Nguyệt 2027** (`#2017`) + `#2008` + `#2013` đã **LIVE Wave 44**; mốc cứng `2026→2027` sạch (`stale2026Hits = []`); `#2037` (Ca 385B) đã gộp | Đưa `#2031/#2032/#2034/#2036/#2037` lên Wave 45 | `#1987`, `#2008`, `#2013`, `#2017`, `#2037` |
| **3. Bảo mật, quyền riêng tư & PDF sạch** | `POST /api/nhan-tuong/phan-tich-anh` → **`410`**; **Phòng Tự Soi cục bộ 4 kênh** (`#1946/#1995/#2000`); **`[382-PDF-01]`** (`#1998`) live Wave 42; **`#2030` (`[385-PDF-02]`)** đã **LIVE Wave 44**; `#2031/#2032/#2034` đã gộp | Gộp `#2044` (385-LN12) & `#2045` | `#1953`, `#1988–#1991`, `#1998`, `#2030` |
| **4. Kiểm định & hạ tầng** | **`EXPECTED_FILES = 535`** (`tests/gate_files.txt`); `deploy.yml` nâng trần `40` phút (`#2011`); Đông y 5/5 hành & mốc Can Chi `Ất Hợi` (`2027-02-06 = Bính Thìn`) live | Giữ bất biến `_dep_require_ == 2` & `ĐẠT` + CI xanh trước mọi lần gộp | `#1970`, `#1972`, `#2011`, `scripts/ci/gate.sh` |

## 📚 Tổng quan 12 môn trên `kinhdich.online`

| Nhóm môn | Trạng thái nổi bật | Trọng tâm kế tiếp |
| :--- | :--- | :--- |
| **Tử Vi & Đẩu Quân** | `63` thẻ/cung, Đẩu Quân giữ đúng năm âm lịch `2026 Bính Ngọ` trước Tết (`Cộng sự`, bỏ `Q3 p0148`, `#1989`), `LuuNienPanel` sạch (`#1999`), `444` PR nghiên cứu (`#1992`) | Dọn dần nhãn `no_boc` ở chart gốc nếu có |
| **Bát Tự (Tứ Trụ)** | `63` Định Lý Gốc (`#1940`), cặp hình tượng kép live (`#1921`), `allowlist birth_mien` đồng bộ ADR-0040 (`#1999`) | Duy trì `0` rò thuật ngữ Tầng 1 |
| **Kỳ Môn Độn Giáp** | Khôi phục `7/7` `Đọc đồng dạng` (`goc_nhin`), Việt hóa `Cấu trúc bàn`, bỏ note `wiki backlog` & `5,93×` (`#1990`) | Hậu kiểm sống `Ca 384` |
| **Hà Lạc & Hoàng Cực** | `384/384` lời hào PD (`#1941`), sàn `2027` (`#1959`), bỏ note `kiểm 10/10` & thống nhất `thế quẻ` (`#1999`) | Hậu kiểm sống `Ca 384` |
| **Mai Hoa, Lục Hào, Liên Hoa** | Mai Hoa `12` canh giờ (`#1934/#1948`), Liên Hoa × Bát Tự (`#1935`), checkbox chuẩn `:where()` (`#2008`) | Theo dõi dọn `mod 8/6` ở `maiHoaTime.js` |
| **Đông Y & Gia Đạo** | Đủ `5/5` hành, sửa lệch `21` ngày Can Chi (`2026-01-01 = Ất Hợi`, `#1970/#1972`); `FamilySystemPanel` Việt hóa `chia lấy dư` (`#2008`) | Hậu kiểm sống `Ca 384` |
| **Gieo Duyên & Nhân Tướng** | `.gd-other-row` hết bóp `22px` trên `1440px`/`360px` & chuẩn NFD giới tính (`#1988`); Nhân Tướng cục bộ `4` kênh (`#1953/#2000`) | Hậu kiểm DOM `360px` |
| **Phong Thủy, Thiết Bản, Thần Số** | Sàn `2027` (`#1959/#1963`), Tết `2027 .ics` bỏ cứng `2026-12-31` (`#1954`), `Thần Số` sạch số chủ `11/22/33` | Xử lý nốt `[371-TB-01]` khi rà `Thiết Bản` |
| **Thư viện PD & Yi Wiki** | `716` thư mục sách cổ PD (`#2036` W205, **`#2042` W206) (`8/8` lô hoàn tất, `0` PR `w*-pd-*`), `5` ấn phẩm biên khảo sạch `0/0` (`#1998`), `#2030` live Wave 44, `#2031/#2032/#2034` đã gộp, `Yi Wiki` sạch (`#1991`) | Giữ kiểm duyệt `0` CJK / `0` rò biến |

## 🔒 Khóa bản quyền cứng

- Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*, giữ khóa `thiet-ban-than-so` (`403`), chặn `ha-lac-xuan-cang` trong `engine/yi_wiki/store.py` (`#1085`). *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`).

## 🟢 0 mục chờ CEO · ⏭️ Việc tiếp theo
1. Theo dõi **`GHCR Wave 45`** (`53210333730` @ `6f85e6981`+: `#2031/#2032/#2034/#2036` W205, **`#2042` W206) → deploy & tái kiểm `Ca 387`.
2. Gộp **`#2044`** (`[385-LN12]`, đã `ĐẠT`) & **`#2045`** (`LuuNguyet2027Card`) khi CI xanh; vá `[387-TV27-*]`.
