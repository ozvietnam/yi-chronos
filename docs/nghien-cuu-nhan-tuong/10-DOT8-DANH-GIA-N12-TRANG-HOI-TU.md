# 10 — Đợt 8: Đánh giá `N=12` hồ sơ ẩn danh trên `Trang Hội Tụ`

> **Dữ liệu hoàn toàn tổng hợp (`synthetic: true`, `zero_pii: true`, không chứa dữ liệu cá nhân thật).** Tái lập bằng `scripts/nhan_tuong_lab/dot8_trang_hoi_tu_eval.py`.

## 1. Chỉ số đo thật

- Số hồ sơ ẩn danh: **`12`** (`66` cặp so sánh).
- Chỉ số trùng lặp văn mẫu (Barnum Jaccard trung bình): **`0.2829`** (tối đa `0.8333`, mục tiêu `< 0.45` → **ĐẠT**).
- Số cặp có Jaccard `> 0.45`: **`8/66`** — nguyên nhân: các hồ sơ tổng hợp cố ý chia sẻ chung điều kiện đầu vào (`self_reported_state`, `lighting_quality`, `palm_concern`, `capture_distance_cm`) cộng câu đuôi cố định `(Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.)`.
- Tốc độ phản hồi: `p50 = 43.91 ms` · `p95 = 45.65 ms` · `max = 284.54 ms` (mục tiêu `< 500 ms` → **ĐẠT**).
- **Ghi chú khởi động lạnh (`cold-start`):** `P01` mất **`284.54 ms`** (nạp lần đầu các engine + từ điển điển tịch vào RAM); từ `P02`–`P12` đã ấm (`max` ấm = **`45.65 ms`**).
- Quét mã máy trên **tóm tắt Nhân Tướng (`school_details.nhan_tuong_hoc.summary_vi`)**: **`0`**.
- **Quét mã máy toàn bộ payload `build_trang_hoi_tu()`** (regex mở rộng gồm `t_0` và `PUBLIC-DOMAIN`): tổng **`420`** lần khớp (`35–35`/hồ sơ; với regex cũ không có `t_0`/`PUBLIC-DOMAIN` là **`19–19`**/hồ sơ) — **không báo sai là `0` rò toàn payload**:
  - **(a) Trường hiển thị người dùng:** **`36`** lần khớp (cần xử lý ở tầng hiển thị dùng chung).
  - **(b) Trường kỹ thuật / enum cấu trúc:** **`384`** lần khớp (`overview.axes_active[*]`, `citations[*].epistemic_tier`, `citations[*].source_license_spdx`).
- Số hồ sơ có tín hiệu thuật ngữ nội bộ ở môn bạn (`tu_vi` / `bat_tu`) theo cùng regex: **`tu_vi=0`**, **`bat_tu=0`**.

## 2. Chi tiết quét mã máy toàn payload

| Phân loại | Trường | Token khớp | Số lần (12 hồ sơ) |
|---|---|---|---:|
| (a) Hiển thị người dùng | `auspicious_windows[*].base_rate_note` | `TIER_` | 36 |
| (b) Kỹ thuật / enum | `domains.su_nghiep.citations[*].epistemic_tier` | `TIER_` | 36 |
| (b) Kỹ thuật / enum | `domains.su_nghiep.citations[*].source_license_spdx` | `PUBLIC-DOMAIN` | 36 |
| (b) Kỹ thuật / enum | `domains.suc_khoe.citations[*].epistemic_tier` | `TIER_` | 36 |
| (b) Kỹ thuật / enum | `domains.suc_khoe.citations[*].source_license_spdx` | `PUBLIC-DOMAIN` | 36 |
| (b) Kỹ thuật / enum | `domains.tai_chinh.citations[*].epistemic_tier` | `TIER_` | 36 |
| (b) Kỹ thuật / enum | `domains.tai_chinh.citations[*].source_license_spdx` | `PUBLIC-DOMAIN` | 36 |
| (b) Kỹ thuật / enum | `domains.thoi_diem_phuong_vi.citations[*].epistemic_tier` | `TIER_` | 36 |
| (b) Kỹ thuật / enum | `domains.thoi_diem_phuong_vi.citations[*].source_license_spdx` | `PUBLIC-DOMAIN` | 36 |
| (b) Kỹ thuật / enum | `domains.tinh_cam_gia_dao.citations[*].epistemic_tier` | `TIER_` | 36 |
| (b) Kỹ thuật / enum | `domains.tinh_cam_gia_dao.citations[*].source_license_spdx` | `PUBLIC-DOMAIN` | 36 |
| (b) Kỹ thuật / enum | `overview.axes_active[*]` | `t_0` | 12 |
| (b) Kỹ thuật / enum | `overview.axes_active[*]` | `t_now` | 12 |

