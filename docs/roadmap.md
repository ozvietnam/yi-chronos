# 🗺️ Roadmap — YI-Chronos (Tổng 12 môn)

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-02 (`origin/main` @ `e8d186f85`) · **Live `https://kinhdich.online`:** **Wave 41** (`5847f3626`, `assets/index-D_WvkmCj.js`, `5/5` container healthy, `/api/health = 200`, Tổng Vận Đinh Mùi 2027 `10×` đồng thời `p50=63,8ms · max=467,6ms < 500ms`).

## 🎯 Bảng đích 4 trụ (`decisions/0052–0057`)

| Trụ đích | Trạng thái đo thật (`e8d186f85` / live `D_WvkmCj`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Kho sách PD (`645` bộ)** | **`645` thư mục `data/restored_books`** · **`305` PDF** · đã gộp `6/8` lô sách cổ (`#1939`, `#1957`, `#1986`, `#1968`, `#1974`, `#1981` — **`283` cuốn / đóng `147` PR lẻ**), chỉ còn **`32` PR lẻ** (`#1980` + `#1985`) | Gộp `#1980` (27 PR) & `#1985` (5 PR) về **`0` PR `w*-pd-*`** | `#1957`, `#1968`, `#1974`, `#1981`, `#1986` |
| **2. Trải nghiệm 3 tầng & Tết 2027** | **Tổng Vận Đinh Mùi 2027** (`#1960/#1965/#1969/#1975/#1987`) + **Lưu Nguyệt 2027** (`#1938/#1958/#1961/#1984`) live; mốc cứng `2026→2027` sạch (`stale2026Hits = []`); `0` `Barnum` trên 5/5 đầu Tầng 1 | Gộp `#2008` (vá `Ca 383`: checkbox toàn cục, Gia đạo `chia lấy dư`, `#112/#115`) | `#1937`, `#1954`, `#1959`, `#1963`, `#1987` |
| **3. Bảo mật, quyền riêng tư & PDF sạch** | `POST /api/nhan-tuong/phan-tich-anh` → **`410`**; **Phòng Tự Soi cục bộ 4 kênh** (`#1946/#1995/#2000`); **`[382-PDF-01]`** (`#1998`) đồng bộ & làm sạch `0/0` chuỗi cấm trên cả `5` tập biên khảo; `Yi Wiki` sạch (`490` ca, `work_id 13 → Xuân Cang`) | Đưa `#1998`, `#1999`, `#2008` lên Wave 42 & tái kiểm `Ca 384` | `#1953`, `#1988–#1991`, `#1998`, `#1999` |
| **4. Kiểm định & hạ tầng** | **`EXPECTED_FILES = 501`** (`tests/gate_files.txt`); `deploy.yml` nâng trần `25` phút (`#1997`); Đông y 5/5 hành & mốc Can Chi `Ất Hợi` (`2027-02-06 = Bính Thìn`) live | Giữ bất biến `_dep_require_ == 2` & `ĐẠT` + CI xanh trước mọi lần gộp | `#1970`, `#1972`, `#1997`, `scripts/ci/gate.sh` |

## 📚 Tổng quan 12 môn trên `kinhdich.online`

| Nhóm môn | Trạng thái nổi bật | Trọng tâm kế tiếp |
| :--- | :--- | :--- |
| **Tử Vi & Đẩu Quân** | `63` thẻ/cung, Đấu Quân giữ đúng năm âm lịch `2026 Bính Ngọ` trước Tết (`Cộng sự`, bỏ `Q3 p0148`, `#1989`), `LuuNienPanel` sạch (`#1999`), `444` PR nghiên cứu (`#1992`) | Dọn dần nhãn `no_boc` ở chart gốc nếu có |
| **Bát Tự (Tứ Trụ)** | `63` Định Lý Gốc (`#1940`), cặp hình tượng kép live (`#1921`), `allowlist birth_mien` đồng bộ ADR-0040 (`#1999`) | Duy trì `0` rò thuật ngữ Tầng 1 |
| **Kỳ Môn Độn Giáp** | Khôi phục `7/7` `Đọc đồng dạng` (`goc_nhin`), Việt hóa `Cấu trúc bàn`, bỏ note `wiki backlog` & `5,93×` (`#1990`) | Hậu kiểm sống `Ca 384` |
| **Hà Lạc & Hoàng Cực** | `384/384` lời hào PD (`#1941`), sàn `2027` (`#1959`), bỏ note `kiểm 10/10` & thống nhất `thế quẻ` (`#1999`) | Hậu kiểm sống `Ca 384` |
| **Mai Hoa, Lục Hào, Liên Hoa** | Mai Hoa `12` canh giờ (`#1934/#1948`), Liên Hoa × Bát Tự (`#1935`), checkbox chuẩn `:where()` (`#2008`) | Theo dõi dọn `mod 8/6` ở `maiHoaTime.js` |
| **Đông Y & Gia Đạo** | Đủ `5/5` hành, sửa lệch `21` ngày Can Chi (`2026-01-01 = Ất Hợi`, `#1970/#1972`); `FamilySystemPanel` Việt hóa `chia lấy dư` (`#2008`) | Hậu kiểm sống `Ca 384` |
| **Gieo Duyên & Nhân Tướng** | `.gd-other-row` hết bóp `22px` trên `1440px`/`360px` & chuẩn NFD giới tính (`#1988`); Nhân Tướng cục bộ `4` kênh (`#1953/#2000`) | Hậu kiểm DOM `360px` |
| **Phong Thủy, Thiết Bản, Thần Số** | Sàn `2027` (`#1959/#1963`), Tết `2027 .ics` bỏ cứng `2026-12-31` (`#1954`), `Thần Số` sạch số chủ `11/22/33` | Xử lý nốt `[371-TB-01]` khi rà `Thiết Bản` |
| **Thư viện PD & Yi Wiki** | `645` bộ sách cổ PD, `5` ấn phẩm biên khảo sạch `0/0` (`#1998`), `Yi Wiki` khử trùng `×12` & sạch `authors`/`works` (`#1991`) | Gộp `#1980` + `#1985` khép `178` PR lẻ |

## 🔒 Khóa bản quyền cứng

- Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*, giữ khóa `thiet-ban-than-so` (`403`), chặn `ha-lac-xuan-cang` trong `engine/yi_wiki/store.py` (`#1085`). *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`).

## 🟢 0 mục chờ CEO · ⏭️ Việc tiếp theo
1. Theo dõi **`GHCR Wave 42`** (chứa `#1998`, `#1999`, `#2000`, `#1974`) → deploy & tái kiểm `Ca 384`.
2. Gộp **`#2008`** (`ĐẠT 0/0/0/4`) khi CI xanh và **`#1980` + `#1985`** (sau rebase lên `501+`) để khép trọn `0` PR `w*-pd-*`.
