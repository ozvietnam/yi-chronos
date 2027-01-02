# ADR-0062: Dòng chảy tri kỷ đọc chậm tự nhiên — không khung chat, không gọi LLM ở lớp cầu nối, không xu

- **Ngày:** 2027-01-02
- **Người/AI quyết:** Điều phối `yi-chronos` (Phần A — dựng lõi tất định và nếp gấp giấy độc lập để không xung đột các nhánh giao diện đang mở)
- **Trạng thái:** **đã chốt** (triển khai lõi `useSoulmateCadence.js`, `InlineStoryBridge.vue`, bộ kiểm thử và tài liệu quyết định; việc gắn trực tiếp vào các màn hình chính thực hiện ở các đợt PR nối tiếp)
- **Nền tảng kế thừa:** `ADR-0047` (hành trình ba nấc), `ADR-0052` (mặt tiền đời thường Tầng 1), `ADR-0057` (Phòng Tự Soi cục bộ không lưu ảnh), `ADR-0058` (phân vùng tệp song song `A ∩ B = ∅` và hệ màu giấy dó), `ADR-0059` (gọn một khu Vận 2027 và ẩn giá khỏi màn đọc), `ADR-0060` (đặt cái tôi lên trước theo giai đoạn đời và giới tính)
- **Phạm vi Phần A:** `client/webapp/src/composables/useSoulmateCadence.js`, `client/webapp/src/components/InlineStoryBridge.vue`, `client/webapp/src/components/InlineStoryBridge.test.js`, `docs/decisions/0062-dong-chay-tri-ky-doc-cham-tu-nhien-0-chat-0-llm-0-xu.md`

## Bối cảnh
Sau khi đã đặt được lăng kính độ tuổi/giới tính và ẩn bảng giá khỏi màn đọc (`ADR-0059`, `ADR-0060`), trải nghiệm nối giữa các tầng đọc vẫn cần một cách hỏi thông tin tự nhiên hơn:
1. **Hộp thoại chat hay biểu mẫu dài làm đứt mạch đọc chậm:** người đọc vào để hiểu mình và chiêm nghiệm nhịp sống, không phải để trả lời một chuỗi câu hỏi dồn dập hoặc mở bong bóng hội thoại nổi che chữ.
2. **Độ trễ và chi phí không đáng có khi mới bắt đầu:** các phản hồi đồng cảm ngắn ngay sau khi người dùng nhập tên, chọn nghề hay gật đầu tâm giao hoàn toàn xử lý được bằng quy tắc cố định dưới `30ms`, không cần chờ mạng hay gọi mô hình ngôn ngữ lớn.
3. **Lằn ranh thương mại trên màn đọc:** mọi chữ hoặc biểu tượng tiền ảo chen giữa đoạn đọc tâm sự đều làm gãy sự tin cậy và cảm giác an tâm như đang đọc một trang sách in ấm áp.

## Các phương án đã cân nhắc
- **A. Mở thêm bong bóng chat cố định góc màn hình để hỏi lần lượt tên gọi, nghề nghiệp và mối bận tâm.**
  Loại vì che vùng đọc trên điện thoại (`360px`), kéo độ trễ mạng, tốn chi phí suy luận và phá không khí đọc sách chậm.
- **B. Sửa trực tiếp vào `App.vue`, `UserBadge.vue`, `TrangChu.vue`, `TrangHoiTuPanel.vue`, `YiHermesChat.vue` ngay trong một PR lớn.**
  Loại vì chồng vùng tệp với các PR giao diện khác đang chạy song song, khó kiểm toán và tăng nguy cơ xung đột hợp nhất.
- **C. Áp dụng Nguyên tắc Ba Không và tách riêng 4 tệp lõi mới (`A ∩ B = ∅`) làm nền dùng chung cho 6 cánh quân.**
  Chọn phương án này.

## Quyết định

