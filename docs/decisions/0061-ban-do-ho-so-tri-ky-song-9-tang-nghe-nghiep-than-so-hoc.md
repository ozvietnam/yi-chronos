# ADR-0061: Bản đồ Hồ sơ Bạn Tri Kỷ Sống 9 Tầng — Chuyên sâu Nghề nghiệp Nội tâm, Họ tên Thần Số Học & Bồi đắp Liên tục

- **Ngày:** 2027-01-02
- **Người/AI quyết:** Điều phối `yi-chronos` (kế thừa trực tiếp `ADR-0060`)
- **Trạng thái:** **đã chốt** (đợt P0 độc lập `A ∩ B = ∅`: triển khai composable, thẻ UI bồi đắp 9 tầng, kiểm thử tự động & tài liệu quyết định; nối route máy chủ và gắn vào màn hình chính thực hiện ở PR tích hợp tiếp theo)
- **Nền tảng kế thừa:** `ADR-0040` (giờ Mặt Trời thật theo kinh độ), `ADR-0047` (hành trình ba nấc), `ADR-0052` (mặt tiền đời thường Tầng 1), `ADR-0058` (phân làn song song `A ∩ B = ∅` & bảng màu giấy dó `0` tím AI), `ADR-0060` (lăng kính 4 độ tuổi × 2 giới tính & khay một chạm)
- **Phạm vi đợt này:**
  - `client/webapp/src/composables/useSoulmateProfile.js`
  - `client/webapp/src/components/TriKyContextCard.vue`
  - `client/webapp/src/components/TriKyContextCard.test.js`
  - `docs/decisions/0061-ban-do-ho-so-tri-ky-song-9-tang-nghe-nghiep-than-so-hoc.md`

## Bối cảnh
Sau `ADR-0060`, trải nghiệm ban đầu đã chạm đúng độ tuổi và giới tính, nhưng hệ thống vẫn thiếu một mạch bồi đắp thống nhất để người đọc dần chia sẻ thêm bối cảnh sống mà không bị ngợp bởi biểu mẫu dài:
1. Chưa có chỉ mục rõ ràng cho **9 tầng hiểu biết** (từ ngày giờ sinh, họ tên, nơi sống, công việc tới nỗi trăn trở, ứng nghiệm, mạng lưới quan hệ, nhịp sinh học và nhật ký).
2. Nghề nghiệp hiện chưa được tách theo **6 vị thế × 6 nhóm ngành Ngũ hành** để đổi giọng đọc sát đúng đời sống làm việc.
3. Họ tên khai sinh / tên thường gọi chưa tự nối sang `POST /api/than-so/cast` để hợp lưu chỉ số Thần Số Học với nhịp năm 2027.
4. Dữ liệu Tầng 8 (giấc ngủ, năng lượng, sắc diện tại máy) cần hợp đồng chặt phi định danh (`nt-layer8-v1`) để tuyệt đối không lưu hoặc gửi ảnh, âm thanh hay đặc trưng sinh trắc lên máy chủ.

## Các phương án đã cân nhắc
- **A. Mở một biểu mẫu dài hỏi đủ 9 tầng ngay khi tạo hồ sơ.**
  Loại vì tạo ma sát lớn, làm rơi người dùng mới trên màn hình nhỏ và trái tinh thần *"trao lợi lạc trước, hỏi nhỏ sau"*.
- **B. Sửa trực tiếp đồng thời `api/auth.py`, `api/main.py`, `App.vue`, `TrangChu.vue`, `TrangHoiTuPanel.vue`, `YiHermesChat.vue`.**
  Loại cho đợt đầu vì chồng chéo tệp với nhiều nhánh đang mở; cần khóa trước tầng hợp đồng dữ liệu và giao diện độc lập.
- **C. Chuẩn hóa bản đồ 9 tầng theo hướng cộng thêm an toàn (`layers_json`), dựng trước `useSoulmateProfile.js` + `TriKyContextCard.vue` + kiểm thử khóa hợp đồng.**
  Chọn phương án này.

## Quyết định

### 1. Tầm nhìn: Từ công cụ tra lá số → Người Bạn Tri Kỷ Sống
Mỗi lần người dùng ghé trang, hệ thống trao góc nhìn sát sườn trước, rồi chỉ gợi mở **đúng 1 câu hỏi nhỏ còn khuyết** kèm 1 dòng lợi lạc (`"Mở ra: ..."`), nút **`Để sau`** và thanh tiến độ **`Độ thấu hiểu Tri Kỷ %`**.

