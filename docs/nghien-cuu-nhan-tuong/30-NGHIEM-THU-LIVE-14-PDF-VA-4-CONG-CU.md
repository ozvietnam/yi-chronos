# Báo cáo 30 — Nghiệm thu trực tiếp `14/14` PDF (`9.390.309 B`), `muc-luc-14-sach` & `390×844` trên `kinhdich.online`

> **Ngày kiểm chứng trực tiếp:** `2026-12-31` · Bản giao diện đang chạy: `assets/index-CGBVUxJE.js` (`no-cache`).

## 1. Xác minh trực tiếp `14/14` tệp PDF sống (`HTTP 200`, khớp tuyệt đối từng byte)

| # | Mã sách (`book_id`) | HTTP | Byte sống | Khớp kỳ vọng | Đầu tệp `%PDF` |
|---:|---|---:|---:|---:|:---:|
| 1 | `nhan-tuong-linh-khu-ngu-sac-pd` | 200 | 432.303 | `432.303` | Có |
| 2 | `nhan-tuong-bang-giam-tam-tuong-tuan-tu` | 200 | 1.454.874 | `1.454.874` | Có |
| 3 | `nhan-tuong-ma-y-toan-bien-thai-thanh` | 200 | 1.479.716 | `1.479.716` | Có |
| 4 | `nhan-tuong-ngoc-quan-chieu-than-cuc-pd` | 200 | 1.359.830 | `1.359.830` | Có |
| 5 | `nhan-tuong-nguyet-ba-dong-trung-ky-pd` | 200 | 795.116 | `795.116` | Có |
| 6 | `nhan-tuong-nhan-luan-dai-thong-phu-pd` | 200 | 472.755 | `472.755` | Có |
| 7 | `nhan-tuong-than-tuong-thiet-quan-dao-hua-phu` | 200 | 1.083.396 | `1.083.396` | Có |
| 8 | `nhan-tuong-tay-phuong-cheiro-galton` | 200 | 255.927 | `255.927` | Có |
| 9 | `nhan-tuong-darwin-bieu-cam-1872-pd` | 200 | 423.898 | `423.898` | Có |
| 10 | `nhan-tuong-charles-bell-giai-phau-1844-pd` | 200 | 363.953 | `363.953` | Có |
| 11 | `nhan-tuong-lavater-pocket-1817-pd` | 200 | 315.393 | `315.393` | Có |
| 12 | `nhan-tuong-mantegazza-1890-pd` | 200 | 354.706 | `354.706` | Có |
| 13 | `nhan-tuong-william-james-1890-pd` | 200 | 296.893 | `296.893` | Có |
| 14 | `nhan-tuong-duchenne-1862-pd` | 200 | 301.549 | `301.549` | Có |
| **Tổng** | **`14/14` ấn phẩm (`7` Đông · `7` Tây)** | **200** | **`9.390.309`** | **`9.390.309`** | **14/14** |

## 2. Xác minh cổng `GET /api/nhan-tuong/muc-luc-14-sach`

- `HTTP=200`, `X-Content-Type-Options: nosniff`
- `total_books=14`, `dong_books=7`, `tay_books=7`, `total_chapters_all=137`
- Quét toàn bộ `137` chương: **`0` rò thuật ngữ/mã kỹ thuật**.

## 3. Kiểm tra giao diện thật `390×844` (`final_step_202.png`)

- **Ảnh chụp xác thực máy chủ (`final_step_202.png`, kệ sách `ClassicalMonographShelf` 2 thẻ):** hiện rõ các liên kết tải nhanh (*Charles Bell 1844*, *Pocket Lavater 1817*, *Paolo Mantegazza 1890*, *William James 1890*, *Duchenne de Boulogne 1862*), thẻ **`Mục lục sách cổ (Đông · Tây)`**, **`Tất cả (14 bộ · 137 chương)`**, lọc **`Phương Tây (7)`** sạch và không tràn ngang.
- **2 điểm tinh chỉnh phát hiện trực tiếp trên ảnh `final_step_202.png` (đóng ngay trong Đợt 102):**
  1. Câu trích *Cheiro* bị thay thế nửa Anh–nửa Việt (`"the twin sciences of dáng bàn tay and chỉ tay"`) → đổi sang bản dịch Việt chuẩn mực giữ nguyên `0` thuật ngữ Anh.
  2. Chữ gợi ý ô tìm chương bị cắt đuôi trên `390px` → rút gọn thành `"Tìm chương (vd: nụ cười, khí sắc…)"`.
- **Ghi nhận kèm theo từ lượt duyệt trực tiếp:** Kênh (c) `WhorlOddsExplorer` (11 cột, thanh trượt `3` → `25,63%`), Kênh (d) `ThanhAmQuadrant` (`Thanh 76 · Âm 36`), `0` tràn ngang, `0` lỗi console, `0` rò mã kỹ thuật; `MythCheckQuiz` tại lúc chụp còn ở bản `4` câu (bài `#904` nâng lên `6` câu đã gộp và sẽ lên sóng cùng đợt triển khai kế tiếp).
