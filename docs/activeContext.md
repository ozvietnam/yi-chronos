# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `479d39196`) · **Live `https://kinhdich.online`:** `assets/index-BZcLsyXF.js` (`BatTuPanel-CDh1GEmS.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`479d39196`)
- **`271` sách `content.md`** · **`221` PDF** trong `data/published` · **`216` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-BZcLsyXF.js`)
- **`14/14` điểm kiểm Bát Tự Thực Chứng** hiện diện đầy đủ trong `BatTuPanel-CDh1GEmS.js`: đủ `12/12` khối đời thường + **`Kéo căng bộ`** + **`Vênh nhịp nhẹ`** (`holistic_verifier` **v4** đã lên live).
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`479d39196`) — mốc `314` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1477`..`#1532`:** `10` Cách cục, `12` Trường Sinh, `39` Thần Sát, `13` cách đặc biệt, `30` Nạp Âm, `24` Tiết Khí, `12` Địa Chi giờ sinh, nối API/UI (`#1487`, `#1499`), chép không PII (`#1508`), `holistic_verifier` v3→v4 (`#1515`, `#1525`, `#1532`).
- **`#1542` & `#1545`:** thêm `thap_than_plain.py` (`10` Thập Thần + `10` Thiên Can) và `ngu_hanh_plain.py` (`5` Ngũ Hành + `10` quan hệ Sinh/Khắc) → **`415` mục chuẩn** (`405` Python + `10` JS Cách cục).
- **`#1556` (Đợt 311):** khóa đồng bộ JS↔Python và vệ sinh toàn bộ chuỗi (gồm template literal) của `batTuPlainVi.js`.
- **`#1558` (Đợt 312) & `#1559` (Đợt 313):** nối cộng thêm `day_master_plain`, `day_element_plain`, `pillars_thap_than_plain` vào `/api/bat-tu/holistic` và hiện khối `battu-daymaster-plain` trên `BatTuPanel.vue` (`0` dòng CSS mới).
- **`#1561` (Đợt 314):** nâng `holistic_verifier` lên **`v5`** (tái dùng `TU_HINH` từ `luu_nien.py`, thêm **Lục Phá** `6` cặp & **Thiên Can Tứ Xung** `4` cặp kèm ghi chú đệm).

## Bước tiếp theo
1. Theo dõi gộp `#1555` (`layer1_plain_index.py` hợp nhất `405` mục Python) và `#1566` (`gieo_duyen.py` tái dùng `TU_HINH`) đang mở chờ CI.
2. Xác nhận rollout `index-BZcLsyXF.js` → bản chứa `battu-daymaster-plain` (`#1559`) và `v5` (`#1561`), rồi đồng bộ sổ `ai-memory` mốc `315`.
