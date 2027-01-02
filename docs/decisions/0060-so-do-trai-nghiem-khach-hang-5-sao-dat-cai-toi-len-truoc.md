# ADR-0060: Sơ đồ trải nghiệm khách hàng 5 sao — đặt "cái tôi" lên trước

- **Ngày:** 2027-01-02
- **Người/AI quyết:** Điều phối `yi-chronos` (đợt P0 lõi độc lập, tách rời để không xung đột các nhánh giao diện đang mở)
- **Trạng thái:** **đã chốt** (triển khai 2 mảnh lõi độc lập + bộ kiểm thử tự động; tích hợp vào màn hình chính thực hiện ở đợt PR nối tiếp)
- **Nền tảng kế thừa:** `ADR-0040` (đồng hồ lịch sử & kinh độ tỉnh sinh), `ADR-0047` (hành trình ba nấc), `ADR-0052` (mặt tiền đời thường Tầng 1), `ADR-0058` (quy chuẩn song song `A ∩ B = ∅` & bảng màu giấy dó `0` tím AI)
- **Phạm vi đợt này:** `client/webapp/src/composables/useLifeStageGenderLens.js`, `client/webapp/src/components/KhayMotCham.vue`, `client/webapp/src/components/KhayMotCham.test.js`, `docs/decisions/0060-so-do-trai-nghiem-khach-hang-5-sao-dat-cai-toi-len-truoc.md`

## Bối cảnh
Trải nghiệm người mới hiện dễ gặp ba điểm nghẽn:
1. **Dồn câu hỏi và thuật ngữ trước khi chạm tới "cái tôi":** người dùng ở những độ tuổi rất khác nhau đều nhận cùng một thứ tự ưu tiên, làm giảm cảm giác *"đây là góc nhìn dành riêng cho mình"*.
2. **Nguy cơ lẫn lời luận lệch giới tính:** khi trích câu từ cổ thư hoặc kho thẻ đa nguồn, các mệnh đề mang nhãn riêng (`nữ mệnh`, `khắc chồng`, `nam mệnh`, `khắc vợ`...) có thể lọt sang hồ sơ trái giới tính nếu thiếu màng lọc cứng ở tầng hiển thị.
3. **Thu thập thông tin rườm rà và thiếu vòng kiểm chứng nhẹ:** hỏi dồn tỉnh/thành, mối bận tâm và câu phản hồi ngay ở bước đầu gây ngợp trên màn hình nhỏ (`360px`), nhất là với độc giả lớn tuổi cần cỡ chữ thoáng hơn.

## Các phương án đã cân nhắc
- **A. Giữ một bố cục cố định cho mọi độ tuổi và hỏi đủ trường ngay ở hộp thoại đầu.**
  Loại vì tạo ma sát lớn, làm rơi khách trước khi đọc được giá trị đầu tiên và không giải quyết nhu cầu chữ lớn của nhóm `56+`.
- **B. Sửa trực tiếp ngay vào `App.vue`, `TrangChu.vue`, `TrangHoiTuPanel.vue`, `OnboardingModal.vue` và mở API mới.**
  Loại vì chồng vùng tệp với các PR đang mở và không cần thêm API mới khi `POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem` đã có sẵn hợp đồng rõ ràng.
- **C. Dựng trước 2 mảnh lõi độc lập (Lăng kính Giai đoạn đời/Giới tính + Khay 1 chạm Bậc 2–3) kèm kiểm thử tự động, không chạm tệp chung.**
  Chọn phương án này.

## Quyết định

### 1. Lăng kính Giai đoạn đời & Giới tính (`useLifeStageGenderLens.js`)
Áp dụng 4 nhóm tuổi chuẩn và một nhánh dự phòng an toàn khi thiếu ngày sinh hoặc dưới `18` tuổi:

