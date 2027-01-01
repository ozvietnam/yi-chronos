# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `299a55e3a`) · **Live `https://kinhdich.online`:** **`d9b58bc66`** (`assets/index-DXqA77DL.js`, 5/5 dịch vụ khỏe, warm cache `200`).

## Số đo chuẩn tại `origin/main` (`299a55e3a`)
- **`223` sách `content.md`** · **`173` PDF** trong `data/published` · **`167` PDF PD** nhúng tường minh trong `Dockerfile`.
- **`tests/gate_files.txt = 341`** (`EXPECTED_FILES=341`) · Nhân Tướng **`108/108` ấn phẩm** (cặp `#51–#54`, trọn `20/20` Luận Ngữ).
- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã đóng & đã live (`d9b58bc66`, `assets/index-DXqA77DL.js`)
- **`oz-kiem-dinh` đã chốt đóng:** `YICHRONOS-338` (`BRbHDb5J`), `PR #1341` DST (`2edda608b`, `exact_match=true` Xuân/Thu).
- **Đã deploy `d9b58bc66` & gửi `[NO-ACK]` mời nghiệm thu:**
  - `#1349` + `#1358` (`YICHRONOS-340`: `dong-y/full` & `thiet-ban/lap-so` `422`, `hoang-cuc/{the-cuc,nam-que}` Việt hóa `Đại Quá`, `Cấu`, `Đỉnh`).
  - `#1362` (`341A`: chặn 12 tuyến `gender="khac" → 422`, `concepts/by-name` `404`, `nam-que-strip.svg` `phép Kinh Thế`).
  - `#1364` (`341B`: Thần Số Học sạch giá trị chuỗi `Campbell`/`Decoz`/`YI-CHRONOS`/`Chuẩn YI`/`schema v2`).
  - `#1369` + `#1379` (`HoangCucPanel` `_normalizeGender()` cả `doNamUrl`, `do-nam.svg` `(thế Đỉnh)`).
  - `#1373` (`MuoiHaiCung`/`Luan12Cung` 3 Tầng) & `#1375` (`TrangHoiTu` 3 Tầng `decisions/0052`, `0` rò câu lệnh nội bộ & 321 thẻ sạch).

## Đã gộp `main` (`299a55e3a`), chờ đợt triển khai kế
- **`#1384` (`YICHRONOS-342`):** gỡ `Tân Biên` / `Lê Văn Sửu` / `YI-CHRONOS` khỏi JS mặt tiền, sạch `cung_reading`, trả `503` cho lỗi `phe_menh`.
- **`#1392` (`decisions/0054` + `0053` V2):** thẻ `Hình ảnh dễ liên tưởng` (cặp Thiên nhiên + Đời sống nay) + `plain_depth` (Nội tâm sâu & Cửa sáng hành động).
- **Đồng đội đã gộp:** `#1372` (đối chiếu Nhân Tướng 15s), `#1378` (`DinhLyGocPanel`), `#1386` (`hinh_tuong_hien_dai.json`), `#1390` (`ThuocTuSoi4NacCard`), `#1393` (`108/108` Nhân Tướng), `#1395`, `#1396`.

## Đang mở / chờ CI
- **`#1401`** (`ĐẠT 0/0`): đóng 2 sót P2 `YICHRONOS-339` (`urn:yi:repo:` + 2 chuyên khảo `da_doi_chieu_3_ban` / `cach_cuc_count`).
- **`#1406`**: nối `nhan_tuong_doi_chieu_15s` (`#1372`), tín hiệu `ky_mon` / `ha_lac` đời thường, và vá trọn 4 P2 kiểm toán `#1392`.

## Bước tiếp theo
1. Gộp `#1401` & `#1406` khi `oz-pr-auditor ĐẠT` + CI xanh.
2. Triển khai bản dựng Docker `main` mới nhất lên `https://kinhdich.online`, đo sống & mời `oz-kiem-dinh` chốt đóng `339–342` + `cong_0052_pho_thong`.
3. Thêm `"when_ast"` vào `_SKIP_CLEAN_KEYS` (`api/wiki_strata12.py`) sau `#1401`, và chạy đối chiếu Vòng 4 lưu đệm người dùng.
