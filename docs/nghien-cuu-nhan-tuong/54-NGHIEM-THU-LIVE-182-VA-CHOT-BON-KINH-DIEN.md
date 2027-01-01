# Báo Cáo 54 — Nghiệm Thu 182/182 Ấn Phẩm Đông–Tây, Chốt Trọn 4 Bộ Kinh Điển & Đồng Bộ PDF #136 Tyndall

> **Tóm tắt một dòng:** Nhánh `main` đã hoàn tất **`182/182` ấn phẩm song ngữ PDF A5** (`91` Á Đông · `91` Phương Tây · `1.662` trang A5 · **`60.263.383 B`** sau đồng bộ `#136` Tyndall · **`1.145` chương** · **`241` PDF Docker** · **`0/1.145` mã đường dẫn có dấu** · **`287` PR `decisions/0051`**), hoàn tất trọn **`20/20` *Luận Ngữ* · `14/14` *Mạnh Tử* · `8/8` *Liệt Tử* · `7/7` *Nội Thiên Trang Tử***.

---

## 1. Bảng chuỗi 14 PR xả hàng về đích (`#1533` → `#1637`)

| PR | Nhánh | Cặp / nội dung | Ấn phẩm | Chương | Mã gộp `main` | Thời điểm gộp (giờ VN) |
|---:|---|---|---:|---:|---|---|
| `#1533` | `agy/dot315-pair79` | Cặp #79 — *Liệt Tử · Thuyết Phụ* & Kant (1890) | `158/158` | `1.001` | `7432d5e52` | `2027-01-01 14:38` |
| `#1541` | `agy/dot316-pair80` | Cặp #80 — *Liệt Tử · Hoàng Đế* & Santayana (1896) | `160/160` | `1.013` | `87f4d6f70` | `2027-01-01 14:52` |
| `#1546` | `agy/dot317-polish160` | Chuẩn hóa 2 mã đường dẫn ASCII cuối (`0/1.013`) & câu chữ cầu Đông–Tây | `160/160` | `1.013` | `f9179a917` | `2027-01-01 15:05` |
| `#1560` | `agy/dot318-pair81` | Cặp #81 — *Liệt Tử · Thiên Thụy* & Gilbert White (1890) | `162/162` | `1.025` | `ffbb7de31` | `2027-01-01 15:16` |
| `#1568` | `agy/dot319-pair82` | Cặp #82 — *Liệt Tử · Chu Mục Vương* & Thomas Reid (1823) | `164/164` | `1.037` | `e388151e0` | `2027-01-01 15:29` |
| `#1576` | `agy/dot320-pair83` | Cặp #83 — *Liệt Tử · Lực Mệnh* & Josiah Royce (1908) | `166/166` | `1.049` | `717ca593f` | `2027-01-01 15:40` |
| `#1587` | `agy/dot321-pair84` | Cặp #84 — *Liệt Tử · Dương Chu* (**`8/8` trọn bộ**) & Schiller (1884) | `168/168` | `1.061` | `17eb2b094` | `2027-01-01 15:53` |
| `#1597` | `agy/dot322-pair85` | Cặp #85 — *Mạnh Tử · Lương Huệ Vương Thượng* & Edmund Burke (1823) | `170/170` | `1.073` | `6080c0475` | `2027-01-01 16:08` |
| `#1604` | `agy/dot323-pair86` | Cặp #86 — *Mạnh Tử · Lương Huệ Vương Hạ* & G. E. Lessing (1887) | `172/172` | `1.085` | `7828afab1` | `2027-01-01 16:19` |
| `#1611` | `agy/dot324-pair87` | Cặp #87 — *Mạnh Tử · Đằng Văn Công Hạ* & Herbert Spencer (1898 / gốc 1860) | `174/174` | `1.097` | `46e4848d5` | `2027-01-01 16:33` |
| `#1615` | `agy/dot325-pair88` | Cặp #88 — *Mạnh Tử · Vạn Chương Hạ* & Izaak Walton (1897) | `176/176` | `1.109` | `0da92a503` | `2027-01-01 16:45` |
| `#1620` | `agy/dot326-pair89` | Cặp #89 — *Mạnh Tử · Vạn Chương Thượng* (**`14/14` trọn bộ**) & Arthur Helps (1888) | `178/178` | `1.121` | `2a862f27d` | `2027-01-01 16:59` |
| `#1632` | `agy/dot327-pair90` | Cặp #90 — *Trang Tử · Từ Vô Quỷ* & John Morley (1901 / gốc 1874) | `180/180` | `1.133` | `1a893c46b` | `2027-01-01 17:11` |
| `#1637` | `agy/dot328-pair91` | Cặp #91 — *Trang Tử · Canh Tang Sở* & Maeterlinck (1898) | **`182/182`** | **`1.145`** | `f7cf8cd02` | `2027-01-01 17:22` |

---

## 2. Xác minh byte thật (SHA-256) trên `https://kinhdich.online` (`#153` → `#176`)