### 2. Chín tầng hồ sơ Tri Kỷ đồng tâm
| Tầng | Mã tầng | Nội dung chính | Giá trị mở ra |
| :---: | :--- | :--- | :--- |
| 1 | `identity_birth` | Giới tính, ngày/tháng/năm/giờ sinh | Dựng đúng khung Tử Vi, Bát Tự, Hà Lạc, Thái Ất và lăng kính `4 độ tuổi × 2 giới tính`. |
| 2 | `full_name` | `full_birth_name`, `current_name` | Gọi `POST /api/than-so/cast` (Pythagoras + Chaldean), xem độ vênh nội tâm/vỏ bọc & Năm Cá Nhân 2027. |
| 3 | `location` | `birth_place`, `living_city` | Chuẩn hóa giờ Mặt Trời thật theo kinh độ và gợi mở phương vị sinh hoạt hợp dụng thần. |
| 4 | `career` | `6 vị thế` × `6 nhóm ngành Ngũ hành` | Đổi lời đọc sang ngôn ngữ nội tâm nghề nghiệp và vai trò sinh lộc (*mở đường / giữ kho / cố vấn*). |
| 5 | `dilemma` | `active_dilemma` (6 lựa chọn có hạn chót) | Nối sang Mai Hoa, Lục Hào, Kỳ Môn, Trạch Nhật khi cân nhắc quyết định quan trọng. |
| 6 | `calibration` | Dấu mốc ứng nghiệm (`dung` / `chua_khop`) | Khóa độ chuẩn giờ sinh và nhớ mạch ứng thật qua `POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem`. |
| 7 | `circle` | Người thương & cộng sự | Đối chiếu phối hợp tính cách cùng `user_persons` và `POST /api/than-so/compatibility`. |
| 8 | `body_mirror` | Nhịp ngủ, năng lượng & tóm tắt tại máy | Hợp đồng `nt-layer8-v1` (7 trường phi định danh, **`0` byte ảnh/âm thanh lên máy chủ**). |
| 9 | `journal` | Không gian sống & nhật ký tỉnh thức | Giữ mạch chuyện qua từng lần quay lại (**Tâm chuyển Mệnh — Trung Đạo**). |

Danh mục chuẩn cho Tầng 4 & Tầng 5 trên giao diện:
- **6 vị thế (`CAREER_ROLES`):** `chu_dn`, `quan_ly`, `chuyen_gia`, `nhan_vien`, `sinh_vien`, `tu_do` (khi nối sang engine backend có thể ánh xạ alias nếu cần).
- **6 nhóm ngành (`CAREER_INDUSTRIES`):** `thuong_mai_xnk`, `tai_chinh_bds`, `cong_nghe_sx`, `y_duoc_giao_duc`, `nghe_thuat_tt`, `dich_vu_doi_song`.
- **6 nỗi trăn trở (`ACTIVE_DILEMMAS`):** `ky_hop_dong`, `hun_von`, `doi_viec`, `mua_nha`, `tinh_cam`, `can_pin`.

### 3. Kiến trúc dữ liệu cộng thêm an toàn (`idempotent additive`)
- **Backend (đợt tích hợp tiếp theo):** thêm cột `layers_json TEXT DEFAULT '{}'` vào bảng `user_persons` (`api/auth.py`, giữ nguyên dữ liệu cũ) và mở cổng `PATCH /api/auth/my/persons/{id}/layer` cô lập chặt theo `user_id` (tái sử dụng triết lý đa tầng từ `engine/yi_hermes/persons.py`).
- **Hợp đồng Tầng 8 (`nt-layer8-v1`):** chỉ nhận đúng 7 trường phi định danh: `schema`, `sleep_band`, `energy_level`, `mirror_present`, `battery_status`, `battery_pct`, `updated_at`. Chặn mọi chuỗi media/sinh trắc (`data:image/`, `data:audio/`, `base64`, `embedding`, `landmark`, `faceprint`, `voiceprint`, `minutiae`) **trước** khi cắt độ dài.
- **Frontend (đợt này):** `useSoulmateProfile.js` kiểm whitelist theo tầng, chuẩn hóa `NFC`, chặn `__proto__`/`constructor`/`prototype`, giới hạn `4096` byte UTF-8 thật (kể cả Tầng 8), gửi `PATCH /api/auth/my/persons/{id}/layer` khi đã đăng nhập và tự fallback lưu cô lập theo người dùng (`yi_soulmate_layers_v1:user:<userId>:<personId>`, chỉ giữ in-memory nếu thiếu `userId`/`personId`, hoặc `yi_soulmate_layers_v1:guest` cho khách vãng lai; kèm `clearSoulmateSessionState()` cho lúc đăng xuất). `TriKyContextCard.vue` mở sẵn slot `#layer8` để nhúng thẳng `Tang8BatteryAlertCard.vue` mà không sửa chéo tệp.

