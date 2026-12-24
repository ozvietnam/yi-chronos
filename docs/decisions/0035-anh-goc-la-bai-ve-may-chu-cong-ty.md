# ADR-0035: Ảnh gốc lá bài về máy chủ công ty, trang dùng ảnh nhẹ

- **Ngày:** 23/12/2026
- **Trạng thái:** CEO chọn chỗ cất ("ảnh gốc cất ở máy chủ công ty"); PR #119, đã gộp và lên máy chủ 24/12
- **Đề xuất gốc:** [DE-XUAT-ANH-LA-BAI-2026-12-23](../design/DE-XUAT-ANH-LA-BAI-2026-12-23.md)

## Quyết định

1. 266 ảnh gốc trong `data/tu_vi/oracle_cards/` (407 MB) rời kho mã, cất ở máy chủ công ty. Lời nhắc vẽ, danh mục, ghi chú vẫn ở lại.
   Chỗ cất, lệnh lấy về và dấu vân từng ảnh: `data/tu_vi/oracle_cards/README.md`, `anh_goc.sha256`.
2. 117 ảnh phóng to của trang đổi từ PNG sang WebP, giữ nguyên kích thước điểm ảnh: 327 MB còn 40 MB, ảnh nặng nhất 521 KB (trước 3–4 MB).
3. Không viết lại lịch sử git: kho tải về vẫn nặng như cũ, chỉ bản làm việc và gói máy chủ nhẹ đi.

## Đã kiểm trước khi bỏ tệp

- Chép xong, máy chủ công ty tự tính lại dấu vân: 266 trên 266 ảnh khớp.
- Cả 117 ảnh PNG của trang đều có bản giống hệt từng bit trong số 266 ảnh ấy.
- 117 ảnh WebP cùng kích thước điểm ảnh với bản PNG; đã so bằng mắt ở mức nén 82.

## Hệ quả

- `tests/test_static_delivery.py`: thẻ nào cũng phải có ảnh, không ảnh nào quá 700 KB, ảnh gốc không được quay lại git.
- `scripts/sync-cdk-phi-tinh-cards.mjs` dừng, không ghi gì, khi thiếu ảnh gốc (trước đây sẽ ghi ra danh mục rỗng).
- **Rủi ro còn lại:** máy chủ công ty chỉ có một ổ, chưa có bản sao thứ hai của thư mục này. Bản thứ hai hiện là lịch sử git.