| # | `book_id` | Byte trực tiếp | SHA-256 (16 ký tự đầu) | So với `origin/main` |
|---:|---|---:|---|---|
| 153 | `nhan-tuong-liet-tu-trong-ni-pd` | 305.073 | `94c3030d98efeee4` | **EXACT** |
| 154 | `nhan-tuong-mach-1897-pd` | 285.111 | `041d608873fbc805` | **EXACT** |
| 155 | `nhan-tuong-liet-tu-thang-van-pd` | 319.016 | `508cd530b54dc8dd` | **EXACT** |
| 156 | `nhan-tuong-coleridge-1907-pd` | 285.882 | `c27a59dc042fe35f` | **EXACT** |
| 157 | `nhan-tuong-liet-tu-thuyet-phu-pd` | 317.208 | `4d440b3d81c1571f` | **EXACT** |
| 158 | `nhan-tuong-kant-1890-pd` | 314.007 | `0b350349ef51ae5b` | **EXACT** |
| 159 | `nhan-tuong-liet-tu-hoang-de-pd` | 311.690 | `0fb504c645a31244` | **EXACT** |
| 160 | `nhan-tuong-santayana-1896-pd` | 277.674 | `845397ade87b188d` | **EXACT** |
| 161 | `nhan-tuong-liet-tu-thien-thuy-pd` | 306.867 | `4a770ddf6ac83c6f` | **EXACT** |
| 162 | `nhan-tuong-white-1890-pd` | 277.385 | `8934697c2ed2d33c` | **EXACT** |
| 163 | `nhan-tuong-liet-tu-chu-muc-vuong-pd` | 321.382 | `7a5261d8702e6aa0` | **EXACT** |
| 164 | `nhan-tuong-reid-1823-pd` | 297.976 | `cbe6df742e19dac3` | **EXACT** |
| 165 | `nhan-tuong-liet-tu-luc-menh-pd` | 304.962 | `b4cd05839729b7f1` | **EXACT** |
| 166 | `nhan-tuong-royce-1908-pd` | 271.751 | `664c8c95891d17a6` | **EXACT** |
| 167 | `nhan-tuong-liet-tu-duong-chu-pd` | 313.446 | `7bab1e5b642cb071` | **EXACT** |
| 168 | `nhan-tuong-schiller-1884-pd` | 286.031 | `9b69f41c7259440c` | **EXACT** |
| 169 | `nhan-tuong-manh-tu-luong-hue-vuong-thuong-pd` | 317.982 | `a320d780437e6872` | **EXACT** |
| 170 | `nhan-tuong-burke-1823-pd` | 286.716 | `7a4af74fd3d7d90e` | **EXACT** |
| 171 | `nhan-tuong-manh-tu-luong-hue-vuong-ha-pd` | 325.764 | `9a47e94966a882f1` | **EXACT** |
| 172 | `nhan-tuong-lessing-1887-pd` | 275.008 | `b7dc5584f54435f0` | **EXACT** |
| 173 | `nhan-tuong-manh-tu-dang-van-cong-ha-pd` | 336.561 | `f34e60a55a862676` | **EXACT** |
| 174 | `nhan-tuong-spencer-1898-pd` | 325.333 | `3d10c1faba305510` | **EXACT** |
| 175 | `nhan-tuong-manh-tu-van-chuong-ha-pd` | 319.494 | `302b25d28a3921e1` | **EXACT** |
| 176 | `nhan-tuong-walton-1897-pd` | 282.186 | `57aae8e81cc7eae9` | **EXACT** |

> *Ghi chú trạng thái triển khai:* Tại thời điểm chốt báo cáo này, cổng API trực tiếp `/api/nhan-tuong/muc-luc-14-sach` đang phục vụ **`176/176` (`88Đ · 88T · 1.109` chương)** do các PR nhánh bạn gộp liên tiếp làm hủy lượt dựng cũ (`53125107964`). Sáu ấn phẩm cuối **`#177–#182`** và bản PDF `#136` Tyndall mới sẽ được kiểm chứng SHA-256 trực tiếp ngay khi lượt dựng kế hoàn tất.

---

## 3. Đồng bộ câu chữ PDF `#136` Tyndall (1871) & kiểm chứng giao diện sống

1. **PDF `#136` (`nhan-tuong-tyndall-1871-v1.0.pdf`):** Ở đợt `#1546`, tệp Markdown và JSON đã sửa cụm `"không thể suy tắt"` thành `"không thể hình dung nổi"` nhưng bản nhị phân PDF cũ vẫn còn 2 chỗ `"suy tắt"`. Đợt này xuất lại PDF khớp nguyên văn (`274.368 B → 274.374 B`, SHA-256 `357d81afd1cf0a79`, `0` chỗ `"suy tắt"`, `2` chỗ `"hình dung nổi"`, `manifest.json` `chars: 6285 → 6291`).
2. **Sạch thuật ngữ kỹ thuật trên giao diện sống:** Đã đo trực tiếp gói JavaScript đang chạy `NhanTuongPanel-DiroCoZF.js` và API `POST /api/nhan-tuong/phan-tich`: `0/20` thẻ căn cứ hiển thị chuỗi nội bộ (`t_now`, `Iron Rule`, `Zero-Storage`, `Cheirognomy`, `FACS`, `vector sinh trắc PII`, mã `card-nt-*`).
3. **Chỉ số kiểm chứng toàn kho trên `origin/main`:**
   - Số thư mục `data/restored_books/nhan-tuong-*`: **`182`** (`91` Á Đông · `91` Phương Tây).
   - Tổng số chương trong `index_12_tang.json`: **`1.145`**, số mã đường dẫn không thuộc ASCII: **`0`**.
   - Tổng PDF nhúng trong Docker (`Dockerfile` + `test_published_pdf_embedded.py`): **`241`** (**`182`** Nhân Tướng = **`1.662` tr A5 · `60.263.383 B`** + `59` ngoài Nhân Tướng; trên đĩa `data/published/*.pdf` có `247` tệp do kèm 6 tệp bản thảo/tài liệu khác không nhúng Docker).
   - Thành phần tương tác: `VoiceReadingPrompts` **`60`** câu · `MythCheckQuiz` **`132`** câu (**`62`** Đúng / **`70`** Không đúng) · `EastWestBridgeCard` **`91`** cặp.
4. **Dọn ổ đĩa:** Toàn bộ 14 `worktree` tạm `yi-nt-dot315..dot328` đã xóa sạch sau khi gộp, đưa dung lượng trống từ `38Gi` lên **`53Gi`**.
