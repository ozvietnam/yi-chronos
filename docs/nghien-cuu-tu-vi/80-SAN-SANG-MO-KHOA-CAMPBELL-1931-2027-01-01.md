# 80. Kế Hoạch Sẵn Sàng Mở Khóa *Florence Campbell 1931* Đúng Mốc `2027-01-01T00:00:00Z`

> **CẢNH BÁO PHÁP LÝ P0:** Hôm nay (`2026-12-31`), tác phẩm *Your Days Are Numbered* (Florence Campbell, Ph.D., xuất bản `1931`) **VẪN ĐANG KHÓA CỨNG** theo cổng tự động `scripts/check_campbell_1931_gate.py`. Tệp này **KHÔNG** trích dẫn nguyên văn, **KHÔNG** mở quyền thương mại và **KHÔNG** bật bất kỳ cờ phát hành nào trước đúng thời điểm **`2027-01-01T00:00:00Z`** (tức `07:00:00` ngày `01/01/2027` theo giờ Việt Nam `UTC+7`).

---

## 1. Trạng thái cổng kiểm bản quyền hiện tại (`2026-12-31`)

- Lệnh kiểm tra chuẩn: `PYTHONPATH=. .venv/bin/python3 scripts/check_campbell_1931_gate.py --json`
- Kết quả đo thực tế ngày `2026-12-31`: **`locked_clean`** (`unlock_at = 2027-01-01T00:00:00Z`, `scanned = 134`, `violations = 0`).
- Bộ kiểm khóa tự động: `tests/test_campbell_1931_gate.py` (**`7/7 passed`**).
- Ranh giới **Phạm Vi Công Cộng** (Public Domain — hết thời hạn bảo hộ bản quyền theo luật bản quyền Hoa Kỳ cho ấn phẩm xuất bản năm `1931`, sau tròn `95` năm lịch dương `1931 + 95 = 2026`, bước sang `01/01/2027`): chỉ áp dụng cho **ấn bản gốc năm `1931`**, tuyệt đối **không** áp dụng cho các bản tái bản, biên tập, hoặc chú giải có bản quyền phát sinh sau `1931`.

## 2. Danh mục 6 bước bắt buộc NGAY SAU `2027-01-01T00:00:00Z`

1. **Chạy cổng tự động xác nhận chuyển trạng thái (`UTC`):**
   - Chạy `python3 scripts/check_campbell_1931_gate.py --json` và lưu bằng chứng trả về trạng thái `allowed` (tuyệt đối không dùng `--as-of` giả lập để bỏ qua khóa).
2. **Xác minh provenance (xuất xứ ấn bản gốc `1931`):**
   - Kiểm tra trực tiếp trang bản quyền/năm in `1931` của nguồn lưu trữ nội bộ trước khi gắn nhãn `PUBLIC-DOMAIN`.
   - Loại bỏ mọi lời tựa, phụ lục hoặc đoạn hiệu đính của các bản tái bản sau `1931` (nếu có).
3. **Phục dựng & biên dịch trung thực sang tiếng Việt:**
   - Soạn ấn bản PDF A4 tràn lề theo chuẩn đã hoàn thiện ở `38+` ấn phẩm trước: `Be Vietnam Pro` + `Arial` (mũi tên), `pandoc --sandbox --embed-resources`, `_blocked_url_fetcher` chỉ nhận `data:`, `0` ký tự lạ/`LastResort`/`Times`, kiểm khoảng cách chữ sau in đậm bằng `rawdict >= 1,0 pt`.
   - Giữ ngôn ngữ học thuật tôn trọng tác giả cổ điển và đương đại (*kinh nghiệm tham chiếu*, không khẳng định phán định số phận cứng).
4. **Kiểm định toán học & thực chứng độc lập (tách khỏi lời bình):**
   - Kiểm chứng phân phối xác suất của bảng quy đổi chữ cái sang số **`1..9`** (thường gọi là *Inclusion Table* — bảng tần suất xuất hiện 9 chữ số trong họ tên).
   - So sánh với phân phối nền **đều `1/9 ≈ 11,11%`** và phân phối thật của tần suất chữ cái tiếng Anh / tiếng Việt (kiểm định $\chi^2$ — chi-bình phương — và *permutation test* hoán vị) để tách bạch con số lệch do cấu trúc ngôn ngữ tự nhiên khỏi ý nghĩa suy diễn.
   - Đối chiếu cấu trúc số học `1..9` với *Cheiro* (ấn bản `1897` / `1926` thuộc phạm vi công cộng), *Balliett* (`1908`), và *Hệ Từ Đại Diễn* (`50` dùng `49`, *Lạc Thư* cửu cung).
5. **Chống rò rỉ dữ liệu & hiệu ứng *Barnum* (tự gán đúng cho mình):**
   - Không đưa họ tên/ngày sinh người thật vào ví dụ kiểm chứng.
   - Mọi thẻ diễn giải phải nêu rõ tần suất nền (base rate) và điều kiện phản bác trước khi xuất hiện trên giao diện người dùng.
6. **Kiểm toán độc lập & phát hành Chế độ A:**
   - Mở PR riêng trên nhánh `agy/...`, cập nhật `Dockerfile` (tên tường minh, không dùng glob) và `tests/test_published_pdf_embedded.py`.
   - Chỉ gộp thủ công sau khi `oz-pr-auditor` báo `ĐẠT` và CI `Webapp (test + build) + cổng kiểm tra API` báo `COMPLETED / SUCCESS`.

## 3. Rủi ro cần tránh (Bài học từ 38 ấn phẩm trước)

- Không chép nhầm regex gom in đậm xuyên cặp (`r"\*\*\s+([^\n*]{1,40}?)\*\*"`) từng gây dính chữ sau `</strong>`.
- Không để chữ Hán hoặc ký hiệu kỹ thuật (`PUBLIC-DOMAIN` trong ngoặc backtick, đường dẫn máy, `ADR-`, `founder`) trên bìa hay thân PDF.
- Nếu chạy trên tệp dài có nhiều `###`, lọc đoạn văn `> 110` ký tự khỏi thẻ tiêu đề để Mục lục gọn trong 1 trang (kinh nghiệm từ Đợt 239).
- Theo dõi số lớp `COPY`/`RUN`/`ADD` của `Dockerfile` (hiện ở mức ~`90` lớp sau `#867`, trần Docker `127`); nên gom nhiều tệp tên tường minh vào ít lệnh `COPY` hơn khi bổ sung đợt lớn.

---

*Ghi chú: Chuyên khảo này chỉ là tài liệu chuẩn bị kỹ thuật và pháp lý không chứa bất kỳ đoạn nguyên văn nào của ấn phẩm đang khóa.*
