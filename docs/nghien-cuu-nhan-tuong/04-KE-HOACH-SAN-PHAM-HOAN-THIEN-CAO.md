# Kế hoạch Hoàn thiện Sản phẩm — Viện Nhân Tướng Thực Chứng (`v1.1 → v3.0`)

> Cập nhật: 30/12/2026 · Kho: `ozvietnam/yi-chronos` · Nguyên tắc xuyên suốt: **Hình < Khí < Thần < Tâm**, **0 lưu ảnh / 0 lưu vector sinh trắc (`Zero-Storage`)**, **không chẩn đoán y khoa, không phán vận mệnh tất định (`Mệnh là động từ`)**.

---

## 1. Chẩn đoán 4 nguyên nhân gốc khiến camera di động lỗi ở bản `v1.0`

| # | Lỗi thật khi thử trên điện thoại | Hệ quả cho người dùng | Cách vá triệt để ở Chặng 1 (`v1.1`) |
|---|---|---|---|
| 1 | Chưa có nút **Chụp khung hình** | `openCamera()` chỉ gắn luồng video vào `<video>`, bấm phân tích vẫn gửi `0` byte ảnh | Thêm nút **Chụp khung hình** + **Hẹn 3s chụp**, vẽ khung lên `<canvas>` tạm (`<= 1024px`), xuất JPEG `0.88` vào `FormData`, xóa trắng `<canvas>` ngay |
| 2 | Lỗi **Safari iOS** & **WebView trong ứng dụng chat (Zalo/Messenger)** | `<video>` ẩn khi gán `srcObject`, thiếu `webkit-playsinline` và `play()`, trình duyệt trong app chặn `getUserMedia` | Đặt `await nextTick()`, `muted`, `playsinline`, `webkit-playsinline="true"`, gọi `video.play()`; bổ sung nút **Camera gốc điện thoại** (`<input accept="image/*" capture="user|environment">`) chạy 100% trên cả Zalo/iOS |
| 3 | Cố định camera trước & chặn ảnh iPhone `HEIC` / `> 5 MB` | Không quay được camera sau lấy nét chỉ tay / vân tay; ảnh 12–48 MP bị từ chối | Thêm nút **Đảo camera** (tự gợi ý camera sau cho bàn tay & vân tay); tự nhận ảnh tới `25 MB` / `HEIC`, thu nhỏ `<= 1024px` JPEG ngay trong RAM rồi `bitmap.close()` + xóa trắng `<canvas>` |
| 4 | Đo tỷ lệ thủ công khó trên màn hình nhỏ | Người dùng phải tự ước chừng 3 số `0.33 / 0.34 / 0.33` | Thêm **Thước căn 4 vạch Tam Đình cảm ứng** (Chân tóc, Ấn đường, Chân mũi, Đỉnh cằm) tự tính lại 3 tỷ lệ mặt tức thì |

---

## 2. Kiến trúc công nghệ 4 tầng (`v1.1 → v3.0`)

```mermaid
flowchart LR
  U["Điện thoại / Máy tính (0 lưu ảnh)"] --> C["Tầng 1: Camera Kép v1.1 (WebRTC + Camera gốc OS)"]
  C --> W["Tầng 2: Học máy tại máy khách (v2.0 MediaPipe WASM + Web Worker)"]
  C --> A["Tầng 3: Web Audio API (v2.5 Đo thanh âm 5 giây)"]
  W -->|"Chỉ gửi số tỷ lệ (không gửi ảnh/mốc mặt)"| B["Tầng 4: FastAPI Zero-Storage + Tháp 12 Tầng"]
  A -->|"Chỉ gửi F0 / HNR / Jitter"| B
  B --> O["Báo cáo đối chiếu Hình < Khí < Thần < Tâm + t_0 ↔ t_now"]
```

