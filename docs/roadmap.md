# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `9f72e8472`) · **Live `https://kinhdich.online`:** `assets/index-D5wlZpe0.js` (`BatTuPanel-BQLW4D7p.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`22/25` điểm kiểm sống (Tuế–Vận đã lên; `#1631`, `#1643` chờ `deploy.yml` → `25/25`); `main` đạt `342` PR & `445` mục chuẩn.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`9f72e8472` / live `D5wlZpe0`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`289` sách `content.md`** · **`239` PDF** trong `data/published` · **`234` dòng `.pdf` trong `Dockerfile`** | Duy trì kiểm PD sạch, tái dựng PDF khi đổi nguồn | `#1448`, `#1464`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** (`435` Python / `16` bảng + `10` JS Cách cục) · **`4/5` phép cân bằng Dụng Thần** đã nối (`#1633`, `#1634`, `#1640`, `#1641`) | Nối `compatibility.py`; xác minh sống **`25/25`** | `#1640`, `#1641`, `#1643` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` giữ `HTTP 401` (`ADR-0055`, **`11` khóa cộng thêm**); rào phi y khoa `benh_thuoc`; `0` vết `43.046.721` | Đóng 3 P3 nhỏ (`#1633`, `#1634`, `#1643`) | `#1633`, `#1634`, `#1643` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`) · **`342` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Duy trì `ĐẠT 0/0/0` trước khi gộp | `scripts/ci/gate.sh`, `#1640`–`#1643` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `342` PR luồng `yi-bat-tu`:** gộp **`#1640`**, **`#1641`**, **`#1642`**, **`#1643`** (phủ **`4/5` phép cân bằng Dụng Thần**, hiện `battu-dungthan-method-plain`, xác nhận sống **`22/25`** trên `index-D5wlZpe0.js`).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Đóng 3 P3 nhỏ (`#1633`, `#1634`, `#1643`) và nối cặp hình tượng kép vào `compatibility.py`.
2. Xác minh sống **`25/25`** khi `deploy.yml` hoàn tất.
