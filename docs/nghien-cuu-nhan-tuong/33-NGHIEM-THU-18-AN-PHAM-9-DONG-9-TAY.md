# Báo cáo 33 — Nghiệm thu mốc **18/18 ấn phẩm** (`9` Á Đông + `9` Phương Tây) & chuỗi Đợt 109–114

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ **18** ấn phẩm PDF là tư liệu văn hóa và khoa học phạm vi công cộng trước năm 1912 (`decisions/0049`, `decisions/0051`).

## 1. Tổng hợp số đo toàn bộ kệ sách `18/18` (đo trực tiếp `fitz` & byte thật)

- **Số ấn phẩm:** **`18/18`** (**`9` Á Đông + `9` Phương Tây** · **`69`** PDF toàn kho nhúng tường minh trong `Dockerfile`/`.dockerignore`, `0` glob).
- **Tổng số trang A5:** **`347` trang**.
- **Tổng dung lượng PDF:** **`10.502.950 B`** (`10,02 MiB`).
- **Tổng số chuyên khảo (`index_12_tang.json`):** **`161` chương**.

### Cặp bổ sung thứ 9 (chuyên sâu Kênh (d) *Thanh Âm & Dưỡng Tâm*)

| # | Ấn phẩm | Nguồn gốc công cộng | Trang A5 | Byte | Chuyên khảo | PR |
|---:|---|---|---:|---:|---:|---|
| 17 | `nhan-tuong-le-ky-nhac-ky-v1.0.pdf` | *Lễ Ký · Nhạc Ký* (~TK I TCN · `zh.wikisource.org`, `oldid=11117417`) | 8 | 324.447 | 6 | `#998` (`e255e35b7`) |
| 18 | `nhan-tuong-helmholtz-1895-v1.0.pdf` | *Hermann von Helmholtz (1895 · Dịch: Ellis)* (`onsensationston00elligoog` + `onsensationston02helmgoog`, `NOT_IN_COPYRIGHT`) | 8 | 231.276 | 6 | `#1006` (`b1a321f4d`) |

- Cặp đối chiếu Đông–Tây thứ 9 trong `EastWestBridgeCard.vue` (**Thanh âm & Hòa điệu**) nối trực tiếp *Lễ Ký · Nhạc Ký* (*"Sáu sắc thái giọng buồn, vui, mừng, giận, kính, ái đều không phải bản tính bẩm sinh"*) với *Hermann von Helmholtz (1895)* (*hòa thanh vs nghịch thanh* và nguyên nhân sinh lý tạm thời của khàn giọng).
- Từ điển 4 cột nối trực tiếp `Thanh trọc · 清濁` và `Khí sắc · 氣色` cho ấn phẩm #18 (`tests/test_unified_library_catalog.py` xanh).

## 2. Chuỗi PR đã gộp ở giai đoạn 109–114 (mốc **108/108** `decisions/0051` · **116** tổng)

| Đợt | PR / Commit | Nội dung |
|---:|---|---|
| 109 | `#990` (`66f6e1d20`) | Thẻ thứ 4 **Ba tầng (1885)** đối chiếu *Tam Đình* ↔ *Francis Warner (1885)* trực tiếp trên sơ đồ `NguNhacTuDocGuide.vue`. |
| 110 | `#995` (`0c6ef5251`) | Bộ **20 phép kiểm đối kháng phi định mệnh** trên cả 4 kênh & liên môn (`tests/test_nhan_tuong_adversarial_nonfatalism.py`). |
| 111 | `#994` (`86602f0c5`) | Vá **15 chỗ sót** `FACS`/`Cheirognomy`/`Cheiromancy` (và `A/L/W`) trên `GET /api/nhan-tuong/sach-12-tang?scope=core` — giữ nguyên `source_urn` (`57/57`) và bản dịch Việt câu trích Cheiro. |
| 112 | `#998` (`e255e35b7`) | Biên soạn và nhúng tường minh **ấn phẩm #17 *Lễ Ký · Nhạc Ký*** (`8 trang A5`, `324.447 B`, `6` chương, `68` PDF). |
| 113 | `#1006` (`b1a321f4d`) | Biên soạn và nhúng tường minh **ấn phẩm #18 *Helmholtz (1895)*** (`8 trang A5`, `231.276 B`, `6` chương, `69` PDF). |
| 114 | `#1014` (`633a8d77b`) | Nối trọn **`18/18` (`9Đ + 9T · 347 trang · 161 chương`)** và **9 cặp Đông–Tây** vào API, thư viện, giao diện và chia sẻ (giữ URL `/api/nhan-tuong/muc-luc-14-sach` tương thích ngược). |

## 3. Rà soát trực tuyến & phòng chống hiểu nhầm bộ nhớ đệm

- Kiểm trực tiếp `https://kinhdich.online`: toàn bộ `78/78` gói JS giao diện (`NhanTuongPanel`) cùng 4 cổng `POST /phan-tich`, `POST /doi-chieu-t0`, `GET /meta`, `GET /muc-luc-14-sach` đều **0** chỗ sót `t_now`, `Iron Rule`, `Zero-Storage`, `card-nt-`, `vector PII`; trang chủ `/` gửi đúng tiêu đề `cache-control: no-cache, must-revalidate`.
- Các ảnh chụp màn hình cũ có `t_now`/`Iron Rule` xuất phát từ tab trình duyệt giữ bản cũ trước khi tải lại cứng (`Cmd+Shift+R` / `Ctrl+Shift+R`).
- Các PR nối tiếp đang chạy kiểm tự động: `#1017` (*MythCheckQuiz* `6 → 8` câu phủ kín sách 15–18, kiểm toán `ĐẠT`) và `#1019` (bộ lọc **4 trụ cột** 1 chạm có ranh giới từ Unicode, kiểm toán `ĐẠT`).