## 3. Các cặp Jaccard `> 0.45`

| Cặp hồ sơ | Jaccard |
|---|---:|
| `P02-P09` | 0.8333 |
| `P04-P12` | 0.7955 |
| `P06-P09` | 0.625 |
| `P08-P11` | 0.5441 |
| `P03-P04` | 0.5208 |
| `P06-P07` | 0.5111 |
| `P04-P10` | 0.5 |
| `P02-P06` | 0.4694 |

## 4. Kết quả từng hồ sơ

| Mã | Độ trễ (ms) | Số thẻ | Hiển thị / Kỹ thuật (hits) | Tóm tắt Nhân Tướng trên Trang Hội Tụ |
|---|---:|---:|:---:|---|
| `P01` | 284.54 | 20 | 3 / 32 | Trạng thái nghỉ ngơi ổn định, thuận lợi để đọc thần thái và khí sắc lúc này; ánh mắt giữ được độ định tĩnh; tư thế ngay ngắn giúp tổng thể đĩnh đạc; giọng đều âm, rõ chữ. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P02` | 44.97 | 20 | 3 / 32 | Đang thiếu ngủ hoặc mỏi mệt nên chưa dùng sắc diện tạm thời để xét xu hướng dài; khung hình tối, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P03` | 45.07 | 20 | 3 / 32 | Tâm trạng đang căng nên ưu tiên thở chậm và thả lỏng nét mặt trước khi đối chiếu; khoảng cách chụp gần (~30 cm) dễ làm biến dạng nhẹ tỷ lệ sống mũi. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P04` | 44.88 | 20 | 3 / 32 | Tâm trạng đang căng nên ưu tiên thở chậm và thả lỏng nét mặt trước khi đối chiếu; đường chỉ tay không định đoạt tuổi thọ hay biến cố cố định. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P05` | 45.65 | 20 | 3 / 32 | Ánh mắt giữ được độ định tĩnh; dáng bàn tay thiên về phân tích tỉ mỉ nhưng hành vi thực tế vẫn quyết định chính. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P06` | 44.46 | 20 | 3 / 32 | Ánh nhìn hơi phân tán, nên nghỉ mắt ngắn; khung hình ngược sáng, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P07` | 40.73 | 20 | 3 / 32 | Tư thế ngay ngắn giúp tổng thể đĩnh đạc; giọng đều âm, rõ chữ; khung hình cháy sáng, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P08` | 42.23 | 20 | 3 / 32 | Trạng thái nghỉ ngơi ổn định, thuận lợi để đọc thần thái và khí sắc lúc này; khoảng cách chụp gần (~30 cm) dễ làm biến dạng nhẹ tỷ lệ sống mũi; dáng bàn tay thiên về phân tích tỉ mỉ nhưng hành vi thực tế vẫn quyết định chính. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P09` | 39.83 | 20 | 3 / 32 | Đang thiếu ngủ hoặc mỏi mệt nên chưa dùng sắc diện tạm thời để xét xu hướng dài; ánh nhìn hơi phân tán, nên nghỉ mắt ngắn; khung hình thiếu sáng, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P10` | 43.37 | 20 | 3 / 32 | Giọng đều âm, rõ chữ; đường chỉ tay không định đoạt tuổi thọ hay biến cố cố định. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P11` | 41.88 | 20 | 3 / 32 | Trạng thái nghỉ ngơi ổn định, thuận lợi để đọc thần thái và khí sắc lúc này; khoảng cách chụp gần (~30 cm) dễ làm biến dạng nhẹ tỷ lệ sống mũi; khung hình ngược sáng, cần cân chỉnh ánh sáng tự nhiên trước khi xem màu da. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
| `P12` | 41.13 | 20 | 3 / 32 | Tâm trạng đang căng nên ưu tiên thở chậm và thả lỏng nét mặt trước khi đối chiếu; tư thế ngay ngắn giúp tổng thể đĩnh đạc; đường chỉ tay không định đoạt tuổi thọ hay biến cố cố định. (Đối chiếu 20 điển tịch theo Hình < Khí < Thần < Tâm.) |
