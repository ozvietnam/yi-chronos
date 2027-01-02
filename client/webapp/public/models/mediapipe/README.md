# Tài sản mô hình tự lưu trữ (`self-host`) — `@mediapipe/tasks-vision`

Thư mục này chứa tài sản cục bộ phục vụ bộ nối 3D tùy chọn `client/webapp/src/utils/faceMesh3dAdapter.js` tại đường dẫn gốc `/models/mediapipe`.

## Giấy phép

- Gói nguồn: `@mediapipe/tasks-vision`
- Giấy phép: **Apache-2.0**

Khi đóng gói tệp nhị phân hoặc mô-đun từ bản phát hành chính thức lên máy chủ, giữ nguyên tệp `LICENSE` / thông báo bản quyền **Apache-2.0** đi kèm gói gốc.

## Danh sách tệp cần đặt khi bật chế độ 3D trên VPS

1. `vision_bundle.mjs` — mô-đun ES cục bộ để nạp lười (`lazy-load`) tại `/models/mediapipe/vision_bundle.mjs`.
2. `wasm/` — thư mục tệp WebAssembly phục vụ tại `/models/mediapipe/wasm/`:
   - `vision_wasm_internal.js`
   - `vision_wasm_internal.wasm`
   - `vision_wasm_module_internal.js`
   - `vision_wasm_module_internal.wasm`
3. `face_landmarker.task` — trọng số mô hình 478 mốc mặt, 52 blendshape và ma trận biến đổi 4×4 phục vụ tại `/models/mediapipe/face_landmarker.task`.
4. `hand_landmarker.task` — trọng số mô hình bàn tay (Apache-2.0) phục vụ tại `/models/mediapipe/hand_landmarker.task` (theo `decisions/0068`).

## Cấu hình máy chủ tĩnh

- Phục vụ `*.wasm` với tiêu đề `Content-Type: application/wasm`.
- Phục vụ `*.mjs` với tiêu đề `Content-Type: text/javascript`.
- Phục vụ `*.task` với tiêu đề `Content-Type: application/octet-stream`.
- Dùng cùng tên miền gốc (same-origin) để trình duyệt tải trực tiếp mà không gọi sang miền ngoài.

## Cam kết bảo mật & chế độ dự phòng

- **0 CDN ngoài:** mã nguồn không chứa địa chỉ tải mô-đun, WASM hay mô hình từ bất kỳ dịch vụ bên thứ ba nào khi chạy thực tế.
- **0 tải ảnh khách lên máy chủ:** toàn bộ khung hình video chỉ đọc và tính toán ngay trong trình duyệt của người dùng.
- **0 lưu trữ sinh trắc:** không lưu ảnh, không lưu vector khuôn mặt hay tọa độ 478 mốc; hàm `zeroizeMeshFrame()` ghi đè `0` toàn bộ mảng số học sau khi dùng.
- **Dự phòng êm:** khi chưa đặt đủ tệp trong thư mục này, hoặc khi thiết bị không có WebGL / WebAssembly, `createFaceMesh3dAdapter()` tự động trả `{ ok: false, mode: "fallback_2d", reason, adapter: null }`.
