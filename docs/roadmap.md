# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-02 (`origin/main` @ `9e94d9adf`) · **Live `https://kinhdich.online`:** `assets/index-D3XtwaCv.js` (`BatTuPanel-JBfWd3AX.js`, `wp-plain-dual-box=1`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401`). **`main` đạt `419` PR (PR tài liệu này chốt `420` PR, `61/61` liên tiếp `ĐẠT 0/0/0` + CI xanh).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`9e94d9adf` / live `D3XtwaCv`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`377` sách `content.md`** · **`305` PDF** trong `data/published` · **`300` dòng `.pdf` trong `Dockerfile`** | Giữ sạch bản quyền, `0` nguồn non-PD | `#1749`, `#1862`, `#1941` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0057`)** | `445` mục chuẩn + **`63` Định Lý Gốc (`#1940`)** + **`wp-plain-dual-box` LIVE (`#1921`)** + **Hà Lạc `384/384` lời hào PD (`#1941`)** + **Tổng Vận 2027 (`#1947`)** | Chốt `#1970` (đủ `5/5` hành Đông y & Jaccard `< 0.45`) | `#1921`, `#1940`, `#1941`, `#1947`, `#1970` |
| **3. Bảo mật, API & Múi giờ Quốc tế** | `holistic` `HTTP 401`; **Đại Vận đúng múi giờ người xem (`#1922`)**; bảo toàn `Etc/GMT-8` `ADR-0040` (`#1947`); `0` vết `43.046.721` | Duy trì `0` rò PII / traceback | `#1862`, `#1870`, `#1922`, `#1947` |
| **4. Kiểm định & Hạ tầng (`361` cổng)** | **`tests/gate_files.txt = 361`** · **`419`→`420` PR luồng `yi-bat-tu`** (`61/61` liên tiếp `ĐẠT 0/0/0` + CI xanh) | Tiếp tục `ĐẠT 0/0/0` + CI xanh trước mọi lần gộp | `scripts/ci/gate.sh`, `#1914`–`#1948` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`); `#1941` chỉ dùng chữ Hán Chu Dịch cổ + Ngô Tất Tố (1893–1954).

## ✅ Chặng đã khép gần nhất
- [x] **Hoàn tất trọn bộ `decisions/0057`:** `#1934` & `#1948` (Mai Hoa 12 canh giờ), `#1935` (Liên Hoa × Bát Tự), `#1940` (`63` Định Lý Gốc trên `BatTuPanel`), `#1941` (Hà Lạc `384/384` PD), `#1947` (`Tổng Vận Đinh Mùi 2027`).
- [x] **Mốc `410`→`419` PR:** `#1914`, `#1921`, `#1922`, `#1934`, `#1935`, `#1940`, `#1941`, `#1943`, `#1947`, `#1948` (`61/61` liên tiếp `ĐẠT 0/0/0`).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Kiểm toán & gộp **`#1970`** (đóng `2` lỗi `P1` Ca 379 Đông y `12` tháng & lịch tuần).
2. Xác minh sống `battu-dinh-ly-goc` (`#1940`) và `#1970` trên `https://kinhdich.online`.
