# Nghiệm thu Đợt 27–31: Khép kín 4/4 trụ cột tương tác & Đóng Ca 301 V7

**Cập nhật:** 31/12/2026 · **Mốc nền:** `decisions/0049` (chỉ cổ bản trước năm 1912) & `decisions/0051` (Chủ Sản Phẩm Viện Nhân Tướng Thực Chứng).

## 1. Các Pull Request đã gộp (`main`)

| Đợt | PR | Mã gộp | Hạng mục hoàn tất |
|---|---|---|---|
| 27 | `#415` | `d8c1efa07` | Khóa hồi quy trọn bộ 4/4 ấn phẩm PDF song ngữ (`168` trang A5, `4.274.866 B`, `144.463` ký tự, `12.459` dấu Việt) + báo cáo Đợt 21–26. |
| 28 | `#419` | `9bf9b4627` | Bộ đo **Thanh (lực phát) & Âm (độ lắng)** theo *Băng Giám Chương 6* trên RAM trình duyệt (`0` lưu âm, vá mép cuối `< 150 ms`), nối thẳng vào `form.demeanor.am_du_am`. |
| 29 | `#426` | `0f5dc2742` | Nâng `FourLayerBalanceSvg.vue` từ SVG `606px` bị co chữ (`~6.5px` trên điện thoại `390px`) sang chữ HTML gốc `0.78–0.84rem` sắc nét + thanh ngang bo góc ngoài không méo + `role="region"` chuẩn trợ năng. |
| 30 | `#431` | `c7d367a8c` | Biểu đồ tương tác **Bảng I — Galton (1892)** (`N = 5.000` ngón tay / `500` người, Gutenberg `#36979`, khớp 30/30 ô, `6,5% / 67,5% / 26,0%`) trong ngăn thu gọn tab **Vân tay**. |
| 31 | `#438` | `a47679a3f` | Ngăn tương tác **7 dáng bàn tay Cheiro (1900)** đồng bộ `v-model` `form.palm.hand_type` + phản biện giải phẫu **Galton (1892, Chương I)** và **Hönekopp & Watson (2010)** (~46% tự đo) trong tab **Chỉ tay**. |

## 2. Đủ 4/4 trụ cột tương tác thực chứng

| Trụ cột | Công cụ tương tác | Nguồn cổ điển & kiểm chứng hiện đại |
|---|---|---|
| **Diện tướng** | Thước Tam Đình 4 vạch + Ngũ Nhạc + Camera/Tải ảnh + `TietKhiCompass` | *Băng Giám · Ma Y · Toàn Biên*, Ward et al. (2018) selfie `~30 cm` (`+29,7%`). |
| **Chỉ tay** | Sơ đồ 3 đường Tâm–Trí–Sinh + `CheiroPalmGuide` (7 dáng tay) | *Cheiro (1900)* × *Galton (1892, Ch. I)* (`Sinh đạo` không đo tuổi thọ), *Hönekopp & Watson (2010)*. |
| **Vân tay** | 3 mẫu SVG Núi–Móc–Xoáy + `GaltonFingerChart` (Bảng I `5.000` ngón) | *Galton (1892, Ch. VIII & XII)* (`Núi 6,5% · Móc 67,5% · Xoáy 26,0%`), `0` lưu ảnh vân tay. |
| **Thanh âm** | Đo micro 5 giây RAM: `Thanh (lực phát)` & `Âm (độ lắng)` | *Băng Giám (Ch. 6)* (`聲主張，音主斂`), `samples.fill(0)` + `env.fill(0)` trong `finally`. |

## 3. Nghiệm thu thực tế trên `https://kinhdich.online`

- **Ca 301 V7 (`@ b6b3e875`):** **ĐẠT ĐÓNG 100%** (`144/144 UI` + `10/10` tương tác/PDF + `24/24` Desktop & Mobile; thử 1 chạm `"Sáng xuân · Thần khí vững"` + sao chép `1.375` ký tự sạch, `issues: []`, `mobile ok: true`).
- **Kiểm tra sống `390×844` cả 3 giao diện** (*Sơn mài hắc kim*, *Tống bản giấy dó*, *Đài quan tượng đêm*): **ĐẠT**, không tràn ngang, 0 rò mã máy (`t_now`, `Iron Rule`, `Zero-Storage`, `card-nt-`, `PII`).
- **Bốn ấn phẩm PDF song ngữ LIVE HTTP `200`:** `168` trang A5, tổng `4.274.918 B` (*Băng Giám* `34` tr `jargon=0`, *Ma Y* `78` tr `1.479.917 B`, *Thiết Quan Đao* `28` tr `1.083.571 B`, *Cheiro & Galton* `28` tr `256.365 B`).
- **Chunk giao diện live hiện tại (`NhanTuongPanel-D5QTNY62.js`):** đã lên sóng `TietKhiCompass`, `Sao chép bản đọc`, `FourLayerBalance`, kệ PDF `2×2` (`Song ngữ 6 chương`), và `Thanh (lực phát)` (`#419`). Các đợt `#426` (`fl-bar-svg`), `#431` (`GaltonFingerChart`) và `#438` (`CheiroPalmGuide`) đã gộp `main` và chờ chu kỳ kéo Docker kế tiếp.
