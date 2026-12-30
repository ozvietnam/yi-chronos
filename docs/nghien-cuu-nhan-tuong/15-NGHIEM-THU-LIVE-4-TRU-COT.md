# Tổng kết nghiệm thu live 4/4 trụ cột Nhân Tướng Học (Đợt 21–33)

**Cập nhật:** 31/12/2026 · **Nền pháp lý & đạo đức:** `decisions/0049` (chỉ cổ bản trước năm 1912) · `decisions/0051` (Chủ Sản Phẩm Viện Nhân Tướng Thực Chứng).

## 1. Bảng 13 Pull Request đã gộp (`#397 → #458`)

| Đợt | PR | Mã gộp | Trạng thái live `kinhdich.online` |
|---|---|---|---|
| 21 | `#397` | `e42827fb0` | Đã gộp — dọn 5 vết `.json`/`.py` & cờ `snake_case` trong gói `t_now`. |
| 22 | `#398` | `dccecc874` | **Live HTTP 200** — *Ma Y · Toàn Biên · Thái Thanh* `78` tr A5 (`1.479.917 B`), sửa gốc `<ol>`. |
| 23 | `#400` | `51f89865e` | **Live HTTP 200** — *Cheiro & Galton (1892)* `28` tr A5 (`256.365 B`). |
| 24 | `#403` | `30cc5745f` | **Live HTTP 200** — *Băng Giám · Tâm Tướng · Tuân Tử · Nhân Luân* `34` tr A5 (`1.455.065 B`). |
| 25 | `#404` | `23107862f` | **Live HTTP 200** — *Thiết Quan Đao & Hứa Phụ* `28` tr A5 (`1.083.571 B`). |
| 26 | `#406` | `7e42990bd` | **Live** — kệ PDF `2×2` song ngữ + kiểm thử tải lười `/api/nhan-tuong/meta`. |
| 27 | `#415` | `d8c1efa07` | Đã gộp — khóa hồi quy 4/4 ấn phẩm song ngữ (`168` tr, `12.459` dấu Việt) & báo cáo Đợt 21–26. |
| 28 | `#419` | `9bf9b4627` | **Live** — đo **Thanh (lực phát) & Âm (độ lắng)** *Băng Giám Ch. 6* trên RAM (`0` lưu âm). |
| 29 | `#426` | `0f5dc2742` | **Live `390×844` ĐẠT** — `FourLayerBalance` chữ HTML `~13px` sắc nét, `role="region"`. |
| 30 | `#431` | `c7d367a8c` | **Live `390×844` ĐẠT** — biểu đồ **Galton (1892) Bảng I** (`5.000` ngón, `30/30` ô gốc). |
| 31 | `#438` | `a47679a3f` | **Live `390×844` ĐẠT** — `CheiroPalmGuide` (7 dáng tay đồng bộ `hand_type` + phản biện Galton). |
| 32 | `#447` | `bbd10a867` | **Live** — nghiệm thu Đợt 27–31, đóng Ca 301 V7 (`144/144 UI`), kèm Thanh–Âm vào bản sao chép. |
| 33 | `#458` | `31c38b543` | **Live** (`NhanTuongPanel-DNhzMLkU.js`) — tách `nhanTuongShare.js` kèm liên kết `https://kinhdich.online`, gọn tab Tay Phải/Trái 1 dòng. |
| 34 | `#466` | `0f1d69599` | **Live `390×844` ĐẠT** — `"Triết lý (Philosophic)"` & `"Vuông vức (Square)"` sạch khoảng trắng. |
| 35 | `#479` | `4d423630e` | **Live `390×844` ĐẠT** — ngăn tra cứu 19 chuyên khảo tải lười, 19/19 link `https://`, lọc `Băng Giám (7)` & `"Galton"`. |
| 36 | `#490` | `84d77d9ff` | **Live** — dọn sạch `(FACS trung tính)`, giải thích `FACS`, dịch trích dẫn Galton & `Núi / Móc / Xoáy`, siết `new URL(s)`, thêm test HTTP 500. |
| 37 | `#494` | `6f1002ba3` | Đã gộp — bài tập thở 3 bước `4–4–6` (`VoiceBreathGuide.vue`) + API `?scope=all` đủ 36 chuyên khảo. |
| 38 | `#501` | `c2ff25bcb` | Đã gộp — phân nhóm đủ 36/36 slug cổ tịch (`11/7/16/2`, `0 other`). |
| 39 | `#506` | `9591351ac` | Đã gộp — nối giao diện `/sach-12-tang?scope=all&limit=36`, nâng `@lru_cache(maxsize=4)`. |

## 2. Xác nhận thực chứng toàn phần
- **Ca 301 V7 (`@ b6b3e875`):** **ĐẠT ĐÓNG 100%** (`144/144 UI`, `24/24` Desktop & Mobile, `clipboardLen: 1375`, `issues: []`).
- **Kiểm tra trực quan desktop `1280×800` & điện thoại `390×844` (chỉ đọc, 0 ảnh thật, 0 đăng nhập):**
  - Xác nhận lại trên `kinhdich.online` (`1280×800` tải mới tinh): phần đáy **0** `t_now`, **0** `Iron Rule`, **0** `Zero-Storage`, **0** `card-nt-`, **0** `PII`, **0** `RAM`, **0** `DB`, **0** tràn ngang.
  - Xác nhận điện thoại `390×844` (`NhanTuongPanel-CC6sZ-kp.js`): 2 nút `Tay Phải` / `Tay Trái` gọn 1 dòng, `"500 người · 5.000 ngón"`, `"Triết lý (Philosophic)"`, 19/19 thẻ chuyên khảo (`0` tràn ngang, `342 ≤ 390`). Phát hiện **1** chuỗi `A/L/W` cuối cùng ở tiêu đề Galton → dọn sạch tại **Đợt 40**.
  - Cả 3 giao diện *Sơn mài hắc kim*, *Tống bản giấy dó*, *Đài quan tượng đêm*: **ĐẠT**, 0 tràn ngang, 0 tím AI.
  - Bốn ấn phẩm PDF song ngữ A5 (`168` trang, `4.274.918 B`): **HTTP 200**, `fitz_jargon=0`.
