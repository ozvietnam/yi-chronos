# ADR-0053 — Hình tượng Tự nhiên & Mạch Điều tiết Đời thường cho 10 Nhật Chủ × 12 Mùa

- **Ngày:** 2027-01-01
- **Trạng thái:** Đang triển khai (Đợt 280: dựng bảng `120/120` tổ hợp tất định `engine/bat_tu/seasonal_imagery.py`)
- **Liên kết:** Nối tiếp `ADR-0052` (Đảo ngược mặt tiền Bát Tự đời thường 100% + `holistic_verifier`).

## Bối cảnh
Người đọc phổ thông khó cảm nhận các con số khô khan kiểu "phe mình 50,3%" hay nhãn Hán–Việt dày đặc. Họ dễ hiểu và ghi nhớ hơn nhiều qua **hình ảnh tự nhiên theo mùa** (ví dụ: *"Sông lớn giữa nắng hè cần mạch ngầm nửa đêm tiếp sức"*).

## Quyết định
1. Dựng mô-đun tất định `engine/bat_tu/seasonal_imagery.py` (0-LLM, `PUBLIC-DOMAIN`: *Cùng Thông Bảo Giám*, *Trích Thiên Tủy*) phủ đủ **`10 thiên can × 12 chi tháng = 120`** tổ hợp duy nhất.
2. Mỗi tổ hợp tách bạch:
   - **Tầng 1 (đời thường):** `title_vi`, `scene_vi`, `regulation_vi`, gợi ý nhịp điều tiết bằng hình ảnh tự nhiên (`supporting_cues_vi`). Tuyệt đối không phán giàu nghèo, sang hèn hay đoán vận (`ADR-0037`).
   - **Tầng 3 (cổ thư):** `classical_ref_tier3` nêu rõ trường phái khí hậu/điều hầu cổ truyền (phạm vi công cộng).
3. Giữ mô-đun độc lập, sạch, không chạm prompt LLM `L1`, sẵn sàng nối vào `holistic_verifier.py` và giao diện `BatTuPanel.vue` sau khi `#1371`/`#1374`/Đợt 279 hạ cánh.
