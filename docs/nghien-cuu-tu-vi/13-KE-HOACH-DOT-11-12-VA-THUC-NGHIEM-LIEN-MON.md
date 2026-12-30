# Lộ trình Đợt 11 & Đợt 12 — Kiểm Chứng Liên Môn & Nâng Chất Tự Điển Cổ Thư

- **Ngày lập:** `2026-12-30` · **Chủ trì:** Viện Tử Vi Thực Chứng (`yi-tu-vi`) · **Nguyên tắc:** `0-LLM`, `Zero-PII`, Mode A `--squash --auto` sau kiểm toán độc lập + CI xanh.

| Đợt | Trọng tâm | Đầu ra kiểm chứng được | Điều kiện bác bỏ / cổng đạt |
|---|---|---|---|
| **Đợt 11** | **Đo dư thừa thông tin liên môn (`Mutual Information`)** | Đo `I(X; Y)` (bits) giữa các lớp *Tử Vi* (`Tứ Hóa`, `Cục`, `Mệnh`, `Tử Vi`) và *Can–Chi / Hợp Tuổi* trên `N = 1.200` lá tổng hợp lấy mẫu độc lập (`seed = 20271101`) để chặn lỗi "đếm trùng 1 tín hiệu thành 2 phiếu xác nhận". Kết quả đo thật (`1 passed`): `Can năm ↔ Hóa Lộc`: **`3,3177 / 3,3177 bits`** (`100%` dư thừa); `Chi năm ↔ Hợp Tuổi 2027`: **`2,0872 bits`**; `Can năm ↔ Cục`: `0,0785 bits`; `Chi năm ↔ Mệnh`: `0,0642 bits`; `Can năm ↔ Tử Vi`: `0,0598 bits`. | `MI(Can năm; Hóa Lộc) ≈ H(Can năm)`, `MI(Chi năm; Hợp Tuổi) > 1,0 bit`, `MI(Chi năm; Mệnh) < 0,25 bit`. |
| **Đợt 12** | **Nâng Tự Điển Lục Thư `1.500 → 2.000+` & ghim đúng quyển `說文解字/01../15`** | Chuẩn hóa chính xác `sourceUrl` trang con quyển `/01../15` của *Thuyết Văn Giải Tự*, tách đúng bộ thủ *Thuyết Văn* vs *Khang Hi* (xử lý góp ý P3 của `oz-pr-auditor` cho `亨`, `六`, `九`, `營`), và bổ sung thêm kiểm tra tự động chống lẫn *Shinjitai* Nhật Bản. | `0` trùng `char`, `0` Shinjitai, `0` URL bẫy, `100%` `PUBLIC-DOMAIN`, `strata12_ratchet --strict` xanh. |

> **Nhắc rào khóa bản quyền:** **Đợt 9 (*Florence Campbell 1931*)** giữ khóa cứng tuyệt đối tới `2027-01-01T00:00:00Z`.
