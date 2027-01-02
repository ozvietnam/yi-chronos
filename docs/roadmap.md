# 🗺️ Roadmap — YI-Chronos (Tổng 12 môn)

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-02 (`origin/main` @ `3ac1ba395`) · **Live `https://kinhdich.online`:** **Wave 47** (`750cba0d0`, `assets/index-BKqI4qr4.js`, `5/5` container healthy, `/api/health = 200`; `Ca 389` đóng `[385-LN12-PD-01]`, `[385-HC-2026-01]`, Mobile `?birth=` `24/24`). **Wave 46** (`853583e81`, `index-BV6Zh5aE.js`): live `671` sách, vá trọn Ca 385B (`#2037`).

## 🎯 Bảng đích 4 trụ (`decisions/0052–0057`)

| Trụ đích | Trạng thái đo thật (`3ac1ba395` / live `BKqI4qr4`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Kho sách PD (`728` bộ)** | **`728` thư mục `data/restored_books`** · đã về đích **`8/8` lô cũ** (`342` cuốn / đóng `179` PR lẻ) + **`W205–W208`** (`#2036`, `#2042`, `#2051`, `#2057` — **`24` cuốn bổ sung sau `8/8`**), **`0` PR `w*-pd-*`** | Đưa `W207–W208` lên Wave 48; theo dõi `W209` từ `oz-tech-radar` | `#1939`, `#1957`, `#1968`, `#1974`, `#1980`, `#1981`, `#1985`, `#1986`, `#2036`, `#2042`, `#2051`, `#2057` |
| **2. Trải nghiệm 3 tầng & Tết 2027** | **Wave 46** (`#2037` Ca 385B) & **Wave 47** (`Ca 389`: `[385-LN12-PD-01]`, `[385-HC-2026-01]`, Mobile `?birth=` `24/24`) đã **LIVE**; đã gộp chờ **Wave 48**: `#2045` (`LuuNguyet2027Card`), `#2048` (`[387-TV27-PD-01]` + `BARNUM`), `#2054` (`[387-TV27-HV-01]` dụng/hỉ/hỷ/kỵ thần + OpenAPI) | Deploy **Wave 48** & tái kiểm sống; giữ sạch `stale2026Hits = []` | `#2037`, `#2044`, `#2045`, `#2048`, `#2054` |
| **3. Bảo mật, quyền riêng tư & PDF sạch** | `POST /api/nhan-tuong/phan-tich-anh` → **`410`**; **Phòng Tự Soi cục bộ 4 kênh** (`#1946/#1995/#2000`); **`[382-PDF-01]`** (`#1998`) & **`[385-PDF-02]`** (`#2030`) live; đã gộp chờ **Wave 48**: `#2052` (`ha-lac/luan-giai*`), `#2056` (`ha-lac/cast`) | Đưa `#2052/#2056` lên Wave 48; giữ `0` rò nguồn công khai | `#1953`, `#1998`, `#2030`, `#2052`, `#2056` |
| **4. Kiểm định & hạ tầng** | **`EXPECTED_FILES = 537`** (`tests/gate_files.txt`); `deploy.yml` nâng trần `40` phút (`#2011`); Ca 389 ghi nhận `15s 502/404` khi deploy; **`#2059`** (`[381-YW-DATA-01]` `case-studies` `490→482`) đang chờ CI | Nghiên cứu zero-downtime Traefik drain; giữ `_dep_require_ == 2`, `ĐẠT` + CI xanh | `#1970`, `#1972`, `#2011`, `#2059`, `scripts/ci/gate.sh` |

## 📚 Tổng quan 12 môn trên `kinhdich.online`

| Nhóm môn | Trạng thái nổi bật | Trọng tâm kế tiếp |
| :--- | :--- | :--- |
| **Tử Vi & Đẩu Quân** | `63` thẻ/cung, Đẩu Quân đúng năm âm `2026 Bính Ngọ` (`#1989`), `LuuNienPanel` sạch (`#1999`), `444` PR (`#1992`); chờ Wave 48: `#2045` (`LuuNguyet2027Card`), `#2048` (`[387-TV27-PD-01]` + `BARNUM`), `#2054` (`[387-TV27-HV-01]` dụng/hỉ/hỷ/kỵ thần + OpenAPI) | Đưa `#2045/#2048/#2054` lên Wave 48; dọn dần `no_boc` ở chart gốc |
| **Bát Tự (Tứ Trụ)** | `63` Định Lý Gốc (`#1940`), cặp hình tượng kép live (`#1921`), `allowlist birth_mien` đồng bộ ADR-0040 (`#1999`) | Duy trì `0` rò thuật ngữ Tầng 1 |
| **Kỳ Môn Độn Giáp** | Khôi phục `7/7` `Đọc đồng dạng` (`goc_nhin`), Việt hóa `Cấu trúc bàn`, bỏ note `wiki backlog` & `5,93×` (`#1990`) | Hậu kiểm sống `Ca 384` |
| **Hà Lạc & Hoàng Cực** | `384/384` lời hào PD (`#1941`), sàn `2027` (`#1959`), Wave 47 đóng `[385-HC-2026-01]`; chờ Wave 48: `#2052` (`ha-lac/luan-giai*`), `#2056` (`ha-lac/cast`) | Deploy Wave 48 & tái kiểm sống |
| **Mai Hoa, Lục Hào, Liên Hoa** | Mai Hoa `12` canh giờ (`#1934/#1948`), Liên Hoa × Bát Tự (`#1935`), checkbox chuẩn `:where()` (`#2008`) | Theo dõi dọn `mod 8/6` ở `maiHoaTime.js` |
| **Đông Y & Gia Đạo** | Đủ `5/5` hành, sửa lệch `21` ngày Can Chi (`2026-01-01 = Ất Hợi`, `#1970/#1972`); `FamilySystemPanel` Việt hóa `chia lấy dư` (`#2008`) | Hậu kiểm sống `Ca 384` |
| **Gieo Duyên & Nhân Tướng** | `.gd-other-row` hết bóp `22px` trên `1440px`/`360px` & chuẩn NFD giới tính (`#1988`); Nhân Tướng cục bộ `4` kênh (`#1953/#2000`) | Hậu kiểm DOM `360px` |
| **Phong Thủy, Thiết Bản, Thần Số** | Sàn `2027` (`#1959/#1963`), Tết `2027 .ics` bỏ cứng `2026-12-31` (`#1954`), `Thần Số` sạch số chủ `11/22/33` | Xử lý nốt `[371-TB-01]` khi rà `Thiết Bản` |
| **Thư viện PD & Yi Wiki** | **`728` thư mục sách cổ PD** (`8/8` lô cũ + **`#2036` W205**, **`#2042` W206**, **`#2051` W207**, **`#2057` W208** — `24` cuốn bổ sung sau `8/8`, `0` PR `w*-pd-*`), Wave 46 live `671` sách, `5` ấn phẩm biên khảo sạch (`#1998`), `#2030` live, `Yi Wiki` sạch (`#1991`); **`#2059`** (`[381-YW-DATA-01]` `case-studies` `490→482`) chờ CI | Đưa `W207–W208` lên Wave 48; giữ `0` CJK / `0` rò biến |

## 🔒 Khóa bản quyền cứng

- Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*, giữ khóa `thiet-ban-than-so` (`403`), chặn `ha-lac-xuan-cang` trong `engine/yi_wiki/store.py` (`#1085`). *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`).

## 🟢 0 mục chờ CEO · ⏭️ Việc tiếp theo
1. Deploy **Wave 48** (`#2045`, `#2048`, `#2051` W207, `#2052`, `#2054`, `#2056`, `#2057` W208) & tái kiểm sống `kinhdich.online`.
2. Theo dõi CI xanh & gộp **`#2059`** (`[381-YW-DATA-01]` `case-studies` `490→482`).
3. Theo dõi **`W209`** từ `oz-tech-radar`; nghiên cứu **zero-downtime Traefik drain** (ghi nhận `15s 502/404` tại Ca 389).
