# 17 — Tổng kết nghiệm thu mốc 40 Pull Request Viện Nhân Tướng Thực Chứng (`decisions/0051`)

**Cập nhật:** 31/12/2026 · **Nền tảng đạo đức & bản quyền:** `decisions/0049` (chỉ cổ bản trước năm 1912) · `decisions/0051` (Chủ Sản Phẩm Viện Nhân Tướng Thực Chứng).

## 1. Bảng 11 Pull Request Đợt 36–46 (`#490 → #534`, nâng tổng cộng lên **40 PR** `decisions/0051`)

| Đợt | PR | Mã gộp | Nội dung | Trạng thái live `kinhdich.online` |
|---|---|---|---|---|
| 36 | `#490` | `84d77d9ff` | Dọn `(FACS trung tính)`, giải thích `FACS`, dịch Galton & `Núi / Móc / Xoáy`, khóa `new URL(s)`, test HTTP 500 danh mục. | **Live** (`NhanTuongPanel-DFFVfEmc.js`) |
| 37 | `#494` | `6f1002ba3` | `VoiceBreathGuide.vue` (tập thở 3 bước 4–4–6 trên RAM) + API `/sach-12-tang?scope=all` đủ 36 chuyên khảo. | **Live `390×844` ĐẠT** |
| 38 | `#501` | `c2ff25bcb` | Phân nhóm đủ 36/36 slug cổ tịch (`11/7/16/2`, `0 other`) + cập nhật báo cáo live `#458`–`#490`. | **Live `390×844` ĐẠT** |
| 39 | `#506` | `9591351ac` | Nối giao diện `/sach-12-tang?scope=all&limit=36`, nâng `@lru_cache(maxsize=4)`. | **Live `390×844` ĐẠT** |
| 40 | `#514` | `66541746a` | Dọn chữ `A/L/W` cuối cùng ở tiêu đề Galton (`Núi / Móc / Xoáy`) + khóa test toàn bộ 36/36. | **Live `390×844` ĐẠT (`0` `A/L/W`)** |
| 41 | `#519` | `3761a4577` | 3 thẻ so sánh **Tâm đạo · Trí đạo · Sinh đạo** (cổ học Cheiro vs giải phẫu Galton 1892 Ch. I) trong `CheiroPalmGuide.vue`. | Đã gộp — ảnh máy chủ `52845523923` đã dựng xong (`21:54Z`), chờ kéo container |
| 42 | `#522` | `ae89a604d` | `nhanTuongCalendar.js` (xuất lịch 7 ngày × 3 khung giờ chuẩn `.ics` RFC 5545 thuần RAM) + báo cáo đóng Ca 302. | Đã gộp — cùng lượt ảnh máy chủ trên |
| 43 | `#525` | `e2374d0b2` | `FourCycleKhiSac.vue` (4 chu kỳ động *Băng Giám ch.7* nguyên văn Hán cổ, `4→2` cột). | Đã gộp — cùng lượt ảnh máy chủ trên |
| 44 | `#526` | `a7ff732f0` | `MythCheckQuiz.vue` (tự kiểm nhanh 4 hiểu lầm thường gặp trong 30 giây, dẫn Galton/Ward/Băng Giám/Tuân Tử). | Đã gộp — cùng lượt ảnh máy chủ trên |
| 45 | `#528` | `ef508aff5` | Dọn 4 chỗ sót `FACS trung tính` & `A/L/W` tiếng Việt trong 2 tệp `index_12_tang.json` của sách phục chế. | Đã gộp — cùng lượt ảnh máy chủ trên |
| 46 | `#534` | `22d5a087e` | Tích hợp `FourCycleKhiSac`, `MythCheckQuiz`, nút `"Lưu lịch 7 ngày (.ics)"` và 2 sửa nhỏ của `#522` vào `NhanTuongPanel.vue` (**47/47** test JS). | Đã gộp — cùng lượt ảnh máy chủ trên |

*(29 PR trước `#294 → #479` được lưu vết đầy đủ tại các báo cáo `12`, `13`, `14`, `15`.)*

## 2. Bằng chứng nghiệm thu thực tế trên `https://kinhdich.online`
- **Ca 301 V7 (`@ b6b3e875`)** & **Ca 302 (`@ 95b514c1`, `#479`/`#490` 19/19)**: **ĐẠT ĐÓNG 100%**.
- **Desktop `1280×800` tải mới tinh** (đối chiếu ảnh bản cũ trên trình duyệt người dùng): **0** `t_now`, **0** `Iron Rule`, **0** `Zero-Storage`, **0** `card-nt-`, **0** `PII`, **0** `RAM`, **0** `DB`, **0** tràn ngang.
- **Điện thoại `390×844` tải mới tinh** (`NhanTuongPanel-DFFVfEmc.js`, `#494`/`#501`/`#506`/`#514`):
  - Đủ 5 nhãn lọc: **`Tất cả (36)`**, **`Băng Giám (11)`**, **`Ma Y · Thái Thanh (7)`**, **`Tâm Tướng · Tuân Tử (16)`**, **`Cheiro · Galton (2)`**.
  - Lọc `Tâm Tướng · Tuân Tử` → `16` thẻ; tìm `Galton` → `1` thẻ (`"3 họ vân tay Núi / Móc / Xoáy"`).
  - **36/36** liên kết nguồn bắt đầu bằng `https://`, **`0`** tràn ngang (`342 ≤ 390`), **`0`** rò mã máy (`A/L/W`, `ORD-`, `sha256=`, `t_now`, `Iron Rule`, `Zero-Storage`, `PII`, `FACS trung tính`).
- **Kho ấn phẩm & API sống:**
  - **4/4 PDF song ngữ A5:** **HTTP 200** (`168` trang, `4.274.918 B`, `fitz` quét toàn văn **`hits=0`**), hiện đủ **4/4** trong danh mục thư viện (`67` đầu sách).
  - **4/4 sơ đồ SVG (`/api/nhan-tuong/svg/*`):** **HTTP 200**, sạch mã máy và tím AI.
  - **24 tiết khí:** **HTTP 200** trên `/api/nhan-tuong/meta`, **`0`** rò mã máy.
  - **Đo giọng 5 giây trên trình duyệt:** **0** `MediaRecorder`, **0** `Blob`, **0** lưu trữ/gửi mạng.

## 3. Việc tiếp theo sau khi máy chủ kéo ảnh `52845523923`
1. Kiểm tra trực quan `390×844` live trên `kinhdich.online` cho 3 mục cuối vừa gộp (`#519` Tâm–Trí–Sinh, `#534` `FourCycleKhiSac`, `MythCheckQuiz`, nút `.ics`).
2. Bổ sung bài test bấm thử `.nt-download-ics-btn` với mock `URL.createObjectURL`/`revokeObjectURL` trong `NhanTuongPanel.test.js` (ghi chú P2 của `#534`).
