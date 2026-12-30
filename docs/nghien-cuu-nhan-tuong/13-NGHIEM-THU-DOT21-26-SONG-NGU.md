# Nghiệm thu Đợt 21–26: Dọn dấu vết nội bộ, Song ngữ hóa 4/4 ấn phẩm PDF & Kệ sách 2×2

**Cập nhật:** 31/12/2026 · **Mốc nền:** `decisions/0049` (chỉ cổ bản trước năm 1912) & `decisions/0051` (Chủ Sản Phẩm Viện Nhân Tướng Thực Chứng).

## 1. Các Pull Request đã gộp vào `main`

| Đợt | PR | Mã gộp | Nội dung chính |
|---|---|---|---|
| 21 | `#397` | `e42827fb0` | Dọn 5 dấu vết nội bộ (`.json`, `.py`, cờ `than_khi_on_dinh=true`, `co_phuong_phap_ren_luyen=true`) trong lời văn `nhan_tuong_hoc` thuộc gói `t_now`; giữ nguyên metadata SHA-256 W05/W06 (`test_w06_tnow_import.py`). |
| 22 | `#398` | `dccecc874` | Dẫn đọc & dịch ý tiếng Việt 6/6 chương *Ma Y · Toàn Biên · Thái Thanh*, thêm 6 bảng từ điển & 6 lưu ý phản biện; sửa gốc lỗi regex `<ol>` (`r'^\\d+\\.\\s+'` → `r'^\d+\.\s+'`) gây lặp số `1. 1.` trong PDF; siết regex test P2. |
| 23 | `#400` | `51f89865e` | Dẫn đọc tiếng Việt 13/13 chương *Galton (1892)* (nhấn mạnh Chương I bác bỏ nếp gấp chỉ tay & Chương XII bác bỏ định kiến chủng tộc/giai cấp), mở rộng 7 dáng tay *Cheiro*, tách 3 mục `### Kiểm định 1..3`. |
| 24 | `#403` | `30cc5745f` | Dẫn đọc tiếng Việt 11/11 mục *Băng Giám (7 thiên) · Tâm Tướng Thiên · Tuân Tử Phi Tướng · Nhân Luân Đại Thống Phú*, 5 lưu ý phản biện, bổ sung Từ điển 4 cột Phần IV. |
| 25 | `#404` | `23107862f` | Dẫn đọc tiếng Việt 20/20 mục *Thiết Quan Đao (16 thiên) & Hứa Phụ (4 mục)*, 8 lưu ý phản biện (bác bỏ định kiến giới, vô sinh, bệnh trĩ, *tuần nội tử*), thêm Từ điển 4 cột cuối sách. |
| 26 | `#406` | `7e42990bd` | Kệ sách PDF 2×2 song ngữ trong `NhanTuongPanel.vue` (100% biến CSS `--read-*` hợp lệ) + kiểm thử tải lười `/api/nhan-tuong/meta` khớp schema `dot7`. |

## 2. Đối chiếu trước / sau trên 4/4 ấn phẩm PDF (`data/published/`)

| Ấn phẩm | Trang A5 | Dung lượng (B) | Ký tự nội dung | Ký tự có dấu Việt | Mục dẫn đọc | Phản biện cổ văn |
|---|---|---|---|---|---|---|
| **1. Băng Giám · Tâm Tướng · Tuân Tử · Nhân Luân** | 28 → **34** | 1.432.885 → **1.455.013** | 20.318 → **28.258** | 1.623 → **3.279** | **11/11** | **5** |
| **2. Ma Y · Toàn Biên · Thái Thanh · Thủy Kính** | 69 → **78** | 1.271.792 → **1.479.917** | 27.887 → **40.986** | 651 → **3.214** | **6/6** | **6** |
| **3. Thiết Quan Đao & Hứa Phụ (Đạo đức)** | 24 → **28** | 1.054.661 → **1.083.571** | 21.256 → **28.634** | 1.975 → **3.485** | **20/20** | **8** |
| **4. Cheiro & Galton (1892) · 3 Kiểm định** | 23 → **28** | 237.584 → **256.365** | 38.025 → **46.585** | 855 → **2.481** | **13/13** | Ch. XII & Ch. I |
| **Tổng cộng 4/4 ấn phẩm** | 144 → **168** | 3.996.922 → **4.274.866** | 107.486 → **144.463** | 5.104 → **12.459** (+144%) | **50 mục** | `fitz_jargon=0` |

*Nguyên văn cổ bản chữ Hán & tiếng Anh Gutenberg `#36979` được bảo toàn 100% ở cả 4 ấn phẩm (`ZERO_DELETED_CONTENT_LINES`), `double_num=[]`, kiểm mắt ảnh bìa & trang nội dung (`pdftoppm`).*

## 3. Kiểm chứng trực tiếp trên `https://kinhdich.online`

- Chunk giao diện sống: `NhanTuongPanel-b7RqxCGF.js`:
  - `TietKhiCompass => True` (`#364`)
  - `Sao chép bản đọc => True` (`#381`)
  - `FourLayerBalance => True` (`#392`)
  - Rò mã máy (`t_now`, `Zero-Storage`, `Iron Rule`, `card-nt-`): **`False` (0 vết)**
- Bốn tệp PDF hiện hành trên máy chủ đang phục vụ bản tiền-song-ngữ (`1.432.885`, `1.271.792`, `1.054.661`, `237.584` B — HTTP 200), sẽ tự động chuyển sang bộ **168 trang song ngữ (`4.274.866 B`)** cùng kệ PDF 2×2 ở chu kỳ kéo Docker kế tiếp.

## 4. Hạng mục tiếp theo (Đợt 28+)
1. Đợi máy chủ kéo bản Docker mới và xác minh HTTP 200 đúng kích thước mới (`4.274.866 B` tổng 4 PDF) + chuỗi `"Song ngữ 6 chương"` trên `kinhdich.online`.
2. Kiểm tra trực quan bằng trình duyệt thật trên điện thoại `390×844` với cả 3 giao diện (`sepia`, `dark`, `paper`) cho `FourLayerBalanceSvg` và kệ PDF 2×2.
3. Nghiên cứu thêm một chuyên khảo liên kết khoa học giữa *Thanh âm Băng Giám (Chương 6)* với các chỉ số đo nhịp giọng thực tế trên trình duyệt (chỉ xử lý trong RAM, 0 lưu âm thanh).
