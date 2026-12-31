# Báo cáo 28 — Nghiệm thu kệ sách cân xứng `14/14` (`7` Đông – `7` Tây · `313` tr A5 · `9.390.309 B`) & Live `390×844`

> **Cột mốc:** Viện Nhân Tướng Thực Chứng (`decisions/0051`) hoàn tất **`88/88` PR gộp** với bộ **14/14 ấn phẩm phạm vi công cộng trước năm `1912`** (**`7` Á Đông + `7` Phương Tây 1817–1900** = **`313` trang A5 · `9.390.309 B` · `137` chuyên khảo**), **14 thành phần giao diện tương tác**, và **4 sơ đồ giải phẫu SVG**.

## 1. Hoàn thiện bộ đôi `#858`, `#860`, `#861` & Đợt 95

- **Báo cáo `27` (`#858`):** Xác minh trực tiếp `13/13` tệp PDF sống `HTTP 200` khớp chính xác từng byte (`9.088.760 B`).
- **Thẻ `WhorlOddsExplorer.vue` (`#860`):** Biểu đồ cột tương tác `0 → 10` hoa tay tính từ tỷ lệ chuẩn Galton (1892, `N = 5.000`, vân xoáy `26,0%`), tương phản WCAG AA `>= 6,08:1` cả 3 giao diện (`sepia`, `dark`, `paper`), gắn mặc định đóng dưới Kênh (c).
- **Ấn phẩm #14 — *G.-B. Duchenne de Boulogne (1862)* (`#861`, nối ở `#870` `47226fc49`):** Song ngữ Pháp–Việt `6` chương (`9` tr A5 · `301.549 B` · `6` chuyên khảo), ghi nhận tường minh vào `Dockerfile`, `.dockerignore` (tuyệt đối không dùng glob `nhan-tuong-*.pdf`), `tests/test_published_pdf_embedded.py` (`59` PDF Docker sau `#885`, `61` PDF Docker sau `#888`).

## 2. Bằng chứng nghiệm thu trực tiếp `https://kinhdich.online` (`390×844`, `no-cache`)

Kiểm tra bằng trình duyệt thật ngày `2026-12-31` (`final_step_183.png`):
- **Nút vàng `Phân tích: Hình < Khí < Thần < Tâm`:** **ĐẠT** — nằm gọn trên **`1` dòng duy nhất** (`320 × 38 px`, không rớt chữ `Tâm`).
- **Ngăn `SelfieDistanceLens`:** **ĐẠT** — `30 cm` (`+29,7%`) → bấm `1,5 m (chuẩn)` (`0,0% (chuẩn)`), nhãn SVG `"Mũi: 0,0% (chuẩn)"` chính giữa, **không cắt chữ**.
- **Ngăn `FingerRatioExplorer` (dưới Kênh (b)):** **ĐẠT** — `84,15%` chồng lấp, tắt hộp kiểm tự đo cập nhật `0,46% → 1,00%`.
- **Tràn ngang / console / thuật ngữ cấm:** **ĐẠT** — `0` tràn ngang, `0` lỗi console, `0` thuật ngữ cấm trên toàn DOM.
