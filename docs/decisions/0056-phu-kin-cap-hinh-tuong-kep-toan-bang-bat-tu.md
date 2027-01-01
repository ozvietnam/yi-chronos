# ADR-0056: Phủ kín Cặp Hình Tượng Kép đời thường 2027 trên toàn bộ bảng cổ Bát Tự

- **Trạng thái:** Đã hoàn tất và gộp `main` (`#1383`..`#1679`; chỉ mục `layer1_plain_index.py` `#1619`, **`5/5` phép cân bằng Dụng Thần**, `compatibility.py` `#1656`/`#1664`, 8 chu kỳ Đại Vận `#1668`/`#1670`, và Báo Mệnh PDF `#1679`).
- **Ngày:** 2027-01-01
- **Nền tảng kế thừa:** `ADR-0052` (Tầng 1 đời thường), `ADR-0053` (10×12 mùa sinh), `ADR-0054` (Cặp Hình Tượng Kép 2027), `ADR-0055` (đồng bộ Chu Dịch × Đông Y + giữ `HTTP 401`).

## Bối cảnh
Sau khi dựng xong cặp hình tượng cho 10 Nhật Chủ × 12 mùa sinh và 12 quẻ Tiêu Tức, người dùng vẫn gặp nhiều nhãn cổ dễ gây hoang mang ở các bảng phụ trên `BatTuPanel.vue` (`Kình Dương cách`, `Bệnh`, `Tử`, `Mộ`, `Tuyệt`, `Thập Ác Đại Bại`, `Cô Thần`, `Quả Tú`, `Tứ Phế`, Nạp Âm, Tiết Khí, Địa Chi giờ sinh), ở tầng cơ sở (Thập Thần, Thiên Can, Ngũ Hành, Sinh/Khắc, Dụng Thần), ở chu kỳ thời gian (`Tuế vận tịnh lâm`, `Phục ngâm`, `Phản ngâm`, `Chiến`), và ở sơ đồ mối quan hệ `Lục Thân` / Bốn cung.

## Quyết định
Xây dựng các bảng từ điển **tất định, 0 LLM, bất biến bằng `MappingProxyType` / `Object.freeze`** không nhập vòng với engine lõi và không biến đổi dữ liệu đầu vào, gom dưới chỉ mục duy nhất `engine/bat_tu/layer1_plain_index.py` (`#1555`, `#1585`, `#1619`):

| Bảng dữ liệu | Tệp | Số mục chuẩn | Rào bảo vệ chính | PR |
| :--- | :--- | ---: | :--- | :--- |
| 10 Nhật Chủ × 12 mùa | `seasonal_imagery.py` + `modern_metaphors_2027.py` | 120 | 0 trùng cặp, 0 phong kiến | `#1383`, `#1391` |
| Chu Dịch × Đông Y | `seasonal_bridges.py` | 120 | Khớp 12 quẻ Tiêu Tức, rào y khoa | `#1436` |
| Cách cục phổ thông | `client/webapp/src/lib/batTuPlainVi.js` | 10 (+2 biến thể) | Khớp `THAP_THAN_TO_CACH` (gồm `Kình Dương`) | `#1477`, `#1556` |
| Vòng Trường Sinh | `truong_sinh_plain.py` | 12 | Rào rõ `Bệnh` / `Tử` / `Tuyệt` / `Mộ` | `#1479` |
| Thần Sát | `than_sat_plain.py` | 39 | Khớp 1:1 `SO_LUAT`, rào 12 sao nặng + `Thiên Y` | `#1480` |
| Cách đặc biệt | `special_pattern_plain.py` | 13 | 5 chuyên vượng + 5 hóa khí + 3 tòng | `#1482` |
| Nạp Âm | `nap_am_plain.py` | 30 (+4 dị bản) | Ghi chú *Trích Thiên Tủy* không đoán vận | `#1490` |
| Tiết Khí thiên văn | `tiet_khi_plain.py` | 24 | Khớp `SOLAR_TERMS`, rào y khoa | `#1491` |
| Địa Chi giờ sinh 24h | `chi_gio_plain.py` | 12 | Biên `Tý` `23:00–00:59`, rào y khoa | `#1493` |
| Thập Thần & Thiên Can | `thap_than_plain.py` | 20 (+3 alias) | 10 Thập Thần + 10 Thiên Can nguồn Python | `#1542` |
| Ngũ Hành & Sinh/Khắc | `ngu_hanh_plain.py` | 15 | 5 hành + 10 quan hệ đặt ranh giới lành mạnh | `#1545` |
| Dụng Thần (vai trò & phép) | `dung_than_plain.py` | 9 | Rào rõ `Kỵ thần` & `Bệnh Dược` | `#1573` |
| Chu kỳ & Tuế–Vận | `tue_van_plain.py` | 11 | Rào rõ `Tuế vận tịnh lâm`, `Phục/Phản ngâm` | `#1575` |
| Lục Thân & Bốn cung | `luc_than_plain.py` | 10 (+5 alias) | Trung lập giới, không đoán thọ yểu/ly tán | `#1614` |