| Nhóm tuổi | Mã `stage` | Nhãn hiển thị | 3 ưu tiên đứng đầu | Cỡ chữ tự đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| `18–25` | `khoi_lap` | *Khởi lập* | Năng lực bẩm sinh · Hướng nghề/học · Rung động & Kết nối | `1.0` (`autoLargeFont: false`) |
| `26–39` | `but_pha` | *Bứt phá & Dựng nghiệp* | Đòn bẩy Sự nghiệp & Tiền bạc 2027 · Chống cạn pin · Bạn đời/Gia đình nhỏ | `1.0` (`autoLargeFont: false`) |
| `40–55` | `giu_co_nghiep` | *Giữ cơ nghiệp & Chuyển giao* | Giữ lộc & Quản trị cộng sự · Gia đạo & Con cái · Sức khỏe chuyển vận | `1.0` (`autoLargeFont: false`) |
| `56+` | `an_hoa` | *An hòa & Dưỡng sinh* | Sức khỏe Đông Y theo mùa · Phúc đức con cháu · Điểm tựa an tâm | **`1.15` (`autoLargeFont: true`, `+15%`)** |
| `< 18` / thiếu | `chung` | *Góc nhìn chung* | Tổng quan nhịp sống · Điểm mạnh tự nhiên · Cân bằng sinh hoạt | `1.0` (`autoLargeFont: false`) |

- **Khóa cứng giới tính (`normalizeGender` + `matchesGenderLens`):** chuẩn hóa Unicode `NFC` + viết thường + chấp nhận alias ngắn (`nam`/`male`/`m`, `nữ`/`nu`/`female`/`f`).
  - Hồ sơ `"nam"`: chặn câu chứa `"nữ mệnh"`, `"phái nữ"`, `"khắc chồng"`, `"tái giá"`, `"đàn bà"`.
  - Hồ sơ `"nữ"`: chặn câu chứa `"nam mệnh"`, `"phái nam"`, `"khắc vợ"`, `"đàn ông"`.
  - Hồ sơ chưa rõ giới tính (`null`): giữ nguyên trung tính, không ẩn nhầm nội dung.
- **5 chip Mối bận tâm số 1 (`CONCERN_CHIPS`) và ánh xạ miền backend (`concernToDomain`):**
  - `su_nghiep` → `su_nghiep`
  - `tien_bac` → `tai_chinh`
  - `tinh_cam` → `tinh_cam_gia_dao`
  - `suc_khoe` → `suc_khoe`
  - `quyet_dinh` → `thoi_diem_phuong_vi`
  - mặc định / không khớp → `tong_quan`

### 2. Khay 1 chạm lũy tiến Bậc 2 & Bậc 3 (`KhayMotCham.vue`)
- **Bậc 2 (tùy biến nhanh trong 1 chạm):**
  - 5 chip *Mối bận tâm số 1* sắp xếp động theo `concernOrder` của lăng kính tuổi, gắn `aria-pressed`, vùng chạm `min-height: 44px`, lưu `localStorage` an toàn trong `try/catch`, phát `update:concern` và gọi `onSavePerson` nếu có.
  - Danh sách chọn *Tỉnh/Thành nơi sinh* gọn (20 giá trị chuẩn đồng bộ với `HolisticTuViPanel.vue`), phục vụ hiệu chỉnh giờ Mặt Trời thật ở tầng sau mà không ép người dùng gõ địa chỉ chi tiết.
- **Bậc 3 (kiểm chứng ứng nghiệm nhẹ):**
  - 2 chip **`Đúng với mình`** (`outcome: "dung"`) và **`Thực tế hơi khác`** (`outcome: "chua_khop"`) nối thẳng `POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem` (giữ `credentials: "include"`, gửi `X-Session-Token` khi đã đăng nhập, **0 PII** — không gửi ngày sinh, tên, tỉnh sinh hay giới tính).
  - Xử lý êm các mã `401`/`403` (mời đăng nhập nếu muốn lưu dài hạn), `503` (cổng kiểm định đang tạm đóng), và lỗi mạng mà không lộ JSON thô hay làm gián đoạn việc đọc.