- **Tầng 1 — Camera Kép `v1.1` (đang giao trong nhánh này):** `Vue 3` + `getUserMedia` chuẩn iOS/Android + đường dự phòng `<input capture>` gốc hệ điều hành + nén JPEG trong RAM + xóa trắng `canvas`.
- **Tầng 2 — Thị giác giải phẫu chạy 100% trên máy người dùng `v2.0`:** Bọc `@mediapipe/tasks-vision` (WebAssembly — `FaceLandmarker` 478 mốc + `HandLandmarker` 21 khớp) qua **1 tệp Adapter mỏng** tách biệt khỏi giao diện, cộng `Web Worker` chạy bộ lọc `Black-Hat / Frangi / Gabor` tách đường chỉ tay và trường hướng `Poincaré` phân loại vân tay `A/L/W`. Backend không cần cài `OpenCV`/`MediaPipe` nặng và không bao giờ giữ ảnh hay `embedding` (véc-tơ khuôn mặt).
- **Tầng 3 — Âm học 5 giây `v2.5`:** `Web Audio API` (đọc đoạn âm mẫu trung tính 5 giây, xử lý tại chỗ không tải tệp ghi âm lên máy chủ) trích cao độ nền `F0`, độ rung `Jitter` và tỷ lệ hài–nhiễu `HNR` để đối chiếu chương Thanh âm (*Băng Giám* ch.6).
- **Tầng 4 — Đối chiếu tri thức `FastAPI` + Tháp 12 Tầng (`v3.0`):** `NumPy + Pillow` chỉ đóng vai trò dự phòng kiểm sáng/ngược sáng/mật độ nếp gấp khi không có WebAssembly; mọi diễn giải bám chặt gói `PUBLIC-DOMAIN` và kiểm định đơn điệu `strata12_ratchet`.

---

## 3. Ảnh tĩnh 2D phân tích được gì và KHÔNG phân tích được gì?

| Hạng mục cổ pháp Nhân Tướng | Bản `v1.1` (RAM máy chủ hiện tại) | Bản `v2.0–v3.0` (tại máy khách) | Mức độ khoa học & ranh giới |
|---|---|---|---|
| Cân bằng **Tam Đình**, **Ngũ Nhạc**, đối xứng dọc | Sáng/tối, ngược sáng, đối xứng pixel + thước 4 vạch chạm tay | 478 mốc `FaceLandmarker` tự tính góc nghiêng đầu (`yaw/pitch/roll`) & tỷ lệ | **Làm tốt** ở cự ly `~1,5 m`; dưới `50 cm` tự ngắt tỷ lệ mũi do méo phối cảnh `~29–30%` (Ward et al., 2018) |
| **Biểu cảm FACS** (cau mày, cười quanh mắt...) | Người dùng tự chọn mã `AU` | Gợi ý tự động cường độ `AU` qua nhóm mốc cơ mặt | Mô tả trạng thái tại `t_now`, **không** suy đạo đức hay tính cách cả đời |
| **Bàn tay & tỷ lệ `2D:4D`**, 3 đường chỉ chính | Mật độ nếp gấp cơ học chung | 21 khớp tính `2D:4D`, `Black-Hat + Frangi` bám 3 đường chính | *Galton (1892)*: chỉ tay là nếp co duỗi da; tự đo `2D:4D` tại nhà có sai số ~46% |
| **Vân tay `A/L/W`** (Arch / Loop / Whorl) | `Sobel + Poincaré` cơ bản cho 1 ảnh cận cảnh | Cắt vùng vân + trường hướng đa tỷ lệ trên `Web Worker` | Phân loại hình thái đúng chuẩn *Galton (1892)*; **không** bói vận mệnh hay nghề nghiệp |
| **Thanh âm, Tình thái, Thần mắt, Khí sắc thực** | Chưa đo trực tiếp từ ảnh tĩnh (nhập tự đánh giá) | `Web Audio API` (5s `F0/HNR/Jitter`) + video ngắn 3s (nháy mắt, giữ dáng) | Ảnh tĩnh **không** đo được thần thái động, nhịp thở hay hành vi nhất quán (*Tâm*) |
| **Chẩn đoán bệnh / Phán giàu nghèo / Định tội** | **Cấm tuyệt đối** | **Cấm tuyệt đối** | Phi khoa học, vi phạm đạo đức và ranh giới pháp lý sản phẩm |

---

## 4. Liên kết khoa học & Đồng cấu nghiệm lý với 12 môn phái

