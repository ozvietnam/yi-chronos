# 11 — Kế hoạch nối tiếp Đợt 9 · Đợt 10 · Đợt 11 (`decisions/0051`)

> Sau khi hoàn tất trọn vẹn **Đợt A (PR #294, đã gộp)**, **Đợt B+C (PR #297 — 4 ấn phẩm PDF A5 136 trang, sạch mã máy cả trong SVG nhúng)** và **Đợt D / 6–8 (PR #298 — bất biến ánh sáng/cự ly, ma trận 24 tiết khí, đánh giá `N=12` Trang Hội Tụ)**, Viện Nhân Tướng Thực Chứng mở tiếp 3 đợt nâng cấp chất lượng sản phẩm đón Tết 2027.

## Đợt 9 — La bàn *Khí Sắc* theo giờ giao tiết thiên văn (`engine/nhan_tuong/tiet_khi_khi_sac.py`)
- Tái sử dụng duy nhất `core.tiet_khi.tiet_khi_hien_tai` (`sxtwl`) nối thẳng với `data/nhan_tuong/dot7_24_tiet_khi_khi_sac.json`.
- Trả gợi ý điều dưỡng thuận mùa theo đúng giờ giao tiết tại múi giờ `Asia/Ho_Chi_Minh`, sạch hoàn toàn mã máy.
- Bước nối sau khi `#297` gộp: gắn trường `active_tiet_khi_khi_sac` vào `portrait_synthesis` trên `cross_ref.py` và hiển thị gọn ở đầu lộ trình 7 ngày (*Khai Xuân Dưỡng Thần*).

## Đợt 10 — Dày hóa ấn phẩm *Galton (1892) & Cheiro (1900)* (`22 KB → ≥ 50 KB`)
- 3/4 ấn phẩm PDF Nhân Tướng đã đạt chuẩn độ dày thư viện (`1,0–1,4 MB`, `24–69 tr` A5). Riêng tập *Cheiro & Galton* mới `215 KB / 15 tr`.
- Bổ sung trích lục & bình giải Việt–Anh các chương *Ridge Counts*, *Ancestry*, *Personal Identification* từ nguyên tác công cộng Gutenberg `#36979` (`409 KB`), nâng tập 4 lên **`>= 28 tr` A5 (`>= 45 KB` Markdown)**.

## Đợt 11 — Thẻ giải thích khoa học trực quan trên giao diện & khóa cổng `gate_files.txt`
- Thêm hộp mở gọn **"Vì sao máy khóa góc chụp gần ~30 cm?"** trong `NhanTuongPanel.vue`, dẫn thẳng số đo thực nghiệm Đợt 6 (`10/10` bắt selfie, `16/16` bắt sáng kém, mũi phóng đại `+29,7%` theo Ward 2018).
- Đăng ký `tests/test_nhan_tuong_dot6_7_8.py` và `tests/test_nhan_tuong_tiet_khi_khi_sac.py` vào `tests/gate_files.txt` sau khi `#298` gộp vào `main`.
