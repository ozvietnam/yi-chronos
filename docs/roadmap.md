# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `299a55e3a`) · **Live `https://kinhdich.online`:** **`d9b58bc66`** (`assets/index-DXqA77DL.js`, 5/5 dịch vụ khỏe, warm cache `200`). **Đã đóng trọn `Ca 306–338` + `#1341` (DST)** · **Đã live `#1349/#1358/#1362/#1364/#1369/#1373/#1375/#1379`** (`340`, `341A`, `341B`, `decisions/0052` Trang Hội Tụ & 12 Cung Tử Vi) · **Đã gộp sau `d9b58bc66`:** `#1372`, `#1378`, `#1384`, `#1386`, `#1390`, `#1392`, `#1393`, `#1395`, `#1396`.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`299a55e3a` / live `DXqA77DL`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`223` sách `content.md`** · **`173` PDF** trong `data/published` · **`167` PDF PD** nhúng tường minh zero-glob trong `Dockerfile` · Nhân Tướng nối trọn **`108/108` ấn phẩm** (cặp `#51–#54`, trọn `20/20` Luận Ngữ) | Đóng 2 sót P2 `YICHRONOS-339` (`#1401`) | `#1337`, `#1393`, `#1401` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0054`)** | **Đã live `DXqA77DL`:** `Trang Hội Tụ` (`#1375`) & `MuoiHaiCung`/`Luan12Cung` (`#1373`) mở sẵn Tầng 1 đời thường (`0` Hán–Việt nghề, `0` câu nhắc máy chủ) · **Trên `main`:** `Hình ảnh dễ liên tưởng` kép (`#1392`, `#1395`), `ThuocTuSoi4NacCard` (`#1390`), `DinhLyGocPanel` (`#1378`), đối chiếu 15s (`#1372`), sạch micro-leak 12 tầng Nhân Tướng (`#1396`) | Gộp `#1406` (nối `15s` + Kỳ Môn/Hà Lạc vào UI Tầng 1), triển khai wave 2 & nghiệm thu cổng `cong_0052_pho_thong` | `#1372`, `#1373`, `#1375`, `#1378`, `#1390`, `#1392`, `#1395`, `#1396` |
| **3. Bảo mật, API & Dọn rò rỉ** | **Đã đóng `PR #1341` (DST `exact_match=true`)** · **Đã live `DXqA77DL`:** `340` (`#1349/#1358`), `341A` (`#1362`), `341B` Thần Số sạch (`#1364`), `do_nam_svg` & `_normalizeGender` (`#1369/#1379`) · **Trên `main`:** `342` (`#1384`: gỡ `Tân Biên`/`Lê Văn Sửu`/`YI-CHRONOS`, sạch `cung_reading`, `503` `phe_menh`) | Gộp `#1401` (`urn:yi:repo:` + 2 chuyên khảo snake_case) & dựng PDF `luc-hao-mai-hoa-lien-hoa` khi có `fpdf2` | `#1341`, `#1349`, `#1358`, `#1362`, `#1364`, `#1369`, `#1379`, `#1384`, `#1401` |
| **4. Kiểm định & Hạ tầng (`341` cổng)** | **`tests/gate_files.txt = 341`** (`EXPECTED_FILES=341`) · Toàn bộ PR gộp qua `oz-pr-auditor ĐẠT` (`0` P0/P1) + CI xanh trên `head_sha` | Tái kiểm `YICHRONOS-339..342` & `0052–0054` trên bản live kế tiếp | `#1337`, `scripts/ci/gate.sh` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Nghiệm thu đóng `YICHRONOS-338` (`BRbHDb5J`) & `PR #1341` DST (`2edda608b`).**
- [x] **Đã live `d9b58bc66` (`assets/index-DXqA77DL.js`):** `#1349/#1358` (`340`), `#1362` (`341A`), `#1364` (`341B`), `#1369/#1379` (`HoangCucPanel`), `#1373` (`12 Cung` 3 Tầng), `#1375` (`TrangHoiTu` 3 Tầng `0052`).
- [x] **Đã gộp `main` (`299a55e3a`), chờ đợt triển khai kế:** `#1372`, `#1378`, `#1384` (`342`), `#1386`, `#1390`, `#1392` (`0054`), `#1393` (`108/108` Nhân Tướng), `#1395`, `#1396`.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp `#1401` (2 sót P2 `YICHRONOS-339`, đã `ĐẠT`) & `#1406` (nối Nhân Tướng 15s + Kỳ Môn/Hà Lạc & vá P2 `#1392`) khi CI xanh.
2. Triển khai bản dựng Docker `main` mới nhất (gồm `#1384–#1406`) lên `https://kinhdich.online`, đo sống & mời `oz-kiem-dinh` chốt đóng `339–342` và `cong_0052_pho_thong`.
3. Chạy vòng tái tạo/đối chiếu lưu đệm Vòng 4 (`decisions/0053`) và bổ sung `"when_ast"` vào `_SKIP_CLEAN_KEYS` sau khi `#1401` gộp.