Tổng cộng **`445` mục chuẩn** (**`435` Python / `16` bảng** + `10` JS Cách cục; kèm `+14` tên biến thể/dị bản), toàn bộ chuẩn hóa `NFC`, `0` ẩn dụ phong kiến, `0` đoán vận, `0` chẩn đoán/kê đơn y khoa, `0` tên tác giả hiện đại có bản quyền.

## Đường nối API & giao diện
- `POST /api/bat-tu/holistic` (giữ nguyên `HTTP 401`, route inventory và chữ ký `verify_holistic_bat_tu`) bổ sung cộng thêm **11 khóa** (`#1487`, `#1499`, `#1558`, `#1579`, `#1633` thêm `dung_than_method_plain`).
- `luu_nien._evaluate_vs_dai_van` gắn `tue_van_plain`/`tinh_lam_plain` (`#1605`); `analyze_luc_than` gắn `plain_dual` trung lập giới (`#1628`); `api/bat_tu_holistic.py` (`#1633`, `#1667`), `benh_thuoc_detector.py` (`#1634`/`#1655`), `phu_uc_route.py` (`#1640`), và `tong_cach_route.py` (`#1641`) hoàn tất **`5/5` phép cân bằng Dụng Thần**; `compatibility.py` (`#1656`) + `QuickTasksPanel.vue` (`#1664`); `dai_van.py` (`#1668`) gắn `stem_plain` & `nap_am_plain` cho 8 chu kỳ Đại Vận.
- `BatTuPanel.vue`, `QuickTasksPanel.vue`, `LifeOverviewModal.vue` & `HealthPanel.vue` đã **XANH ĐỦ `62/62` điểm kiểm sống** trên `assets/index-BiX3hwkn.js` (`#1817` `battu-nh-{year,day}-plain`; `#1852` `lifeoverview-holistic-v6/tkdx/thvx`; `NEW_MARKERS_OK=18/18 FAIL=[]`); Báo Mệnh PDF (`#1706`, `#1739`, `#1749`, `#1862` đúng múi giờ người xem + bỏ `logger.exception`) phủ kín `0. Đọc nhanh` + `holistic_verifier v6`, `II. Lưu niên`, và `III–VI` `4/4` miền đời sống; `#1758` xuất `TKDX`/`THVX` vào bản chép Tứ Trụ (0 PII).
- `cau_noi_suc_khoe.py` (`#1761`), `suc_khoe_sau.py` (`#1762`), và `concept_glossary.py` (`#1770` `16/40` `plain_dual`; `#1816`/`#1824`/`#1850`/`#1903` **`17/17`** mục tầng 1) giữ ngôn ngữ đời thường sạch + khuyến cáo y khoa rõ ràng; `THAP_THAN_MEANING`/`THAP_THAN_FAMILY` (`#1829`, `#1840` + `batTuMau.json`), `tong_cach_route.py` (`#1863`, P3 `#1880`), `benh_thuoc_detector.py` (`#1880`), `nu_menh.py` (`#1879`), `life_overview.py` (`#1894`), `thong_can.py` (`#1903`), và `marriage_compat.py` (`#1904`) sạch ngôn từ phong kiến/hù dọa.
- `holistic_verifier.py` đạt **`v6`** (`#1720`, đóng P3 `#1755`) nay phủ kín **`3/3` bề mặt** (`BatTuPanel`, `Bao Menh PDF`, `life_overview.py` `#1851` + `LifeOverviewModal.vue` `#1852`), nối động **`63` Định Lý Gốc Trung Đạo** (`#1940`), popup `plain_dual` LIVE (`#1921`, tự thử lại `#1943`), và đóng trọn **4/4 chốt múi giờ quốc tế** + `bao_menh_pdf` (`#1862`) + Đại Vận theo múi giờ người xem (`#1922`) + đổi `str(e)` sang `type(e).__name__` ở `ha_lac/cast.py` & `yi_wiki/luu_van.py` (`#1870`). `decisions/0057` hoàn tất thêm Mai Hoa 12 canh giờ (`#1934`, `#1948`), Liên Hoa × Bát Tự (`#1935`), Hà Lạc `384/384` lời hào Chu Dịch cổ + Ngô Tất Tố (`#1941`), và `Tổng Vận Đinh Mùi 2027` bảo toàn `ADR-0040` (`#1947`). `luu_nien.TU_HINH` là nguồn chân lý duy nhất toàn `engine/bat_tu/` (`#1561`, `#1566`); `classify_van_tue` chốt guard rỗng/`None` (`#1586`, `#1593`).

## Hệ quả & ràng buộc
- Mọi thay đổi tương lai trên các bảng nguồn bị khóa bởi cổng liên bảng `tests/test_dot310_layer1_plain_index.py` (**`435/435`**) và `tests/test_dot311_js_python_parity.py`.
