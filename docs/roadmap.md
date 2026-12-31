# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `6cd8b21b1`, `#1119`) · **Live `https://kinhdich.online`:** **`fd1a81f79`** (`assets/index-P0cNvs4I.js`, 5/5 dịch vụ khỏe, warm cache `200`). **`Ca 306–306b`, `Ca 309`, `Ca 310 (CD314)`, `Ca 311–312`, `Ca 313` ĐẠT ĐÓNG TRỌN (`0/0/0`)** · **`#1094` (`YICHRONOS-315`) & `#1099` (`ETag ReDoS`) đã xanh sống**, **`#1106` (`YICHRONOS-316`) & `#1119` (`YICHRONOS-317`) đã gộp chờ deploy `53010384488`**.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`6cd8b21b1`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`141` sách `content.md`** · **`105` PDF** trong `data/published` · **`84` PDF PD** nhúng tường minh zero-glob trong `Dockerfile` · Nhân Tướng **`26` ấn phẩm** (đến `#26 Edward Scripture 1902`, `#1109`) · Bỏ `"Times New Roman"` ở `publish_bat_tu_thuc_chung_pdf.py` (`#1088`), Be Vietnam Pro (`#1102–#1104`) | Tiếp tục rà/gỡ xung đột các PR Wave cổ tịch còn mở (`#997..#1097`) | `#779`, `#1082`, `#1087`, `#1088`, `#1091`, `#1098`, `#1102–#1104`, `#1108`, `#1109` |
| **2. Wiki Kim Cương & Chuyên khảo** | **`286` chuyên khảo 12 phái / 16 trường phái** (Tử Vi `30`, Nhân Tướng `36`, Bát Tự `24`, Hoàng Cực `21`, Hà Lạc `17`, Chu Dịch/Mai Hoa/Thiết Bản/Đông Y `16`, Đại Lục Nhâm/Kỳ Môn/Lục Hào/Phong Thủy/Thái Ất `14`, Thần Số/Trạch Nhật `12`) · Sạch `NGUYEN_VAN`/`DUNG_SINH_THE`/`TT_161`/`TT_162`, SVG `aria-label` & `<text>`, `debate-graph`, `polyphonic` (`#1094`, `#1106`) | Dọn mã phụ còn sót ngoài diff (`nguyen_luu_trace.py:83,184` `*_stem`, `concept_glossary.py:840` `snake_case`, `chat.py:135`) | `#1062`, `#1094`, `#1106`, `#1111`, `#1112` |
| **3. Bảo mật Bản quyền, SEO & Cache Live** | **Đóng trọn `Ca 310–313` trên live:** `96/96` PD PDF sạch (`pdStubCount: 0`), `concepts` `0` `PBC/Xuân Cang` (`#1085`), `yi-wiki/methods` & `/api/chu-de-catalog*` (`#1119`) khóa `owner-only` · **`66+` tuyến `401` trước `422`** (`#1042`, `#1045`, `#1072`, `#1085`, `#1088`) · `NFD 40/40 PASS` (`#1045`) · **Chống ReDoS** `O(n)` trên `overview` (`17,4s → 3,1ms`, `#1094`) & `If-None-Match` (`3,2s → 0,08ms`, `#1099`) · `robots/sitemap/llms/dai-van.html` `200`, `ETag 304` (`355ms` payload `8k`) | Triển khai `6cd8b21b1` (`#1106` + `#1119`) & mời `oz-kiem-dinh` chốt đóng trọn `Ca 315–317` | `#1042`, `#1045`, `#1072`, `#1085`, `#1088`, `#1094`, `#1099`, `#1106`, `#1119` |
| **4. Kiểm định & Hạ tầng (`327` cổng)** | **`tests/gate_files.txt = 327`** (`#1065` khóa thêm 4 suite cache/PDF) · Chặng `Đợt 226–235` xanh cổng | Giữ nhịp kiểm toán độc lập + CI xanh 100% trước khi gộp | `#1065`, `deploy.yml 53004938075` |

## 📚 Khoá bản quyền cứng

- Giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `data/restored_books/thiet-ban-than-so/manifest.json` chưa khai `public_domain`/`source_license_spdx` nên giữ khóa mặc định fail-closed ở tầng API (`403`), **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép (`#1042–#1119`)
- [x] **Đạt đóng trọn `Ca 306–306b`, `Ca 309`, `Ca 310 (CD314)`, `Ca 311–312`, `Ca 313`** (`0 P0 / 0 P1 / 0 P2`).
- [x] **Xanh sống `YICHRONOS-315` (`#1094`) & `ETag ReDoS` (`#1099`) trên `fd1a81f79`:** `overview bad=0`, `ETag 304`, payload đối kháng `8k` `355ms`, `nhan-tuong/sach-12-tang` sạch legacy ID, `TrangHoiTuPanel` hiển thị tiếng Việt.
- [x] **Gộp sạch `YICHRONOS-316` (`#1106`) & `YICHRONOS-317` (`#1119`):** `286/286` chuyên khảo sạch `overview/SVG/debate-graph/polyphonic`; khóa `owner-only` `/api/chu-de-catalog*`; `53/53` glossary sạch từ kỹ thuật; `phu_uc 9×6=54` & `tong_cach 4/4` sạch mã thô.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Kéo bản dựng `6cd8b21b1` (`deploy.yml 53010384488`), đo sống `YICHRONOS-316`/`317` và gửi báo cáo `[NO-ACK]` sang `oz/oz-kiem-dinh` chốt đóng trọn `Ca 315–317`.
2. Dọn 3 điểm P3 tồn dư ngoài diff (`nguyen_luu_trace.py:83,184` `*_stem`, `concept_glossary.py:840` `snake_case`, `chat.py:135` chưa đi qua `clean_public_glossary_dict()`).
3. Rà/gỡ xung đột các PR Wave cổ tịch còn mở và kiểm chứng giấy phép nguồn `thiet-ban-than-so` trước khi xét mở công khai.
