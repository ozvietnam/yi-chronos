# 16 — Kiểm toán 4 ấn phẩm PDF, rà sạch đa nhánh & Đóng Ca 302

**Cập nhật:** 31/12/2026 · **Nền tảng:** `decisions/0049` (chỉ cổ bản trước năm 1912) · `decisions/0051`.

## 1. Đóng Ca 302 (`@ 95b514c1`)
- Kết quả phiếu nghiệm thu liên trạm: **ĐẠT ĐÓNG** trên `https://kinhdich.online`.
- Xác nhận `#479` (ngăn tra cứu chuyên khảo cổ tịch tải lười) và `#490` (làm sạch `FACS`/`A/L/W`, khóa URL `https://`, xử lý lỗi HTTP 500) đạt **19/19** trên dữ liệu thật.

## 2. Kiểm toán 4 ấn phẩm PDF song ngữ A5 (`PyMuPDF`)
Quét toàn văn **168 trang A5** (`4.274.918 B`) trong `data/published/` với bộ mẫu `t_now`, `t_0`, `Iron Rule`, `Zero-Storage`, `PII`, `ADR-`, `PUBLIC-DOMAIN`, `CITATION-ONLY`, `TIER_`, `card-nt-`, `FACS trung tính`, `A/L/W`, lỗi đánh số lặp `1. 1.`, dấu markdown thô (`###`, `**`):

| Ấn phẩm PDF | Số trang A5 | Dung lượng | Số lỗi phát hiện |
|---|---:|---:|---:|
| `nhan-tuong-bang-giam-co-dien-v1.0.pdf` | 34 | 1.455.065 B | **0** |
| `nhan-tuong-ma-y-thai-thanh-v1.0.pdf` | 78 | 1.479.917 B | **0** |
| `nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf` | 28 | 1.083.571 B | **0** |
| `nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf` | 28 | 256.365 B | **0** |
| **Tổng** | **168** | **4.274.918 B** | **0** |

## 3. Rà sạch văn bản hiển thị trên toàn nhánh `phan_tich_nhan_tuong()`
- Kích hoạt đồng thời mọi nhánh cảnh báo (cự ly 30 cm, ngược sáng, thiếu ngủ, `FACS AU1/AU4/AU12`, bàn tay Triết lý, chỉ tay ngắn, lo lắng chỉ tay, tỷ lệ 2D/4D, vân tay Núi/Móc/Xoáy, giọng khan & hụt hơi, hồ sơ Bát Tự phe mình 85%): **0** rò mã nội bộ ở văn bản hiển thị cho người đọc.

## 4. Tiện ích mới Đợt 42 (`nhanTuongCalendar.js`)
- Sinh tệp lịch nhắc nhở **7 ngày × 3 khung giờ (21 sự kiện)** chuẩn **RFC 5545 (`.ics`)** thuần trên bộ nhớ trình duyệt (0 gọi máy chủ, 0 lưu trữ, 0 thông tin định danh cá nhân), thoát đúng ký tự `,`, `;`, `\`, `\n`. Sẵn sàng gắn nút `"Lưu lịch 7 ngày (.ics)"` ở Đợt 43 ngay sau khi `#519` gộp.
