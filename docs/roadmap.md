# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `578d725e5`) · **Live `https://kinhdich.online`:** `assets/index-zHVfRZYW.js` (`BatTuPanel-Bl4nl45Z.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`#1419` & `#1420` đã gộp; `ADR-0052–0055` đã hoàn tất Vòng 1→4 (`#1461`, `#1469`).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`578d725e5` / live `zHVfRZYW`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`247` sách `content.md`** · **`197` PDF** trong `data/published` · **`192` dòng `.pdf` trong `Dockerfile`** · Nhân Tướng nối **`132/132` ấn phẩm** (`191` PDF) | Duy trì kiểm PD sạch, tái dựng PDF khi đổi nguồn | `#1337`, `#1441`, `#1443`, `#1448` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0055`)** | **Live `zHVfRZYW`:** `battu-plain-vi-card`, `battu-holistic-imagery`, `battu-three-bridge` đã chạy sống · **Trên `main`:** `holistic_verifier v2` tổ hợp toàn cục (`#1461`), `plain_tiers.py` (`#1419`), `42` Định Lý Gốc (`#1455`), `YICHRONOS-343` (`#1471`) | Gộp `#1477` (Cặp Hình Tượng Kép 10/10 Cách cục phổ thông), xác nhận `battu-combo-checks` & `battu-cachcuc-dual` lên live | `#1371`, `#1374`, `#1383`, `#1391`, `#1419`, `#1436`, `#1444`, `#1456`, `#1461`, `#1477` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` giữ biên `HTTP 401` chủ đích (`ADR-0055`); `#1420` lược URN nội bộ 12 chuyên khảo `tu-vi-tet-*`; `0` còn chuỗi `43.046.721` trong mã nguồn | Chốt đóng `339`, `342`, `343` trên live sau rollout `578d725e5+` | `#1341`, `#1384`, `#1401`, `#1411`, `#1420`, `#1436`, `#1471` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`) · Toàn bộ PR Bát Tự (`#1363..#1469`) đạt `oz-pr-auditor ĐẠT` + CI xanh trên `head_sha` | Xác nhận `deploy.yml` (`53090351986`+) đưa `battu-combo-checks` ra CDN/web | `scripts/ci/gate.sh`, `#1416`, `#1444`, `#1469` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Vòng 1→4 Bát Tự Thực Chứng (`ADR-0052–0055`):** `#1371`, `#1374`, `#1383`, `#1388`, `#1391`, `#1398`, `#1409`, `#1416`, `#1426`, `#1432`, `#1436`, `#1444`, `#1456`, `#1461`, `#1469` (khóa `350` cổng CI).
- [x] **Liên môn & vệ sinh (`main`):** `#1419` (`plain_tiers.py`), `#1420` (lược URN), `#1448` (Nhân Tướng `132/132`), `#1455/#1458/#1465/#1468` (Tử Vi), `#1471` (`YICHRONOS-343`).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp `#1477` (Đợt 292 · Cặp Hình Tượng Kép Cách cục, đã `ĐẠT 0/0/0/0`) khi CI xanh.
2. Theo dõi rollout `578d725e5+` lên `https://kinhdich.online`, xác nhận `battu-combo-checks` & `battu-cachcuc-dual` sống thật.
3. Mời `oz-kiem-dinh` chốt đóng `339`, `342`, `343`, `#1373` (khi hồi `429`), `#1413` và `#1461`.
