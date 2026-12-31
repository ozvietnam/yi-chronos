# 22 · Nghiệm thu trọn bộ 10 ấn phẩm Đông – Tây (`275` tr A5, `111` chuyên khảo)

> **Phạm vi:** Tổng kết 4 đợt đã gộp (`#732`, `#737`, `#743`, `#747` — cán mốc **74/74 PR** theo định hướng `decisions/0051`) cùng đợt nối trọn ấn phẩm thứ 9 (*Sir Charles Bell 1844*) và thứ 10 (*The Pocket Lavater 1817*). Kệ sách **Viện Nhân Tướng Thực Chứng** đạt đủ **10/10 ấn phẩm PDF A5 nhúng sẵn** (**275 trang**, **8.004.052 byte**) và **111 chuyên khảo `index_12_tang.json`**.

## 1. Các đợt đã gộp lên `main`

| PR | Merge SHA | Ngày (UTC) | Nội dung chính |
|---|---|---|---|
| `#732` | `c5125992f` | 2026-12-31T01:57:31Z | Nối *Charles Darwin (1872)* (bộ 8/8), nhúng `<EastWestBridgeCard />` thu gọn & viết báo cáo `21` |
| `#737` | `95b3febaa` | 2026-12-31T02:02:04Z | Thêm tổng mục lục `docs/nghien-cuu-nhan-tuong/README.md` (`25/25` liên kết nội bộ hợp lệ) |
| `#743` | `ad6a899de` | 2026-12-31T02:19:21Z | Biên soạn ấn phẩm giải phẫu PD thứ 9 *Sir Charles Bell (1844)* (11 tr A5, 363.951 B, 8 chương, sạch nhãn thế kỷ XIX) |
| `#747` | `0c0863aa9` | 2026-12-31T02:19:27Z | Biên soạn ấn phẩm phản biện PD thứ 10 *The Pocket Lavater (1817)* (9 tr A5, 314.589 B, 6 chương, sạch định kiến) |

## 2. Số đo thực tế trọn bộ 10 ấn phẩm PDF & 111 chuyên khảo trên `origin/main` (`0c0863aa9`)

| # | Ấn phẩm PDF (`data/published/`) | Nguồn gốc trước 1912 | Trang A5 | Dung lượng (B) | Mục `index_12_tang` |
|---:|---|---|---:|---:|---:|
| 1 | `nhan-tuong-bang-giam-co-dien-v1.0.pdf` | *Băng Giám · Tâm Tướng · Tuân Tử* | 34 | 1.454.874 | 10 |
| 2 | `nhan-tuong-ma-y-thai-thanh-v1.0.pdf` | *Ma Y · Toàn Biên · Thái Thanh · Thủy Kính* | 78 | 1.479.716 | 7 |
| 3 | `nhan-tuong-ngoc-quan-chieu-than-cuc-v1.0.pdf` | *Ngọc Quản Chiếu Thần Cục* (Tứ Khố) | 27 | 1.359.830 | 12 |
| 4 | `nhan-tuong-nguyet-ba-dong-trung-ky-v1.0.pdf` | *Nguyệt Ba Đỗng Trung Ký* (Tứ Khố) | 13 | 795.116 | 10 |
| 5 | `nhan-tuong-nhan-luan-dai-thong-phu-v1.0.pdf` | *Nhân Luân Đại Thống Phú* (Tứ Khố) | 34 | 472.755 | 10 |
| 6 | `nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf` | *Thiết Quan Đao & Hứa Phụ* | 28 | 1.083.396 | 20 |
| 7 | `nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf` | *Cheiro (1900) & Galton (1892)* | 28 | 255.927 | 18 |
| 8 | `nhan-tuong-darwin-bieu-cam-1872-v1.0.pdf` | *Charles Darwin (1872 / 1899 · Gutenberg #1227)* | 13 | 423.898 | 10 |
| 9 | `nhan-tuong-charles-bell-giai-phau-1844-v1.0.pdf` | *Sir Charles Bell (1844 / 1893 · Internet Archive)* | 11 | 363.951 | 8 |
| 10 | `nhan-tuong-lavater-pocket-1817-v1.0.pdf` | *Lavater & Porta (1817 · Gutenberg #57030)* | 9 | 314.589 | 6 |
| **Tổng** | **10/10 ấn phẩm PDF A5 nhúng sẵn** | **6 cổ thư Á Đông · 3 khoa học · 1 phản biện** | **275** | **8.004.052** | **111** |

> Số đo byte của *Charles Darwin (1872)* cập nhật theo bản đã sửa cắt câu ở PR `#733` (`7b9835015`: `423.898 B`).
>
> **Đính chính hậu gộp `#782` (đóng trọn lỗi học thuật `#743` & `#747`):**
> - *Sir Charles Bell (1844)* (`#743`): sửa số `Essay` Ch.3 (`IV→V`), Ch.5 (`I→II`), Ch.7 (`VIII→III`), khôi phục trọn đầu câu Ch.4 (`"It is so far consolatory to reflect..."`), dung lượng mới **`363.953 B`** (`11` tr. A5).
> - *The Pocket Lavater (1817)* (`#747`): quy kết đúng Ch.2–5 cho **Johann Gottfried Herder** (được Lavater trích trong *Preface*, chữ ký `--HERDER.`), sửa ghi chú `"flaggon" [sic]` & ranh dừng Ch.5, dung lượng mới **`315.393 B`** (`9` tr. A5).
> - Đã gộp thêm ấn phẩm #11 *Paolo Mantegazza (1890)* (`#785`, `11` tr. A5, `354.706 B`, `8` chuyên khảo) — tổng hiện hành trên `main`: **11/11 ấn phẩm (`286` tr., `8.359.564 B`, `119` chuyên khảo)**.

## 3. Trạng thái bản sống & việc kế tiếp

- **Đã xác minh sống trên `https://kinhdich.online` (`02:18 UTC`):** 7/7 PDF đầu tiên trả `HTTP 200` đúng từng byte (*Ngọc Quản* `1.359.830 B`, *Nguyệt Ba* `795.116 B`), `/api/nhan-tuong/phan-tich` đạt **`0` vết rò thuật ngữ**, hộp `VoiceReadingPrompts` đạt trên di động `390×844` (`0` tràn ngang, `0` chữ máy cấm).
- **Chờ triển khai tiếp theo:** hàng đợi `deploy.yml` trên `main` đưa nốt `#8` (*Darwin 1872*), `#9` (*Bell 1844*), `#10` (*Lavater 1817*) và `<EastWestBridgeCard />` lên web sống; ngay khi triển khai xong sẽ rà trực tiếp đủ **10/10 đường dẫn tải PDF `HTTP 200`**.
