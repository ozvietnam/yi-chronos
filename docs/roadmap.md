# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `cd68e7465`) · **Live `https://kinhdich.online`:** **`65be296b5`** (`deploy.yml 52936608750`, `index-DFoqw4zR.js`, `index-D8JrPM86.css`) — **đã vá trọn `Ca 306–306b`** (`P1-02/03`, `P2-01..05`), chờ `oz-kiem-dinh` chốt đóng.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`cd68e7465`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF 6/6 (`PUBLIC-DOMAIN`)** | **`119` sách `content.md`** · **`82` PDF** trong `data/published` · **`62/62` PDF PD** nhúng tường minh zero-glob trong `Dockerfile` (`#901`, `#913`, `35` layer Stage 2) · Bát Tự `v14.0` (`#926`, `37` ch, `114` tr) · *Thôi Quan Thiên* (`#903`, `98.572 B`), *William James 1890* (`#900`, `298.911 B`) | Xử lý các PR Wave/PDF còn mở (`#941–#945` và các PR Wave 20–35 đang chặn P1); bỏ `Times-New-Roman` còn sót trong `publish_bat_tu_thuc_chung_pdf.py` | `#900`, `#901`, `#903`, `#906`, `#913`, `#926` |
| **2. Wiki Kim Cương & Chuyên khảo** | **Tử Vi:** `84` chuyên khảo đánh số · **Bát Tự:** `40` chuyên khảo đánh số (`#922`, `#932` đồng bộ `dot 37` + `30` lỗi ruff) · **Nhân Tướng:** `30` báo cáo đánh số · **Bàn duyệt Atoms:** mở mù `72.364/72.364` | Tách/vá lỗi P1 học thuật còn tồn ở Ch.33–36 nếu chưa đóng; kiểm toán `#944` (`v15.0`, `40` ch) | `#902`, `#904`, `#916`, `#922`, `#932`, `#939` |
| **3. Bảo mật Bản quyền & Live `kinhdich.online`** | **Live `65be296b5`:** `dev_leaks=0` (`#908`), `13/13` GET `/api/yi-publishing/*` → `401` (`#894`), `8/8` tuyến GPS/feedback/lục-hào → `401` (`#909`), `4/4` POST `require_caller` `GieoDuyenPanel` (`#933`) → `401` (`duyen`/`hop-hon` `422`), `--hanh-tho` paper `#7a4c0f` & `.hc-sel >= 120px` (`#925`), Kỳ Môn `.km-insight-num` & `.km-cell-num` `#fff` (`#928`) | Chờ `oz-kiem-dinh` tái kiểm live `65be296b5` đóng trọn `Ca 306–306b` (ma trận 144 ô + `Gieo Duyên` khách `0` lỗi console) | `index-DFoqw4zR.js`, `#894`, `#908`, `#909`, `#925`, `#928`, `#933` |
| **4. Kiểm định & Hạ tầng (`320` cổng)** | **`tests/gate_files.txt = 320`** · `test_dot_37` xanh trở lại sau `#932` (`5.000/5.000` kiểm đồng nhất) · `others.map(kemMui)` crash đã vá (`#908`) · `test_gps_storage.py` hết trùng ngày cả 365 ngày (`#909`) | Chạy lại kiểm sau khi `#944` / các PR Wave mới hoàn tất; cân nhắc gộp `PATH_NHUOC_THIEU_TRO` vào `ALL_PATHS` | `#908`, `#909`, `#912`, `#916`, `#922`, `#932` |

## 📚 Khoá bản quyền cứng

- Giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- Sách non-PD khóa cứng ở tầng API (`401/403`), **0** tệp non-PD trong `Dockerfile`.

## ✅ Chặng đã khép (`#894–#933` & Live `65be296b5`)
- [x] **Đạt đóng `Ca 304–304f`** (`index-4fJdZUh6.js`, `0 P0/P1/P2/P3`).
- [x] **Vá trọn `Ca 306–306b` trên live `65be296b5`:** `#894` (`P2-01`), `#908` (`P1-02`/`P2-02` + crash `others.map(kemMui)`), `#909` (`P1-03`), `#925` (`P2-03`), `#928` (`P2-04` + `.km-cell-num`), `#933` (`P2-05` đủ 4 nút `require_caller`).
- [x] **Docker & Học thuật Bát Tự / Cổ tịch:** `#900`, `#901`, `#903`, `#906`, `#912` (`+36.111` bộ Bát Tự `'Tỷ Kiên'`), `#913` (`62/62` PDF), `#916`, `#922` (`17.465+3.723` bộ ngũ hành), `#932` (`dot 37` + `30` ruff).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Nhận xác nhận đóng `Ca 306–306b` từ `oz-kiem-dinh` trên live `65be296b5` (`index-DFoqw4zR.js`).
2. Rà/vá P1 các PR Wave 20–35 đang chặn (`#779`, `#791`, `#792`, `#820`, `#828`, `#837`, `#846`, `#880`, `#889`, `#898`, `#914`, `#923`, `#930`, `#934`, `#942`).
3. Kiểm toán & dọn dẹp `#941`, `#943`, `#944` (`v15.0`), `#945` và rà soát `Times-New-Roman` trong `scripts/publish_bat_tu_thuc_chung_pdf.py:73`.
