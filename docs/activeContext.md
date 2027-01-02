# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-02 (`origin/main` @ `5b4857841`) · **Live `https://kinhdich.online`:** `/api/health` → `200`, `/api/bat-tu/holistic` → `401` (`ADR-0055`), `battu-dinh-ly-goc=1`, `halac-loi-hao=1`, `lien-hoa-bat-tu-cross=1`, `mai-hoa-day-hours=1`, `mh-kv-day=1` (`MaiHoaCastPanel-BC6BXd1n.js`), `lh-kv=1` (`LienHoaPanel-D9UAwvjK.js`).

## Đã hoàn tất & gộp `main` — cán mốc **`440`** PR luồng `yi-bat-tu` (`82/82` liên tiếp `ĐẠT` + CI xanh)
- **Hiến chương `decisions/0057` & `docs/v3-roadmap.md` (`5/5` HIGH · `3/4` MEDIUM · LOW `#24`):**
  - `#1940`: nối động `63` Định Lý Gốc Trung Đạo vào `/api/bat-tu/holistic` & Tầng 2 `BatTuPanel`.
  - `#1934`, `#1948`, `#2023`, `#2024`: Mai Hoa gieo theo giờ, mở `GET /api/mai-hoa/day-hours` (`12` canh giờ), Không Vong, `28` Tú, `rationale_vi`, cảnh báo ranh giờ Tý theo `hour_branch == "Tý"` (`Z`/`+00:00`) & bảng nạp lười trên `MaiHoaCastPanel`.
  - `#1935`, `#2007`, `#2021`, `#2025`: Liên Hoa × Bát Tự đối chiếu Đại Vận & Xung/Hình/Hại, `rationale_vi`, Không Vong & ranh giờ Tý nối tới `LienHoaPanel` (giữ `Etc/GMT-8` `ADR-0040`).
  - `#1941`, `#2018`, `#2028`: Hà Lạc phủ `384/384` lời hào Chu Dịch cổ + Ngô Tất Tố PD tại `loi_hao_for_stage()` & ngăn kéo `halac-loi-hao` trên `BatTuPanel` (giữ nguyên `get_loi_hao()`/`coverage()` = `12`).
  - `#1947`, `#2026`, `#2027`: `Tổng Vận Đinh Mùi 2027` liên thông 3 môn, truyền `timezone`/`birthProvince`/`birthLongitude`/`birthMien`, che nguồn sách hiện đại tại `loi_hao_source`.
- **Làm sạch Đông Y, Sức Khỏe & P3 (`#1970`, `#2006`, `#2012`, `#2019`, `#2020`, `#2022`, `#2043`, `#2047`, `#2053`, `#2058`):**
  - Đủ `5/5` hành Đông y 12 tháng + tuần (Ca 379 P1), gỡ sạch `'đứt gân'` (`0` kết quả trên toàn `engine/`/`api/`/`client/`), làm dịu `KHACH_THAN_LUC_KINH`, chuẩn hóa `'kỵ thần'`, đưa Không Vong/`28` Tú/ranh giờ Tý lên giao diện, đóng trọn `8` P3 tồn dư.

## Việc tiếp theo
1. Đồng bộ nhãn nguồn chuẩn `Ca 387` (`"Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)"`) giữa `BatTuPanel.vue`, `engine/ha_lac/loi_hao.py` và `tong_van_2027.py` (Đợt `442`).
2. Theo dõi hộp thư `oz/yi-bat-tu` (`TONG=0`) & giữ `0` PR tồn, `0` worktree tạm.
