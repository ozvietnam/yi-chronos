# 36. Kiểm Chứng Vét Cạn `518.400` Lá Cho `767` Luật `tan_bien_cung.json` & Kiểm Toán `54` Luật `luat_van_han.json`

Chuyên khảo này khép kín nốt hai bảng luật cuối cùng của kho `data/tu_vi/`:
- `data/tu_vi/tan_bien_cung.json`: **`767` luật** *Tân Biên* phần II (**chỉ đọc**, giữ nguyên `26` luật `tuan_khong`/`triet_khong` Đèn Đỏ chờ quyết định).
- `data/tu_vi/luat_van_han.json`: **`54` luật** Đại Vận / Lưu Niên + **`22` mục `bo`**.

Mọi con số trích trực tiếp từ [`so-lieu-dot-70-tan-bien-lvh-518k.json`](so-lieu-dot-70-tan-bien-lvh-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_70_tan_bien_lvh.py` (**`29,83 s`**, đối chứng chéo **`0 / 230.100` sai lệch** trên `300` lá ngẫu nhiên cố định hạt giống `20261231` với `La.dung()` thật).

> Lưu ý cách đọc: phần xác suất, độ lệch giữa các bảng và lỗi cú pháp là **sự thật toán học tất định** của bộ mã hiện hành. Các câu diễn giải *Tân Biên* / *Trung Châu* thuộc di sản kinh nghiệm cổ nhân và tác giả tiền bối, không phải phán định số phận cứng.

---

## 1. Bức tranh tổng thể `tan_bien_cung.json` (`767` luật)

- **Luật chết `tuan_khong` / `triet_khong`:** đúng **`26 / 767`** luật (`0 / 518.400` do lệch mã `tuan_khong`/`triet_khong` so với `tuan`/`triet` của `nguyet_do.py`; giữ nguyên chờ phê duyệt).
- **Luật chết ngoài nhóm Tuần/Triệt:** **`0 / 741`** (`dead_non_tuan_triet_mas = []`; phép quét tính an trực tiếp `muon=False`, không mượn chính tinh cung đối cho cung vô chính diệu).
- **Bước nhảy ngược số trang (`trang`):** **`0`** (sắp đơn điệu sạch theo trang).
- **Độ lệch theo `3` bảng Tứ Hóa:** **`18 / 31` (`58,06%`)** luật đổi số lá kích hoạt; đáng chú ý nhất là:
  - `#20107` (`phu_mau`, `hoa_ky`, `co:thai_duong co:thai_am chi:suu,mui`): `mac_dinh`/`trung_chau` **`1.548`** → `toan_thu_gian_the` **`2.412`** (`+864`, **`+55,81%`**).
  - `#20373` (`no_boc`, `hoa_khoa`, `khi=""`): `43.632` (`mac_dinh`) vs `42.912` (`trung_chau`) vs `42.768` (`toan_thu_gian_the`).
  - `#20701` (`phu_the`, `hoa_khoa`, `khi=""`): `42.768` (`mac_dinh`) vs `43.488` (`trung_chau`/`toan_thu_gian_the`).
- **Luật hiếm nhất:** `#20278` (`dien_trach`, `hoa_tinh`, `co:tham_lang co:vu_khuc` = **`600`** lá), `#20279` (`dien_trach`, `linh_tinh`, cùng điều kiện = **`600`** lá), `#20107` (**`1.548`** lá).
- **Luật rộng nhất (lệch phân phối so với `1/12 = 43.200`):** `#20103` (`phu_mau`, `hoa_loc` = **`45.216`**, `+2.016` = `+4,67%`), `#20762` (`huynh_de`, `hoa_ky` = **`44.928`**, `+1.728`), `#20283` (`dien_trach`, `hoa_quyen` = **`44.784`**), `#20472` (`tat_ach`, `hoa_khoa` = **`44.640`**).

---

## 2. Phát hiện lỗi cú pháp rỗng đối số duy nhất toàn kho: `#20489` (`60,67%` dương tính giả)

Quét toàn bộ `data/tu_vi/*.json` cho mọi toán tử đòi đối số (`co, mot, khong, hoi, hoimot, khonghoi, it2, sang, sangmot, toi, toimot, hoisang, chi, can, chinam, gioi, ky, hoa, tai`) xác nhận chỉ có **duy nhất `1` lỗi**:

- **`tan_bien_cung.json` `#20489`** (`cung: "tat_ach"`, `sao: "thai_am"`, **`khi: "toi"`**, `loi: "Đau phổi."`, `trang: 173`).
- Do thiếu `:thai_am`, `doc_dieu_kien("toi")` tạo `ds = []`, khiến `len(thay) == len(ds)` trở thành `0 == 0` (**luôn đúng**).
- Tác động thực tế trên `518.400` lá:
  - Hành vi cũ (`khi: "toi"`): bật trên **`43.200`** lá (mọi lá có `Thái Âm` tại `Tật Ách`).
  - Đúng ý định (`khi: "toi:thai_am"` theo bảng `tan_bien`): chỉ **`16.992`** lá.
  - **Bắn nhầm dương tính giả** khi `Thái Âm` sáng (`7` chi `sang`, không có nhánh trung tính trong bảng *Tân Biên*): **`26.208 / 43.200` (`60,67%`)**.
*(Sẽ sửa dứt điểm `#20489` tách riêng khỏi `26` luật Tuần/Triệt và bổ sung cổng chặn rỗng đối số trong `doc_dieu_kien()` ở Đợt 71.)*

---

## 3. Kiểm toán tĩnh `luat_van_han.json` (`54` luật + `22` mục `bo`)

- **Hợp lệ cú pháp:** **`0`** điều kiện lỗi (`invalid_dk = []`).
- **Phân bố tầng:** `dai_van = 25`, `luu_nien = 44` (một số luật dùng chung cả hai tầng).
- **Phân bố cung:** `menh: 17`, `huynh_de: 11`, `dien_trach: 6`, `phu_the: 6`, `tai_bach: 6`, `tat_ach: 4`, `phu_mau: 2`, `quan_loc: 2`, `phuc_duc: 1`, `@thien_ma: 1`.
- **Dùng nhóm sao (`macro`, trên trường `khi`):** `$VSAT: 9`, `$SAT: 7`, `$CAT: 4`, `$PHUTA: 1`. *(Riêng trường `goc` có thêm `14` luật dùng macro; toàn bộ vẫn nạp sạch qua `luat_van._bang()`.)*
- **Bước nhảy ngược số trang:** **`1`** (`50054` trang `880` → `50055` trang `146`).
