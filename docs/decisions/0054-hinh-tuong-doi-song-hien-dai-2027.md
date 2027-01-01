# ADR-0054 — Hình tượng Đời sống Hiện đại 2027 đi cặp với 10 Nhật Chủ × 12 Mùa

- **Ngày:** 2027-01-01
- **Trạng thái:** Đang triển khai (Đợt 281: dựng mô-đun độc lập `engine/bat_tu/modern_metaphors_2027.py`, sẵn sàng ghép với `engine/bat_tu/seasonal_imagery.py` sau khi `#1383` hạ cánh)
- **Liên kết:** Nối tiếp `ADR-0052` và `ADR-0053`.

## Bối cảnh
Hình tượng thiên nhiên (*dòng sông giữa nắng hè*, *cây lớn giữa đêm đông*) giàu cảm xúc nhưng đôi lúc người dùng hiện đại năm 2027 còn dễ hình dung hơn nữa khi có **mẫu đối chiếu cơ khí / đời sống quen thuộc** (như *trạm thủy điện cao áp*, *tàu phá băng*, *bộ lọc gió*, *xưởng rèn kim khí*).

## Quyết định
1. Dựng mô-đun tất định `engine/bat_tu/modern_metaphors_2027.py` (0-LLM, `0` xếp hạng tốt–xấu hay đoán vận theo `ADR-0037`) phủ trọn **`10 × 12 = 120`** tổ hợp duy nhất.
2. Mỗi mục trả về trường `tuong_doi_song_hien_dai` ngắn gọn, giàu hình ảnh thực tế, kèm `co_che_can_bang_vi` (một câu gợi ý nhịp bảo trì / điều tiết) và hàm `attach_modern_metaphor(seasonal_item)` để ghép liền mạch với kết quả từ `seasonal_imagery.py` mà không gây xung đột nhánh khi `#1383` đang chạy CI.
3. Kiểm thử tự động ép đủ `120/120` tổ hợp duy nhất, `0` lặp từ sát nhau, `0` lặp cụm 2 từ trong tiêu đề, `0` `snake_case`, `0` từ đoán vận và hỗ trợ chuẩn hóa `NFC`.
