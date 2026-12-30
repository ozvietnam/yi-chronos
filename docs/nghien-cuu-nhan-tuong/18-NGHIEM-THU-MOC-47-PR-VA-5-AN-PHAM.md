# 18 — Tổng kết nghiệm thu mốc 47 Pull Request & 5 ấn phẩm PDF cổ điển (`decisions/0051`)

**Cập nhật:** 31/12/2026 · **Nền tảng:** `decisions/0049` (chỉ cổ bản trước năm 1912) · `decisions/0051` (Chủ Sản Phẩm Viện Nhân Tướng Thực Chứng).

## 1. Bảng 7 Pull Request nối tiếp sau mốc 40 (`#558 → #613`, nâng tổng lên **47 PR** `decisions/0051`)

| Đợt | PR | Mã gộp | Nội dung | Trạng thái live `kinhdich.online` |
|---|---|---|---|---|
| 47 | `#558` | `bc35121b7` | Báo cáo nghiệm thu mốc 40 PR (`#490 → #534`). | Đã gộp |
| 48 | `#564` | `fa84329d7` | Kiểm thử bấm thật nút tải lịch 7 ngày `.ics` (mock `createObjectURL`/`revokeObjectURL`). | Đã gộp |
| 49 | `#573` | `1cd6f639c` | Nâng cấp tóm tắt Trang Hội Tụ (cự ly thật, gợi ý thở `4–4–6`, đủ 7/7 dáng tay) & Việt hóa `"sơ đồ minh họa"`. | **Live `390×844` ĐẠT** (`NhanTuongPanel-DpurE-TR.js`) |
| 50 | `#584` | `d153056a2` | Phòng hộ `math.isfinite(dist_cm) and 0 < dist_cm <= 40` trong `summarize_profile_for_convergence()`. | Đã gộp |
| 51 | `#592` | `b15bfc8a6` | Tái sử dụng `foldIcsLine`/`escapeIcsText` gập dòng `<= 75` byte UTF-8 chuẩn RFC 5545 §3.1. | Đã gộp |
| 52 | `#605` | `5aaf073bd` | Đặt tên tiếng Việt chuẩn, hộp phản biện cổ văn & nối thẻ PDF thứ **5** (*Nhân Luân Đại Thống Phú*). | **Live `390×844` ĐẠT (`HTTP 200`, `123.618 B`)** |
| 53 | `#613` | `cc9844264` | Thêm 2 hộp `Lưu ý đọc phản biện` (định kiến giới & ranh giới y khoa) cho Phần 9–10 *Nhân Luân Đại Thống Phú*. | Đã gộp (chờ lượt dựng ảnh kế) |

*(40 PR trước `#294 → #534` lưu vết đầy đủ tại các báo cáo `12`, `13`, `14`, `15`, `16`, `17`.)*

## 2. Xác nhận live toàn diện trên `https://kinhdich.online` (`390×844`)
- **Nút chế độ mặc định:** `"Chọn trực quan trên sơ đồ minh họa"` (**0** chữ `"SVG"`).
- **Kệ tải nhanh 5/5 ấn phẩm PDF (đều HTTP 200):**
  1. *Băng Giám · Tâm Tướng · Tuân Tử* (`34` tr A5, `1.455.065 B`).
  2. *Ma Y · Toàn Biên · Thái Thanh* (`78` tr A5, `1.479.917 B`).
  3. *Nhân Luân Đại Thống Phú* (Tứ Khố Toàn Thư, WeasyPrint live `123.618 B`, tiêu đề chuẩn tiếng Việt).
  4. *Thiết Quan Đao & Hứa Phụ* (`28` tr A5, `1.083.571 B`).
  5. *Cheiro & Galton (1892)* (`28` tr A5, `256.365 B`).
- **4 trụ cột tương tác & kiểm thử thực chứng:**
  - *Diện tướng:* thước Tam Đình cảm ứng, cảnh báo selfie `30 cm`, la bàn `24` tiết khí, `FourCycleKhiSac` (*Băng Giám ch.7* nguyên văn).
  - *Chỉ tay:* sơ đồ SVG tương tác, `CheiroPalmGuide` (7 dáng tay + 3 thẻ Tâm–Trí–Sinh + dòng trấn an khi ngắn/đứt).
  - *Vân tay:* bảng chọn 10 ngón, 3 mẫu vân, `GaltonFingerChart` (`30/30` ô Bảng I gốc `5.000` ngón).
  - *Thanh âm:* đo giọng 5 giây trên RAM (0 `MediaRecorder`/0 `Blob`), chỉ số Thanh & Âm, `VoiceBreathGuide` (`4–4–6`).
  - *Giữ chân & đạo đức:* `MythCheckQuiz` (4 hiểu lầm 30 giây), tải lịch 7 ngày `.ics` chuẩn RFC 5545, **36/36** chuyên khảo (`11/7/16/2`, `36/36` link `https://`), **0** tràn ngang (`342 ≤ 390`), **0** rò mã máy (`t_now`, `Iron Rule`, `Zero-Storage`, `PII`, `A/L/W`, `FACS trung tính`, `ORD-`, `sha256=`).
