# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-30 · **Chủ đạo:** `decisions/0050` (Bảng Đích 4 Cột) · **Tàu Gộp Mode A:** `allow_auto_merge=true`, `ci.yml` đã bỏ chạy trùng `push`/`PR` (`#251`).

## 🎯 Bảng Đích Sứ Mệnh 4 Cột (`decisions/0050`)

| Cột đích | Trạng thái hiện tại (2026-12-30) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF 6/6 (`PUBLIC-DOMAIN`)** | **10 bộ/cuốn 6/6** trong `PUBLISHING-LEDGER.md` + 3 sách PD kệ Nhân Tướng (`#268`) | Đưa nốt các cuốn PD dưới bảng lên 6/6 PDF & Thư viện web (`#272` Balliett 16tr A5, *Đạo Tạng*) | `docs/PUBLISHING-LEDGER.md`, `data/restored_books/` |
| **2. Wiki Kim Cương & Tự điển** | **229/229** chuyên khảo · **266/266** thẻ (`#265`) · **1.509** chữ đơn Lục Thư (`#263`) | Phủ sạch `snake_case` còn lại ở `discourse_claims`, mở rộng kiểm chứng `SPRT` (`#258`) | `#240`, `#244`, `#253`, `#263`, `#265`, `#266` |
| **3. Live `kinhdich.online`** | **Trang Hội Tụ ĐÃ BẬT (`=1`)** (`#225`, `Ca 300 V2 GATE_PASSED`) · Đã gộp trọn Đón Tết & **Ca 301** (`#233–#269`) | Kéo GHCR `52770323749` (`4fed0bf5`) lên VPS, kiểm `HTTP 200` + trình duyệt thật | `/health=200`, `/trang-hoi-tu=422`, `/ung-nghiem=401` |
| **4. Kiểm định & Hạ tầng GPU `0đ`** | **`Ca 300 V2`: ĐẠT** · **`Ca 301`: đã vá** `#248–#253` · `translate_all_books_gpu.py` hỗ trợ `OLLAMA_HOST` (`#251`) | Nghiệm thu **`Ca 301 V2`** về `0 P0/P1` với `oz-kiem-dinh`; đăng ký `yi-pd-19-dich-16g` | `decisions/0050`, `#249`, `#250`, `#251`, `#253` |

## 📚 Ma trận `PUBLIC-DOMAIN` đi hết `6/6` PDF (nhóm chính)

- **Đã `6/6` Published (10 mục trên sổ xuất bản):** `Q3` (613tr), `MH-Q1Q2` (278tr), `MH-BỘ` (560tr), `TV-Q1` (35tr), `TV-Q2` (116tr), `TV-Q3` (135tr), `TV-Q4` (91tr), `TV-BỘ` (395tr), `TV-FULL` (346tr nguồn), `TS-CHEIRO` core v0.2 *(lưu ý `#272` tạm khóa bản OCR 1959)*.
- **Đã có `content.md` / đang xuất PDF (`#268`, `#272`):** `balliett-philosophy-of-numbers` (PR `#272`, 16tr A5), `nhan-tuong-tay-phuong-cheiro-galton`, `nhan-tuong-than-tuong-thiet-quan-dao-hua-phu`, `dao-tang-tu-vi-dau-so`, `boc-phe-chinh-tong`, `tang-san-boc-dich`, `trich-thien-tuy-binh-chu-nham-thiet-tieu`, `thien-nhan-hoc-co-dai-trich-thien-tuy`, `khong-minh-than-toan-384-que`, `hoang-lich`, `tu-vi-dau-so-toan-thu-viet`.
- **Chưa có `content.md` (chờ lô GPU `0đ` `OLLAMA_HOST`):** `hoang-cuc-kinh-the-thuong`, `thiet-ban-than-so` *(đã dịch `11.238/11.238` dòng `tabular_verses` + `588/588` trang `doc_gg`!)*.
- **Khoá bản quyền cứng:** `96` sách hiện đại (`15 COPYRIGHTED_REVIEW` + `81 REVIEW_LICENSE`) & *Campbell 1931* (khóa tới `2027-01-01`).

## ✅ Các chặng đã gộp gần đây (`#219–#269`)
- [x] **Tách Quản trị & Bảo mật (`#219–#221`, `#250`):** `AdminWorkspace` riêng cho `owner`, khóa `34/34` API nội bộ (`401`/`403` trước `422` cho `concepts`/`run`).
- [x] **Trang Hội Tụ & `Ca 300 V2` (`#225`, `#228`):** `30/30 PASS`, `690 cross_user_denied`, **`GATE_PASSED`**, đã bật `YI_TRANG_HOI_TU_API_ENABLED=1` sống.
- [x] **Chiến dịch Đón Tết 2027 & `Ca 301` (`#233–#269`):** menu 2 cột desktop (`#249`), dọn tím AI + tương phản AA cả 3 cảnh (`#241`, `#243`, `#248`, `#250`, `#251`), mobile `>= 120px` (`#249`, `#251`), Hạc Thần `60/60` (`#247`, `#260`), Xông Đất `3.600` (`#254`), `N=120` Lưu Niên (`#256`), Jaccard Thần Số (`#257`), `SPRT` (`#258`), `Mutual Info` (`#259`), Lục Thư `1.509` (`#263`), `base_rate 229/229` (`#265`), gỡ `snake_case` `#246` (`#253`, `#266`), kệ Nhân Tướng 3 sách PD (`#268`).
- [x] **Hạ tầng Tàu Gộp (`#251`):** `ci.yml` bỏ chạy trùng `push`/`PR` + `concurrency: cancel-in-progress: true`, `AGENTS.md` Mode A, `translate_all_books_gpu.py` gọi thẳng `OLLAMA_HOST`.

## 🟢 0 mục chờ CEO (`decisions/0049` — đã đóng băng vĩnh viễn)

## ⏭️ Việc tiếp theo
1. Đợi `deploy.yml` (`52770323749` / `52770893801`) dựng xong → pull lên `kinhdich.online` → kiểm trình duyệt thật (`1440×900` & `390×844`, 3 cảnh đọc) → gửi `oz-kiem-dinh` chạy **`Ca 301 V2`**.
2. Gộp `#271` (`api_route_inventory.txt`), `#272` (*Balliett* PDF), `#273` (`Peer Critique 0050`), `#267`/`#270` (sau khi gỡ conflict), rồi 1 PR nguyên tử cập nhật `tests/gate_files.txt` + `EXPECTED_FILES`.
3. Đồng bộ mã mới sang trạm GPU `.131` và đăng ký lô dịch `yi-pd-19-dich-16g` (`OLLAMA_HOST`).
