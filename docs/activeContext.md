# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `494a6613f`) · **Live `https://kinhdich.online`:** **`d9b58bc66`** (`assets/index-DXqA77DL.js`, 5/5 dịch vụ khỏe).

## Số đo chuẩn tại `origin/main` (`494a6613f`)
- **`227` sách `content.md`** · **`177` PDF** trong `data/published` · **`172` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 341`** (`EXPECTED_FILES=341`) · Nhân Tướng **`112/112` ấn phẩm** (`#1404`, `171` PDF).
- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã đóng trên live (`d9b58bc66`, `assets/index-DXqA77DL.js`)
- **`oz-kiem-dinh` đã chốt đóng trọn:** `YICHRONOS-338`, `PR #1341` DST (`f673f4161`, kiểm live `2edda608b`, `exact_match=true`), `YICHRONOS-340` (`#1349/#1358/#1369/#1379`), `YICHRONOS-341A` (`#1362`), và **Tầng 1 `#1375`** (`12/12` mẫu `M01..M12`, `0` lỗi DOM).
- **`YICHRONOS-341B` (`#1364`):** đạt `95%` (còn chuỗi số nền `43.046.721` trong `compatibility.base_rate_note`).
- **Tầng `2/3` `#1375`:** còn ghi nhận P2 (`đứt van chế Sát` ở 2/12 mẫu, `tỷ lệ lực nâng đỡ bản mệnh` ở 12/12 mẫu).
- **`#1373` (`Tử Vi 3-layer`):** chờ kiểm lại trên live khi hết trần `HTTP 429` (`120 lần / 3600s`).

## Đã gộp `main` (`494a6613f`), chờ đợt triển khai 2
- **`#1384` (`342`):** gỡ `Tân Biên` / `Lê Văn Sửu` / `YI-CHRONOS` JS mặt tiền, sạch `cung_reading`, `503` `phe_menh`.
- **`#1401` + `#1411`:** đóng 2 sót P2 `339`, giữ `when_ast`, chuẩn hóa `is_internal_source_urn()`.
- **`#1406`:** nối `nhan_tuong_doi_chieu_15s` (`#1372`), tín hiệu `ky_mon` / `ha_lac`, vá 4 P2 kiểm toán `#1392`.
- **`#1413`:** dọn `%` thập phân Tầng 1 Bát Tự & gập lý luận cổ thư/điều hầu vào ngăn kéo Tầng 3 đóng sẵn (`0052`).
- **Đồng đội đã gộp:** `#1377/#1378` (`DinhLyGocPanel`), `#1382/#1400` (`VoiceReadingPrompts`), `#1383/#1386/#1391/#1392/#1395/#1398/#1399/#1409` (`0053/0054`), `#1385/#1414` (`ThuocTuSoi4NacCard`), `#1388` (`/api/bat-tu/holistic`), `#1390`, `#1393/#1404/#1410` (`112/112` Nhân Tướng), `#1396`, `#1402` (`MythCheckQuiz`), `#1407` (`goc_khi.json` `80→76`).

## Đang mở (đã `ĐẠT` kiểm toán, chờ CI)
- **`#1419` V2 (`ĐẠT 0/0/0`):** tách `engine/cross_paradigm/plain_tiers.py` (0 tác dụng phụ `api.auth`), vá ReDoS/NFD & gắn 3 Tầng Đời Thường vào đường ống Vòng 4 cache người dùng.
- **`#1420` (`ĐẠT 0/0/0`):** lược bỏ `source_urn` / `cts_urn` nội bộ (`96` vết `/monographs`, `24` vết `/debate-graph` trên 12 chuyên khảo `tu-vi-tet-*`).

## Bước tiếp theo
1. Gộp `#1419` & `#1420` khi CI xanh; triển khai bản dựng Docker `main` mới nhất lên `https://kinhdich.online`.
2. Đo sống & mời `oz-kiem-dinh` chốt đóng `339`, `342`, `#1373`, `#1413`.
3. Dọn tiếp 2 mẫu câu Tầng `2/3` (`đứt van chế Sát`, `tỷ lệ lực nâng đỡ bản mệnh`) trong `engine/cross_paradigm/plain_tiers.py` và tái dựng PDF `luc-hao-mai-hoa-lien-hoa` khi có `fpdf2`.