- **Liên kết thực chứng khoa học:**
  - *Ward et al. (2018)* — Méo góc chụp gần làm sai lệch tỷ lệ khuôn mặt (`~30%` bề rộng mũi ở `30 cm`).
  - *Ekman & Friesen (1978, FACS)* — Biểu cảm là hoạt động cơ mặt tại thời điểm `t_now`, tách khỏi nhãn tính cách cố định.
  - *Galton (1892)* — Chuẩn phân loại `Arch (~6,5%) / Loop (~67,5%) / Whorl (~26,0%)` dùng đối chiếu tỷ lệ nền xác suất.
  - *Manning / Kosinski* — Cảnh báo hiệu ứng cỡ nhỏ và sai số đo ở `2D:4D`, cấm thổi phồng thành "chẩn đoán hormon".
  - *Âm học thanh quản cơ bản* — `F0 / HNR / Jitter` phản ánh trạng thái mệt mỏi, căng cơ thanh quản tại `t_now`.
- **Liên kết nghiệm lý 3 trục thời gian trong `YI-Chronos` (gợi ý đối chiếu, không ép đồng nhất):**
  - **`t_0` (Bẩm sinh — cấu trúc nền):** Bát Tự (Trung Hòa/Cực biên `ADR-0042`), Tử Vi (cung Mệnh/Tứ Hóa) ↔ đối chiếu khung xương/tỷ lệ nền (`Hình`).
  - **`t_query` (Thời điểm hỏi — biến động):** Chu Dịch, Mai Hoa, Lục Hào, Kỳ Môn ↔ đối chiếu mức biến động `Thể–Dụng` tại khoảnh khắc ra quyết định.
  - **`t_now` (Hiện trường — điều chỉnh hành vi):** Đông Y Vận Khí (ngủ nghỉ, khí sắc), Phong Thủy (ánh sáng, tư thế làm việc) và Nhân Tướng (**Hình < Khí < Thần < Tâm**).

---

## 5. Lộ trình 4 chặng & Tiêu chí nghiệm thu (KPI)

| Chặng | Mốc & Nội dung chính | Cổng nghiệm thu đo được |
|---|---|---|
| **Chặng 1 (`v1.1` — Hotfix ngay)** | Camera kép (WebRTC chuẩn iOS + Camera gốc OS cho Zalo), nút chụp + hẹn 3s, đảo camera trước/sau, thu nhỏ ảnh lớn `HEIC` `<= 25 MB` trong RAM, thước 4 vạch Tam Đình | `9/9` kiểm thử đơn vị `NhanTuongPanel`, `build` xanh, `0` rò rỉ dữ liệu sinh trắc, chạy thật trên iOS Safari & Zalo |
| **Chặng 2 (`v2.0` — Giải phẫu tại máy khách)** | Tích hợp `@mediapipe/tasks-vision` (WASM) qua Adapter + `Web Worker` (`Black-Hat/Frangi`) tính 478 mốc mặt & 21 khớp tay ngay trên điện thoại; khóa gửi ảnh gốc mặc định | Độ trễ suy luận `< 150 ms`/khung trên di động tầm trung, tải ảnh `0 byte` lên máy chủ ở chế độ riêng tư tuyệt đối, tự từ chối khi góc nghiêng `> 15°` hoặc cự ly `< 50 cm` |
| **Chặng 3 (`v2.5` — Thanh âm & Video 3s Thần–Khí)** | Bổ sung đo giọng 5 giây (`F0/HNR/Jitter`) qua `Web Audio API` + phân tích chớp mắt/nhịp động 3 giây để hoàn thiện nửa `Khí` & `Thần` của *Băng Giám* | Trích chỉ số hoàn toàn cục bộ `< 500 ms`, `0` lưu tệp âm thanh/video, có nút đối chiếu trước/sau 7 ngày nghỉ ngơi |
| **Chặng 4 (`v3.0` — Nghiệm lý thực chứng ẩn danh)** | Nhật ký tự kiểm chứng `t_0 ↔ t_query ↔ t_now` (opt-in thuần văn bản, không lưu ảnh), đo độ ổn định qua điều kiện ánh sáng khác nhau (test-retest), gắn tỷ lệ nền `Wilson 95%` | `0` dữ liệu sinh trắc trong cơ sở dữ liệu, độ lệch tỷ lệ đo lặp `< 3%` ở cự ly chuẩn `~1,5 m`, 100% trích dẫn cổ tịch có nguồn `PUBLIC-DOMAIN` |