### 4. Phân công 6 cánh quân (`A ∩ B = ∅`)
- **`yi-chronos`:** hợp nhất các PR nền, mở `user_persons.layers_json` và `PATCH /api/auth/my/persons/{id}/layer`, hoàn thiện `useSoulmateProfile.js`, `TriKyContextCard.vue`, hợp lưu `/api/than-so/cast` vào trang chủ/hội tụ và chip xác nhận lưu ngữ cảnh trong `YiHermesChat.vue`.
- **`yi-tu-vi`:** bộ dịch nội tâm nghề nghiệp (`6 vị thế × 6 nhóm ngành`) cho lớp chuyển hóa ngôn ngữ và `BonTheKetQua.vue`.
- **`yi-bat-tu`:** nối ngữ cảnh nghề nghiệp × Dụng Thần, họ tên Thần Số Học (`Pythagoras` + `Chaldean`, Năm Cá Nhân 2027) và `active_dilemma` sang Mai Hoa / Lục Hào / Kỳ Môn / Trạch Nhật.
- **`yi-nhan-tuong`:** dựng Tầng 8 (`Tang8BatteryAlertCard.vue` + hợp đồng `nt-layer8-v1` không gửi ảnh) cảnh báo sớm khi vận năm mở nhưng bình pin thần khí đang hao.
- **`oz-tech-radar`:** chuẩn hóa ánh xạ Ngũ hành ngành nghề hiện đại 2027 và chỉ mục sách gốc.
- **`oz-kiem-dinh`:** kiểm thử sống trình duyệt toàn trình bồi đắp 9 tầng (từ ngày sinh → họ tên Thần Số Học → nghề nghiệp → quay lại vẫn giữ mạch chuyện).

## Vì sao ⭐
- **Không gây ngợp nhưng vẫn tích lũy sâu:** chỉ hỏi 1 câu nhỏ còn khuyết kèm lợi lạc rõ ràng và luôn tôn trọng nút `Để sau`.
- **An toàn quyền riêng tư từ gốc:** whitelist chặt ở client, chặn sinh trắc/ảnh tại Tầng 8 và cô lập `user_id` khi nối API máy chủ.
- **Tương thích mượt khi làm song song:** mọi nhánh độc lập triển khai và kiểm chứng trước, `TriKyContextCard.vue` tương thích ngay cả trước lẫn sau khi `PATCH /api/auth/my/persons/{id}/layer` và `Tang8BatteryAlertCard.vue` được gộp.

## Hệ quả
- **Được:**
  - Hợp đồng 9 tầng rõ ràng, kiểm thử tự động khóa chặt `%` tiến độ, `Để sau`, whitelist, chặn `__proto__`, hợp đồng Tầng 8 `nt-layer8-v1`, fallback `404`/`405` và xử lý `429` Thần Số Học.
  - Thẻ giao diện ấm áp theo chất liệu giấy/sơn mài (`--read-*`), `0` tím AI, `0` `v-html`, vùng chạm tối thiểu `44px`.
- **Mất / đánh đổi:**
  - Trước khi route `PATCH /api/auth/my/persons/{id}/layer` gộp xong, dữ liệu đăng nhập tạm lưu trên `localStorage` của thiết bị (`persisted: "local"`).
  - Trong đợt PR này, thẻ `TriKyContextCard.vue` chưa gắn trực tiếp vào `TrangChu.vue` hay `TrangHoiTuPanel.vue` để giữ `0` xung đột hợp nhất.
- **Ảnh hưởng tới:** lộ trình tích hợp `api/auth.py`, `TrangChu.vue`, `TrangHoiTuPanel.vue`, `YiHermesChat.vue` và các module Tầng 4 / Tầng 8 ở đợt tiếp theo.
