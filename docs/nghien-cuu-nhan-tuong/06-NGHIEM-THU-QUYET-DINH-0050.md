# 06 — Nghiệm thu Thực hiện Hiến chương `decisions/0050` (Viện Nhân Tướng Thực Chứng)

> **Cập nhật:** 30/12/2026 · **Phạm vi:** Viện Nhân Tướng Thực Chứng (`yi-nhan-tuong`)
> **Tuân thủ:** `decisions/0049` (bản quyền công cộng 100%, khóa cứng sách hiện đại), `decisions/0050` (Thư viện web + PDF + 12 tầng + đối thoại ngang 3 hồ sơ ẩn danh).

## 1. Các đợt PR đã hợp nhất vào `main`

| PR | Commit `main` | Kết quả cốt lõi |
|---|---|---|
| `#268` | `9a01c4580` | Mở **kệ chính thứ 8 `Nhân Tướng Học`** trên Thư viện phục chế; thêm Book #3 (*Thần Tướng Thiết Quan Đao & Hứa Phụ Tướng Pháp*, HTTP 200 Chinese Wikisource); cổng **`GET /api/library/restored-books/{book_id}/export-pdf`** khóa cứng `403` cho sách ngoài phạm vi công cộng; vá P1 ReDoS (`6,048 s → 0,95 ms` Python, `1,092 s → 0,34 ms` JS) & `Mapping`; hạ `Barnum Jaccard` trên Trang Hội Tụ **`1.0000 → 0.3176`**. |
| `#269` | `4fed0bf5c` | Dọn sạch mã máy trên 3/3 sách công cộng kệ Nhân Tướng Học; gỡ `ADR-0002` & `Iron Rule` khỏi `PARADIGM_GUARD` của Trang Hội Tụ; giữ `nhan_tuong_hoc` **tự nguyện (`opt_in_required`)** khi chưa nhập hồ sơ. |
| `#275` | `5bbc81485` | Đăng ký `GET /api/library/restored-books/{book_id}/export-pdf` vào `tests/api_route_inventory.txt`, vá duy nhất `1/4.401` ca đỏ trên CI `main`. |
| `#277` | `898c44d87` | Thêm **Book #4 cổ bản trước năm 1912** (*Ma Y Thần Tướng · Thần Tướng Toàn Biên · Thái Thanh Thần Giám*, kèm liên kết lưu trữ công cộng Wikimedia Commons `HTTP 200` của *Thần Tướng Thủy Kính Tập* — Thư viện Quốc gia Trung Quốc); loại trừ hoàn toàn bài tựa/diễn giải hiện đại; mở rộng gói 12 tầng `12 → 17` chuyên khảo & thẻ (`diamond=234/234`, `cards=271`, `nhan_tuong_hoc=34`, 5/5 PDF chuyên khảo mới `%PDF-`). |
| `#279` | `5657a3f50` | Dọn sạch 37/37 mã máy ở các trường chính gói 12 tầng; thêm Chương 7 (*Ma Y — Khí sắc theo 24 tiết khí*) & Chương 8 (*Thái Thanh Thần Giám — Khí hòa thần định*); nâng Book #4 lên `11.824` ký tự, gói `17 → 19` (`diamond=236/236`, `cards=273`, `nhan_tuong_hoc=36`); đóng trọn 3 P2 của `#277`. |
| `#280` | `9d2e54311` | Dọn đệ quy 44/44 mã máy ở trường phụ `pack_nhan_tuong_hoc.json` và khóa chặt hồi quy bằng kiểm thử `_walk_prose`. |
| `#282` | `9d690e971` | Dọn nốt 75 chuỗi ở `diamond_tnow_nhan_tuong_hoc.json` + `pack_hien_truong_tnow.json` (`36/36` chuyên khảo `nhan_tuong_hoc` còn `0` rò mã máy); thêm `ctx.resume()` cho iOS Safari và `index_12_tang.json` đủ `4/4` sách PD. |

## 2. Số đo nghiệm thu cuối (tái kiểm cục bộ)
- **Thư viện web (`Nhân Tướng Học`):** **`4/4` bộ sách cổ công cộng** có nhãn *"Tư liệu công cộng"*, bảng từ điển 4 cột Markdown thoát XSS, tải PDF A5 thật (`%PDF-`); **`ly-thuyet-tuong-so-hoang-tuan`** (sách hiện đại) và 3 sách EN ngoài môn bị khóa cứng **`403`**.
- **Tháp 12 Tầng:** `packs=15 | diamond=236/236 | cards=273 | schools=12/12 | nhan_tuong_hoc=36` (tất cả đạt chuẩn Kim Cương, `0` rò mã máy ở cả trường chính lẫn trường phụ sau đợt dọn đệ quy).
- **Đối thoại ngang `decisions/0050` §2 (3 hồ sơ ẩn danh qua `/api/cross-paradigm/trang-hoi-tu`):**
  - Tốc độ: **`110.7 ms / 18.4 ms / 18.1 ms`** (đạt `< 500 ms`).
  - Lặp văn mẫu Nhân Tướng (`Jaccard`): **`0.1739 / 0.1795 / 0.3176`** (tối đa **`0.3176 < 0.45`**).
  - Rò mã máy Nhân Tướng: **`0/3`**.
  - Đã gửi phiếu phản biện ngang tới **`yi-bat-tu`** (`bg-mya85f64-xyei` — đã sửa trên PR `#273`) và **`yi-tu-vi`** (`bg-mya85f7o-we65`, trả lời `bg-mya8egz5-os7g`).

## 3. Hạng mục chờ hạ tầng (minh bạch)
- **Triển khai máy chủ thật (`kinhdich.online`):** Kiểm trực tiếp `https://kinhdich.online/api/library/restored-books/list` ngày `30/12/2026` vẫn trả `48` sách (ảnh cũ trước `#268/#269/#277/#279`). Theo `ADR-0026`, cần máy có khóa SSH kéo ảnh mới từ GHCR và chạy `deploy/remote_deploy.sh` + `deploy/verify_health.sh` rồi chạy lại `Ca 301 V2` (`144` trạng thái Playwright).
