# Đề xuất: ảnh lá bài trong kho mã

> CEO chọn máy chủ công ty ngày 23/12/2026. Đã làm theo [ADR-0035](../decisions/0035-anh-goc-la-bai-ve-may-chu-cong-ty.md).

## Đang có gì

| Chỗ | Nặng | Ai dùng |
|---|---|---|
| `data/tu_vi/oracle_cards/` | 409 MB | không mã nào đọc: bản gốc lúc vẽ, lời nhắc vẽ, ảnh tham khảo |
| `client/webapp/public/oracle-cards/`, 117 ảnh PNG lớn | 344 MB | trang dùng khi khách bấm phóng to |
| cùng chỗ, ảnh nhẹ WebP | 15 MB | trang dùng để hiện ảnh nhỏ |

Ảnh nhỏ nặng nhất chừng 145 KB, nhưng một lần phóng to là tải 3–4 MB. Trên điện thoại dùng 4G thì chờ lâu.

## Em đề xuất

1. **Đổi 117 ảnh phóng to sang WebP cùng kích thước.** Thử 11 ảnh: còn 13% dung lượng, tức từ 344 MB xuống chừng 44 MB; mỗi lần phóng to còn khoảng 0,4 MB.
2. **Chuyển 409 MB ảnh gốc ra ngoài kho mã**, cất ở máy chủ công ty hoặc Google Drive, để lại một tệp ghi chỗ cất và dấu vân từng ảnh.
3. **Không viết lại lịch sử kho mã.** Bản tải mới vẫn còn phần cũ trong lịch sử; bù lại không ai phải tải lại kho và không có rủi ro mất gì.

## Thứ tự an toàn

Chép ra ngoài → đối chiếu dấu vân từng tệp → đổi trang sang ảnh WebP → mở thử từng loại lá → cuối cùng mới bỏ tệp khỏi kho mã. Ảnh gốc luôn còn ít nhất một bản.

## CEO cần quyết

Cất bản gốc ở đâu: máy chủ công ty hay Google Drive.
