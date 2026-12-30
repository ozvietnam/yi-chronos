# 07 — Kế hoạch Chủ Sản Phẩm Viện Nhân Tướng Thực Chứng (`decisions/0051`)

> **Hiệu lực:** 30/12/2026 · **Chế độ:** Tự chủ toàn phần (`autoResume: true`, cấm nghỉ giữa chừng)
> **Mục tiêu Tết 2027:** Đưa Nhân Tướng Học từ bản tóm tắt vài trang (`3,9–15,6 KB`, `0` tệp `.pdf` trong `data/published/`) lên **bộ ấn phẩm cổ điển xuất bản thật 4/4 `.pdf` A5 có mục lục + sơ đồ giải phẫu SVG**, đồng bộ `index_12_tang.json` đầy đủ, mở trải nghiệm **1 chạm không cần tải ảnh** trên `kinhdich.online`, và thực thi **3 đợt nghiên cứu mới (Đợt 6–8)**.

## 1. Kiểm kê khoảng trống thật (`origin/main` ngày 30/12/2026)

| Tác phẩm (`PUBLIC-DOMAIN` trước 1912) | Trước `0051` | Mục tiêu `0051` | Ấn phẩm PDF thật (`data/published/`) |
|---|---|---|---|
| *Băng Giám · Tâm Tướng · Tuân Tử Phi Tướng · Nhân Luân Đại Thống Phú* | `15,6 KB` (~4 tr tóm tắt) | Bản song ngữ Việt–Hán trọn chương (`>= 38 KB`, 20–35 tr A5) | `data/published/nhan-tuong-bang-giam-co-dien-v1.0.pdf` |
| *Ma Y Thần Tướng · Thần Tướng Toàn Biên · Thái Thanh Thần Giám · Thủy Kính Tập* | `15,0 KB` (~4 tr tóm tắt) | Bản tuyển dịch sâu nhiều quyển (`>= 45 KB`, 25–40 tr A5) | `data/published/nhan-tuong-ma-y-thai-thanh-v1.0.pdf` |
| *Thần Tướng Thiết Quan Đao & Hứa Phụ Tướng Pháp* | `14,0 KB` + `index_12_tang.json` mới `538 B` | Bản tuyển dịch đạo đức đầy đủ (`>= 35 KB`, 20–30 tr A5) + `index_12_tang.json` đầy đủ (`>= 20 KB`) | `data/published/nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf` |
| *Cheiro (1900) & Francis Galton (1892) Thực Chứng* | `3,8 KB` (~2 tr tóm tắt) | Bản dịch trích lục nguyên tác Gutenberg/Archive.org + 3 kiểm định khoa học (`>= 28 KB`, 16–25 tr A5) | `data/published/nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf` |

*(So chiếu chuẩn kho: *Tử Vi Đẩu Số Toàn Thư* `242 tr PDF`, *Bát Tự Thực Chứng* `37 tr PDF`. Tuyệt đối không xuất bản `ly-thuyet-tuong-so-hoang-tuan` hay bài tựa/diễn giải hiện đại `李建军`/`mayi_003` theo `decisions/0049`.)*

## 2. Bốn đợt thi công nối tầng (`A → B → C → D`)

1. **Đợt A (UX Đón Tết 1 chạm + Sơ đồ Tam Đình & Ngũ Nhạc SVG):**
   - Thêm 4 nút **Hồ sơ mẫu 1 chạm** trên `NhanTuongPanel.vue` (không cần tải ảnh thật, chạy ngay bản đọc 4 tầng).
   - Nâng cấp sơ đồ SVG khuôn mặt thành **Tam Đình & Ngũ Nhạc** (công tắc bật/tắt 5 đỉnh *Nam · Trung · Đông · Tây · Bắc Nhạc*).
   - Liên kết tải trực tiếp 4 ấn phẩm PDF công cộng ngay trong ngăn tài liệu.
2. **Đợt B (Xuất bản thật Book #1 & Book #3 + làm dày `index_12_tang.json`):**
   - Dịch sâu nguyên văn `zh.wikisource.org` cho *Băng Giám* (trọn 7 thiên), *Tâm Tướng*, *Tuân Tử*, *Nhân Luân*, *Thiết Quan Đao* và *Hứa Phụ*.
   - Nâng `index_12_tang.json` của *Thiết Quan Đạo* từ `538 B` lên đủ cấu trúc chuyên khảo (`>= 20 KB`).
   - Dựng 2 ấn phẩm PDF A5 (WeasyPrint, mục lục bấm được, nhúng sơ đồ SVG giải phẫu, font Việt–Hán sạch ToUnicode) vào `data/published/`.
3. **Đợt C (Xuất bản thật Book #2 & Book #4 + phục vụ PDF in sẵn `< 5 ms`):**
   - Dịch sâu nguyên văn *Ma Y Thần Tướng*, *Thần Tướng Toàn Biên* (Q.thủ, Q.1, Q.2), *Thái Thanh Thần Giám*, dẫn nguồn gốc *Thủy Kính Tập* (Wikimedia Commons PD), và trích lục nguyên tác *Galton 1892* (Gutenberg `#36979`) + *Cheiro 1900* (Archive.org).
   - Dựng 2 ấn phẩm PDF A5 còn lại vào `data/published/`.
   - Ưu tiên phục vụ PDF in sẵn trong `data/published/` khi `export-pdf` được gọi cho đúng sách PD (`< 5 ms`, vẫn giữ khóa cứng `403` cho sách ngoài PD).
4. **Đợt D (Thực thi 3 đợt nghiên cứu mới — Đợt 6, 7, 8):**
   - **Đợt 6 — Kiểm định bất biến tỷ lệ Ngũ Nhạc / Ngũ Quan dưới biến dạng góc chụp & ánh sáng:** mô phỏng 5 mức ánh sáng × 4 cự ly (`30–180 cm`), đo sai số tương đối, khẳng định ngưỡng khóa selfie Ward (2018).
   - **Đợt 7 — Ma trận 24 Tiết khí Khí Sắc (Nhân Tướng ↔ Bát Tự ↔ Đông Y vận khí):** chuẩn hóa bảng quy chiếu `24 tiết khí` theo nguyên văn *Ma Y — Luận Khí Sắc*, đối chiếu ngũ hành mùa sinh `t_0 ↔ t_now` không định mệnh hóa.
   - **Đợt 8 — Đánh giá `N=12` hồ sơ ẩn danh trên `Trang Hội Tụ` & đối thoại ngang đợt 2:** đo `Barnum Jaccard < 0,45`, tốc độ `< 500 ms`, `0` rò mã máy và gửi phiếu phản biện ngang tới `yi-tu-vi` / `yi-bat-tu`.

## 3. Ranh giới an toàn bắt buộc
- `0` dữ liệu cá nhân thật (`Zero-PII`), `0` màu tím AI bị cấm, `0` vượt tường chống bot.
- Mọi bản dịch cổ thư giữ nguyên văn gốc + giải nghĩa trung thực, gắn rõ nhãn *tư liệu văn hóa tham khảo, không thay chẩn đoán y khoa*.
- Giữ `autoResume: true` xuyên suốt toàn bộ 4 đợt A–D.
