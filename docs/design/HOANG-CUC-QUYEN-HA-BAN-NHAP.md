# «Hoàng Cực Kinh Thế Thư Kim Thuyết» quyển hạ: bản dịch nháp để tìm đường

Ngày 23/12/2026, CEO duyệt dùng Google dịch nháp cả quyển hạ (462 trang chữ Hán, trang 488–949 theo số trang của bộ hai quyển).

- **Đã dịch 442 trang**; 20 trang không dịch (19 trang bảng số, 1 trang trống). Tốn 17,57 USD theo sổ của lệnh dịch.
- Nơi để: `data/yi_publishing/doc_gg/hoang-cuc-kinh-the-kim-thuyet-ha/nhap/pNNNN.json` (ngoài git), mỗi đoạn có cả chữ Hán (`zh`) và bản nháp (`vi`).
  Công cụ: `scripts/dich_nhap_gg.py`, chạy lại thì chỉ dịch trang còn thiếu, có trần tiền.
- **Chỉ là bản nháp.** Đọc thử chín trang so với chữ Hán: hiểu được ý, giữ đúng tên người tên sách, nhưng sai ở chữ nghề. Đã thấy: «以元經會» dịch thành
  "dùng Nguyên Kinh" (đúng là lấy Nguyên trải qua Hội); "Hoàng Cực" thành "Hoàng Cơ" và số tiết thành "Hiệp" (68 chỗ); quẻ 夬 với 復 lẫn nhau một lần.
  Không đưa cho khách, không tách ý vào kho, không trích làm lời sách. Muốn dùng đoạn nào thì dịch lại từ chữ Hán theo ADR-0006.

## Quyển hạ có gì

| Chương | Trang | Nội dung | Nên dịch kỹ |
|---|---|---|---|
| 5. Hậu thiên tượng số | 500–510 | Quan Vật Ngoại Thiên 5, sáu tiết | sau chương 12 |
| 6. Hậu thiên lý số | 511–561 | Ngoại Thiên 6, 54 tiết: ý, tượng, lời, số | sau chương 12 |
| 7. Lấy Nguyên trải qua Hội | 562–649 | số vận lớn nhỏ, có nhiều trang bảng | khi mở rộng máy Hoàng Cực |
| 8. Lấy Hội trải qua Vận | 650–680 | số dùng cho sinh vật | khi mở rộng máy Hoàng Cực |
| 9. Lấy Vận trải qua Thế | 681–714 | xem lý và số của vật | khi mở rộng máy Hoàng Cực |
| 10. Vạn vật thông số | 715–797 | thanh âm xướng họa, số của động vật thực vật | để sau |
| 11. Khuyết nghi | 798–820 | các chỗ còn ngờ | để sau |
| **12. Tâm là Thái Cực** | 821–949 | 99 tiết | **trước tiên**: nói thẳng vào câu hỏi "nguyên lý gốc" của CEO |