- **Ngôn ngữ thị giác:** chỉ dùng biến màu `--read-*` để đồng bộ cả 3 cảnh đọc (`paper`, `sepia`, `dark`), **0 màu tím AI**, **0 bảng giá hay thuật ngữ tiền tệ ảo**, tôn trọng `prefers-reduced-motion`, không neo `position: fixed`, co giãn sạch ở bề rộng `360px` (`overflowPx = 0`).

### 3. Hợp đồng tích hợp cho các PR tiếp theo
- Khi các PR màn hình chính gộp xong, nơi nhúng chỉ cần nhập `useLifeStageGenderLens` để sắp xếp thứ tự mục, lọc câu qua `matchesGenderLens`, áp `fontScale` (`1.15` cho nhóm `56+`) khi người dùng chưa chỉnh tay cỡ chữ, và gắn `<KhayMotCham />` bên dưới phần đọc nhanh.
- Không thêm bất kỳ sửa đổi nào lên `App.vue`, `TrangChu.vue`, `TrangHoiTuPanel.vue`, `PheuMoKhoa.vue`, `OnboardingModal.vue`, `BookSourceModal.vue`, `useBookSourceModal.js`, `api/main.py` hoặc `tests/gate_files.txt` trong PR lõi này.

## Vì sao ⭐
- **Chạm đúng nhu cầu cá nhân trước khi mời đi sâu:** mỗi người nhìn thấy đúng thứ tự ưu tiên theo tuổi của mình và tự tinh chỉnh bằng một chạm thay vì điền biểu mẫu dài.
- **Đảm bảo tính nhất quán học thuật và tôn trọng người đọc:** lọc cứng giới tính chặn triệt để lỗi lẫn lời luận cổ thư sang hồ sơ ngược giới; tự gợi ý `+15%` cỡ chữ giúp nhóm `56+` đọc thoải mái ngay từ lần đầu.
- **Tái sử dụng backend sẵn có và bảo vệ quyền riêng tư:** nối thẳng `POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem` với payload phi định danh và xử lý êm mọi trạng thái đăng nhập hoặc cổng `503`.
- **An toàn phối hợp song song:** cô lập 100% thành tệp mới giúp `0` xung đột hợp nhất với các nhánh giao diện khác đang chạy cùng đợt.

## Hệ quả
- **Được:**
  - Hai mảnh lõi sẵn sàng tái sử dụng cho mọi màn hình đọc, kèm kiểm thử bao phủ 4 nhóm tuổi, biên tuổi, chuẩn hóa NFD/NFC, chặn câu lệch giới tính, `aria-pressed`, gọi API thật, xử lý `401`/`503`/mất mạng, `>= 44px`, `0` tím AI và `0` bảng giá.
  - Chuẩn hóa rõ luồng Bậc 1 → Bậc 2 → Bậc 3 để các đợt tích hợp sau bám một hợp đồng thống nhất.
- **Mất / đánh đổi:**
  - Danh sách tỉnh/thành mặc định giữ gọn 20 lựa chọn phổ biến để khớp `HolisticTuViPanel.vue` (chưa bung đủ 63 tỉnh, nhưng vẫn mở prop `provinces` cho nơi nhúng truyền thêm).
  - Trong đợt PR này, `KhayMotCham.vue` chưa tự động gắn vào trang chủ; việc nối trực tiếp vào màn hình chính và `useReadingPrefs().scale` sẽ thực hiện ở PR tích hợp kế tiếp.
  - Phản hồi Bậc 3 của khách chưa đăng nhập không lưu máy chủ (tuân thủ `require_caller` ở backend) và trả lại trạng thái trước kèm lời mời đăng nhập nhẹ.
- **Ảnh hưởng tới:** tầng giao diện tương lai của `TrangChu.vue`, `TrangHoiTuPanel.vue`, các bảng trường phái hiển thị lời cổ thư có yếu tố giới tính và bộ cài đặt cỡ chữ `useReadingPrefs.js`.