### 1. Nguyên tắc Ba Không ở lớp cầu nối mạch đọc
- **0 khung chat / 0 bong bóng nổi:** cầu nối được thiết kế như một nếp gấp giấy nằm yên giữa dòng chữ đọc (`position: relative`), không cố định đè nội dung.
- **0 gọi LLM / 0 mạng tại lớp cầu nối (`< 30ms`):** toàn bộ câu đồng cảm phản hồi sau thao tác chạm (`buildDeterministicBridgeEcho`) chạy thuần bộ nhớ, tức thời và tất định.
- **0 tiền ảo trên mạch đọc:** không xuất hiện chữ hay biểu tượng xu, bảng giá hay lời mời thanh toán trong `InlineStoryBridge.vue`.

### 2. Bốn Nhịp Cầu Nối Tâm Tình (`CADENCE_BEATS`) và giới hạn nhịp thở
Mỗi lượt đọc chỉ hiển thị **tối đa 2 cầu nối** (`pickActiveBridges` với `MAX_VISIBLE_BRIDGES = 2`), luôn tôn trọng nút **"Để lúc khác"** (`CADENCE_DEFER_KEY`) và bỏ qua nhịp đã hoàn tất:

| Nhịp (`beatId`) | Vùng tầng | Tương tác chính | Phản hồi tất định / điểm nối |
| :--- | :--- | :--- | :--- |
| `beat_1_name` | Tầng 1 → Tầng 2 | Nhập `[Họ tên khai sinh]` và `[Tên thường gọi]` | Phản hồi tức thời `< 30ms`; dựng sẵn payload cho `POST /api/than-so/cast` (ánh xạ `full_birth_name → name`, `current_name`, `target_year: 2027`, không gọi LLM) để mở *Khát Tâm vs Nhân Cách*, tên bù khuyết và *Năm Cá Nhân 2027*; kèm lối `"Chưa rõ giờ sinh"` |
| `beat_2_career_place` | Tầng 2 → Tầng 3 & Tầng 4 (`6×6`) | Chọn 1 chạm `1/6` vị thế × `1/6` ngành Ngũ hành + Tỉnh/Thành | Sinh ngay câu đồng cảm sát nội tâm nghề cho đủ `36` tổ hợp (`< 5ms`) và lưu kèm nơi ở |
| `beat_3_dilemma_check` | Tầng 5 & Tầng 6 | 2 nút `[Đúng với mình]` / `[Chuyện mình hơi khác]` + 6 thẻ tâm sự đời thực (`mo_rong_lam_an`, `doi_viec`, `giu_an_toan_tien`, `go_khuc_mac_tinh_cam`, `huong_di_con_cai`, `hoi_phuc_nang_luong`) | Xác nhận cảm nhận thật và gợi một bước cân nhắc ngắn, không phán đoán vận mệnh |
| `beat_4_season_return` | Tầng 7, 8 & 9 | Lời mời đầu tháng Âm lịch (24 Tiết Khí) | Mở lối thêm hồ sơ người thương (Gia Đạo), nối `Phòng Tự Soi` cục bộ 0-lưu-ảnh, và giữ 1 dòng chiêm nghiệm Khe Tỉnh Thức |

### 3. Chuẩn giao diện, an toàn tĩnh và khả năng tiếp cận
- Chỉ dùng biến màu `--read-*` để đồng bộ cả 3 cảnh đọc (`paper`, `sepia`, `dark`), **0 màu tím AI**, **0 `v-html`**, **0 `new RegExp(`**.
- Mọi nút, chip, ô nhập và hộp chọn đạt vùng chạm tối thiểu `min-height: 44px`, co giãn sạch trên điện thoại (`360px`), tôn trọng `prefers-reduced-motion`.
- Vùng câu đồng cảm gắn `role="status"` và `aria-live="polite"`; mọi nhóm chip dùng `aria-pressed`; nút `"Để lúc khác"` có `aria-label` rõ nghĩa.
- Nếp gấp giấy tách bạch sự kiện chọn nháp (`bridge-change`), xác nhận hoàn tất (`bridge-submit`), tạm gác (`bridge-defer`), và các lối điều hướng (`bridge-open-mirror`, `bridge-open-family`, `bridge-open-tim-gio-sinh`). Trạng thái `"Để lúc khác"` cô lập theo phân mảnh tài khoản/hồ sơ (`yi.soulmate-cadence.deferred.v1:user:<userId>:<personKey>`, khách `:guest`, đăng nhập thiếu khóa chỉ giữ in-memory), lọc whitelist theo 4 nhịp và dọn sạch bằng `clearSoulmateCadenceState()` khi đăng xuất. Toàn bộ bảng tra dùng đối tượng không nguyên mẫu (`Object.create(null)` + `Object.hasOwn`) và `buildThanSoCastPayload` chỉ sinh payload khi có `full_birth_name` + `birth_date` ISO `YYYY-MM-DD`, kẹp `target_year` trong `[1900, 2100]`.

