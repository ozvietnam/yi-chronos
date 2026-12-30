# Chuyên khảo 51 — Kiểm định hành phụ (`3` sao song hành) và phân rã nhân quả độ lệch `HUNG THẮNG` `8,13×` (`17.280` lá)

> **Thời gian chạy:** **`9,55 s`** (`N = 20.000` phép hoán vị phân tầng theo sao, hạt giống `20261231`, + quét sống `17.280` lá phân tầng).
> **Số liệu gốc:** [`so-lieu-dot-109-hanh-phu-va-q27.json`](so-lieu-dot-109-hanh-phu-va-q27.json) · **Kịch bản:** [`kiem_chung_dot_109_hanh_phu_va_q27.py`](../../scripts/tu_vi_lab/kiem_chung_dot_109_hanh_phu_va_q27.py).
> **Tinh thần thực chứng:** *Tiếp nối Chuyên khảo `48` và `50`: kiểm định bác bỏ giả thuyết "hành phụ giải thích bảng độ sáng" và định lượng rõ nguyên nhân gây độ lệch nhãn `HUNG THẮNG` trong tổng quan hôn nhân.*

---

## 1. Bác bỏ giả thuyết hành phụ (`hanh_phu`) ở `3` sao song hành

Ba chính tinh mang hai hành (`Thất Sát: kim / hỏa`, `Cự Môn: thủy / thổ`, `Tham Lang: mộc / thủy`) được đối chiếu trực tiếp tỷ lệ khớp `thuận → sáng` / `nghịch → tối` trên cả `3` bảng độ sáng:

| Sao (`chính / phụ`) | *Toàn Thư* (chính vs phụ) | *Trung Châu* (chính vs phụ) | *Tân Biên* (chính vs phụ) |
| :--- | :---: | :---: | :---: |
| **`Thất Sát`** (`kim / hỏa`) | `6/8` (**`75,0%`**) vs `3/8` (`37,5%`) | `5/7` (**`71,43%`**) vs `2/8` (`25,0%`) | `3/10` (`30,0%`) vs `5/10` (`50,0%`) |
| **`Cự Môn`** (`thủy / thổ`) | `5/7` (**`71,43%`**) vs `2/7` (`28,57%`) | `7/9` (**`77,78%`**) vs `1/8` (`12,5%`) | `8/10` (**`80,0%`**) vs `1/10` (`10,0%`) |
| **`Tham Lang`** (`mộc / thủy`) | `3/5` (**`60,0%`**) vs `1/6` (`16,67%`) | `2/4` (**`50,0%`**) vs `1/6` (`16,67%`) | `4/8` (**`50,0%`**) vs `2/10` (`20,0%`) |

**Kiểm tra độ nhạy `14` sao (`20.000` phép hoán vị phân tầng theo sao):** mẫu số `chinh_match`/`phu_match` ở bảng trên chỉ xét các ô phân cực rõ thuộc `thuận ∪ nghịch` (loại `a_khac_b` và ô trung tính). Hoán đổi riêng `3` sao này từ `hanh_chinh` sang `hanh_phu` làm **mất hẳn tín hiệu ở *Toàn Thư* và *Trung Châu*** (còn *Tân Biên* vốn đã không vượt ngưỡng `Bonferroni` `0,008333` ở cả `2` chỉ số):

| Bảng độ sáng | `đồng hành` (hành chính) | `đồng hành` (đổi `3` sao sang hành phụ) | `thuận vs nghịch` (chính → phụ) |
| :--- | :---: | :---: | :---: |
| ***Toàn Thư*** | **`+20,43 pp` (`p = 0,00555`)** | `+11,22 pp` (`p = 0,182741`) | `p: 0,0074 → 0,111894` |
| ***Trung Châu*** | **`+24,87 pp` (`p = 0,0053`)** | `+7,67 pp` (`p = 0,301935`) | `p: 0,020799 → 0,524374` |
| ***Tân Biên*** | `+20,0 pp` (`p = 0,030348`) | `+6,83 pp` (`p = 0,335883`) | `p: 0,154592 → 0,672816` |

- **Kết luận:** **BÁC BỎ** giả thuyết hành phụ là yếu tố chính chi phối miếu–hãm. Chính **`hanh_chinh`** mới mang tín hiệu *đồng hành* cốt lõi của cổ thư (*Toàn Thư* và *Trung Châu*).

---

## 2. Phân rã nhân quả độ lệch `HUNG THẮNG` `8,13×` trong `panorama_hon_nhan` (`17.280` lá)

Trong `engine/tu_vi/phu_the/lien_cung.py:2051-2058`, mọi quy luật không có `is_cat = True` đều bị đẩy vào `canh_bao_cross` (`score_hung`):
- **`v3.22_sao_doi_cap_3_cung` (`total_pairs == 0`):** **`13.640 / 17.280` lá (`78,9352%`)** bị tính `+1` điểm `HUNG` (chỉ `3.022` lá = `17,49%` được tính `CÁT`).
- **`v3.128_thien_luong_phu_mau_am_tinh` (`is_cat = False`):** **`1.440 / 17.280` lá (`8,3333%`)** bị tính `+1` điểm `HUNG`.

Kịch bản phản thực tế (`counterfactual`) khi chuyển từng luật ra khỏi rổ `HUNG` (giữ nguyên mọi luật khác):

| Kịch bản | `HUNG THẮNG` | `TRUNG HÒA` | `CÁT THẮNG` | Tỷ số `HUNG / CÁT` |
| :--- | :---: | :---: | :---: | :---: |
| **Hiện hành (`baseline`)** | **`50,2662%`** (`8.686`) | `43,5532%` (`7.526`) | **`6,1806%`** (`1.068`) | **`8,13×`** |
| Tách `Q128` (*Ấm Tinh*) | `48,941%` (`8.457`) | `44,1609%` (`7.631`) | `6,8981%` (`1.192`) | `7,09×` |
| Tách `Q22` (`sao lẻ`) | **`32,7431%`** (`5.658`) | `56,7419%` (`9.805`) | **`10,515%`** (`1.817`) | **`3,11×`** |
| **Tách cả `Q22` + `Q128`** | **`31,5683%`** (`5.455`) | **`56,9387%`** (`9.839`) | **`11,4931%`** (`1.986`) | **`2,75×`** |

- **Chỉ riêng việc gán `Q22` (`sao lẻ`) và `Q128` (*Ấm Tinh*) vào rổ `HUNG` đã đẩy tỷ số `HUNG / CÁT` từ `2,75×` lên `8,13×`** (gần gấp **`3×`** mức độ bi quan giả tạo!). Khi nâng cấp tổng quan hôn nhân, nên tách thêm rổ **`trung tính / lưu ý`** thay vì nhị phân `CÁT / HUNG`.

---

## 3. Giới hạn phép kiểm

- Nghiên cứu không sửa mã `engine/`; phần kiểm định `Q27` chạy trên mẫu phân tầng `17.280` lá (`1/30` không gian `518.400`).
- Chỉ kiểm tra hoán đổi đơn thuần `chính → phụ` trên `3` sao song hành, chưa thử trọng số hỗn hợp (`0,5` chính + `0,5` phụ).
