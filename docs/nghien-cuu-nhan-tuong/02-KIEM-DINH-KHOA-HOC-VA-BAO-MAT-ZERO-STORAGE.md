# 02 — Kiểm Định Khoa Học, Kiến Trúc Zero-Storage & Lựa Chọn Công Nghệ (Iron Rule #1)

## 1. Bảng nghiên cứu giải pháp sẵn có (trước khi viết mã)

| Hạng mục | Ứng viên đã xét | Kết luận | Lý do thực tế trên kho `yi-chronos` |
|---|---|---|---|
| **Khung phát hiện mốc mặt/tay** | `mediapipe` / `@mediapipe/tasks-vision` | Bọc `Adapter` tùy chọn | Không có trong `requirements.lock` và `package.json` (và phạm vi độc quyền không chạm tệp khóa). |
| **Xử lý ảnh máy chủ** | `opencv-python` (`cv2`) | Không gắn phụ thuộc cứng | Có trên Mac dev nhưng **vắng mặt trong `requirements.lock`** → sẽ làm sập CI / Docker sản xuất. |
| **Lõi trích đặc trưng hình học RAM** | **`numpy==2.4.6` + `pillow==12.2.0`** | **CHỌN LÀM MẶC ĐỊNH** | Có sẵn 100% trong `requirements.lock`, chạy offline 0-LLM, không rò mạng ngoài, dễ xóa sạch vùng nhớ đệm. |

## 2. Cơ sở khoa học & giới hạn trung thực (không phóng đại)

1. **Méo phối cảnh góc selfie — Ward, Ward, Fried & Paskhover (2018), *JAMA Facial Plastic Surgery*:** Ảnh chụp cận ~30 cm (cánh tay duỗi) làm bề rộng mũi cảm nhận **tăng ~29–30%** so với ảnh chuẩn 1,5 m. Bộ phân tích `face_channel.py` tự gắn cảnh báo và **không dùng tỷ lệ mũi tĩnh từ ảnh selfie cận**.
2. **Hệ mã hóa cơ mặt FACS — Ekman & Friesen (1978):** Action Units (AU1/4/6/12/15/20) mô tả chuyển động cơ mặt tại `t_now` — **không đọc suy nghĩ, không phát hiện dối trá, không định đoạt đạo đức** (đồng nhất với cảnh báo *Tâm Tướng Thiên*: *"喜怒不形於色... 奸亦有之"*).
3. **Tỷ lệ ngón tay 2D:4D — Hönekopp & Watson (2010), *Am. J. Hum. Biol.*:** Khác biệt giới tính ở tay phải rõ hơn tay trái; độ tin cậy khi người dùng tự đo chỉ đạt **~46%** so với đo chuẩn; độ không đồng nhất giữa các mẫu cao nên **không dùng làm kết luận cá nhân cứng**.
4. **Dấu vân tay & chỉ tay — Francis Galton (1892, Gutenberg `#36979`):** Phân bố 5.000 ngón chuẩn là `Arch 6,5% · Loop 67,5% · Whorl 26,0%`; nếp gấp chỉ tay chỉ là nếp co duỗi cơ học; *"No indications of temperament, character, or ability are to be found in finger marks."*

## 3. Khóa bảo mật Zero-Storage (`engine/nhan_tuong/privacy.py`)

- **Chế độ ưu tiên (SVG / không cần ảnh):** Không có byte ảnh nào rời thiết bị người dùng.
- **Chế độ gửi ảnh (opt-in):**
  - Giới hạn `5 MB` / ảnh, kiểm tra `magic bytes` JPEG/PNG/WebP và `MAX_IMAGE_PIXELS` (chống bom giải nén).
  - Nạp vào `bytearray` trong `EphemeralImageBuffer`; ngay khi trích xong số đo hình học thô, ghi đè `0x00` toàn bộ buffer trong khối `finally`.
  - **Không ghi ổ đĩa, không ghi SQLite, không ghi log, không lưu vector sinh trắc định danh** và không trả cả mã băm nhận diện của ảnh sinh trắc.
  - Mọi phản hồi phân tích gắn header HTTP `Cache-Control: no-store`.
  - Trả kèm biên nhận `ZeroStorageReceipt` minh bạch: `bytes_received`, `bytes_zeroized: true`, `storage_persisted: false`, `biometric_vector_persisted: false`, `ephemeral_mode: "RAM_ONLY_DISCARDED"`.

## 4. Rào chắn đạo đức & pháp lý
- Không chấm điểm "đẹp/xấu", không gắn nhãn sang hèn hay thiên tài từ hình thể.
- Không chẩn đoán bệnh, không dự báo tuổi thọ hay biến cố giàu nghèo (Iron Rule #9).
- Mọi kết quả khép về câu hỏi thực hành tự quán sát tại `t_now` (*Mệnh là động từ* — Iron Rule #8).