### 4. Phân công 6 cánh quân độc lập (`A ∩ B = ∅`)
- **Cánh 1 — Phần A (đợt PR này):** Dựng lõi `useSoulmateCadence.js`, nếp gấp giấy `InlineStoryBridge.vue`, kiểm thử `InlineStoryBridge.test.js` và tài liệu `ADR-0062` — 0 sửa tệp cũ.
- **Cánh 2 — Lớp dữ liệu hồ sơ & backend đồng hành:** Nối lưu tên gọi, vai trò, ngành nghề và tùy chọn 24 Tiết Khí vào hợp đồng backend tương ứng (giữ nguyên tách bạch dữ liệu cá nhân).
- **Cánh 3 — Tích hợp Tầng 1 → Tầng 2:** Gắn `beat_1_name` ngay sau đoạn Bản Sắc Cốt Khí, nối thẳng `POST /api/than-so/cast` khi người đọc lưu tên.
- **Cánh 4 — Tích hợp Tầng 3 & Tầng 4 (`6×6`):** Gắn `beat_2_career_place` vào mạch Công Việc 2027 và nơi ở để đồng bộ câu chuyện nghề thật.
- **Cánh 5 — Tích hợp Tầng 5 & Tầng 6:** Gắn `beat_3_dilemma_check` cuối mỗi mục đọc và khu Vận 2027 để gom 2 nút gật đầu tâm giao cùng 6 thẻ tâm sự.
- **Cánh 6 — Tích hợp Tầng 7, 8 & 9:** Gắn `beat_4_season_return` ở phần lần ghé sau, nối lối sang Gia Đạo, `Phòng Tự Soi` không lưu ảnh và lịch 24 Tiết Khí.

## Vì sao ⭐
- **Giữ trọn cảm giác đọc chậm ấm áp:** câu hỏi xuất hiện như một nếp gấp giấy đúng lúc và tự thu gọn khi người đọc chọn `"Để lúc khác"`.
- **Phản hồi tức thời, không tốn suy luận thừa:** `36` cặp vị thế × ngành và `6` thẻ tâm sự đều cho câu đồng cảm đời thường dưới `5ms` mà không gọi mạng.
- **Dễ phối hợp song song, không đụng tệp nóng:** chỉ tạo 4 tệp mới giúp cả đội triển khai nối tầng an toàn trên các nhánh độc lập.

## Hệ quả
- **Được:**
  - Có sẵn 1 composable và 1 component chuẩn hóa cho 4 nhịp cầu nối, kèm bộ kiểm thử kiểm tra giới hạn `<= 2`, nút `"Để lúc khác"`, đủ `36` cặp vị thế × ngành, `6` thẻ tâm sự, tốc độ `< 30ms`, `0` gọi mạng và các khóa tĩnh về thẩm mỹ / tiếp cận.
  - Chuẩn hóa hợp đồng payload gửi `POST /api/than-so/cast` khớp trường thực tế của máy chủ (`name`, `birth_date`, `current_name`, `target_year`, `name_order`).
- **Mất / đánh đổi:**
  - Ở Phần A, `InlineStoryBridge.vue` chưa tự động gắn vào màn hình chính; các cánh tích hợp kế tiếp sẽ nối sự kiện `bridge-submit` tới lưu trữ hồ sơ và gọi `POST /api/than-so/cast`.
  - Câu đồng cảm tất định không cá nhân hóa sâu như bài luận đầy đủ, nhưng hoàn thành đúng vai trò giữ nhịp lắng nghe tức thời mà không gây trễ hay phán đoán.
- **Ảnh hưởng tới:** lộ trình tích hợp kế tiếp cho màn đọc chính, khu Bản Sắc / Thần Số, khu Công Việc 2027, khu Vận 2027, Gia Đạo và `Phòng Tự Soi`.
