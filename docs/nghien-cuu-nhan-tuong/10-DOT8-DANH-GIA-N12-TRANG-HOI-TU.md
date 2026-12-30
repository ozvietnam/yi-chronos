# 10 — Đợt 8: Đánh giá `N=12` hồ sơ ẩn danh trên `Trang Hội Tụ`

> **Dữ liệu hoàn toàn tổng hợp (không chứa dữ liệu cá nhân thật).** Tái lập bằng `scripts/nhan_tuong_lab/dot8_trang_hoi_tu_eval.py`.

## 1. Chỉ số đo thật

- Số hồ sơ ẩn danh: **`12`** (`66` cặp so sánh).
- Chỉ số trùng lặp văn mẫu (Barnum Jaccard trung bình): **`0.2829`** (tối đa `0.8333`, mục tiêu `< 0.45` → **ĐẠT**).
- Tốc độ phản hồi: `p50 = 49.74 ms` · `p95 = 52.4 ms` · `max = 828.14 ms` (mục tiêu `< 500 ms` → **ĐẠT**).
- Số chỗ rò mã máy ở phần Nhân Tướng: **`0`**.
- Số hồ sơ có tín hiệu thuật ngữ nội bộ ở môn bạn (`tu_vi` / `bat_tu`) cần gửi phản biện ngang đợt 2: **`tu_vi=0`**, **`bat_tu=0`**.

## 2. Kết quả từng hồ sơ

| Mã | Độ trễ (ms) | Số thẻ | Tóm tắt Nhân Tướng trên Trang Hội Tụ |
|---|---:|---:|---|
| `P01` | 828.14 | 20 | Trạng thái nghỉ ngơi ổn định, thuận lợi để đọc thần thái và khí sắc lúc này; ánh mắt giữ được độ định tĩnh; tư thế ngay ngắn giúp tổng thể đĩnh đạc; giọng đều âm, rõ chữ. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P02` | 50.64 | 20 | Đang thiếu ngủ hoặc mỏi mệt nên chưa dùng sắc diện tạm thời để xét xu hướng dài; khung hình tối, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P03` | 49.97 | 20 | Tâm trạng đang căng nên ưu tiên thở chậm và thả lỏng nét mặt trước khi đối chiếu; khoảng cách chụp gần (~30 cm) dễ làm biến dạng nhẹ tỷ lệ sống mũi. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P04` | 51.77 | 20 | Tâm trạng đang căng nên ưu tiên thở chậm và thả lỏng nét mặt trước khi đối chiếu; đường chỉ tay không định đoạt tuổi thọ hay biến cố cố định. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P05` | 52.4 | 20 | Ánh mắt giữ được độ định tĩnh; dáng bàn tay thiên về phân tích tỉ mỉ nhưng hành vi thực tế vẫn quyết định chính. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P06` | 50.72 | 20 | Ánh nhìn hơi phân tán, nên nghỉ mắt ngắn; khung hình ngược sáng, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P07` | 46.99 | 20 | Tư thế ngay ngắn giúp tổng thể đĩnh đạc; giọng đều âm, rõ chữ; khung hình cháy sáng, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P08` | 49.51 | 20 | Trạng thái nghỉ ngơi ổn định, thuận lợi để đọc thần thái và khí sắc lúc này; khoảng cách chụp gần (~30 cm) dễ làm biến dạng nhẹ tỷ lệ sống mũi; dáng bàn tay thiên về phân tích tỉ mỉ nhưng hành vi thực tế vẫn quyết định chính. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P09` | 48.12 | 20 | Đang thiếu ngủ hoặc mỏi mệt nên chưa dùng sắc diện tạm thời để xét xu hướng dài; ánh nhìn hơi phân tán, nên nghỉ mắt ngắn; khung hình thiếu sáng, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P10` | 48.52 | 20 | Giọng đều âm, rõ chữ; đường chỉ tay không định đoạt tuổi thọ hay biến cố cố định. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P11` | 47.62 | 20 | Trạng thái nghỉ ngơi ổn định, thuận lợi để đọc thần thái và khí sắc lúc này; khoảng cách chụp gần (~30 cm) dễ làm biến dạng nhẹ tỷ lệ sống mũi; khung hình ngược sáng, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P12` | 47.41 | 20 | Tâm trạng đang căng nên ưu tiên thở chậm và thả lỏng nét mặt trước khi đối chiếu; tư thế ngay ngắn giúp tổng thể đĩnh đạc; đường chỉ tay không định đoạt tuổi thọ hay biến cố cố định. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
