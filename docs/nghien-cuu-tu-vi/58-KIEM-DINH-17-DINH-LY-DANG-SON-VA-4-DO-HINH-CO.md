# Chuyên khảo 58 — Kiểm định `17` định lý *Đằng Sơn* Q1 (`dang_son_verify.py`) và `4` đồ hình cổ (`do_hinh_co.py`)

> **Phạm vi kiểm chứng:** Tách bạch thực chứng toàn bộ `17` phép kiểm kế thừa từ *Đằng Sơn* (*《Tử Vi Hoàn Toàn Khoa Học》* Q1) trong `engine/tu_vi/dang_son_verify.py` và cấu trúc toán học thuần túy của `4` đồ hình cổ trong `engine/tu_vi/do_hinh_co.py`.
>
> **Phương pháp:** Kiểm định hoán vị **Monte Carlo** (xáo trộn ngẫu nhiên lặp lại để tính xác suất ngẫu nhiên `p-value`) với `N = 20.000` phép hoán vị (`seed = 131`) trên cả `3` bảng độ sáng (*Tân Biên*, *Toàn Thư Hán*, *Trung Châu*), áp dụng hiệu chỉnh đa giả thuyết **Bonferroni** (siết ngưỡng ý nghĩa để tránh dương tính giả khi thử nhiều phép cùng lúc): `α₁₂ = 0,05 / 12 = 0,004167`.
>
> **Dữ liệu tái lập:** `docs/nghien-cuu-tu-vi/so-lieu-dot-131.json` (`scripts/tu_vi_lab/kiem_chung_dot_131.py`).
> **Khóa hồi quy:** `tests/tu_vi_lab/test_kiem_chung_dot_131.py`.

---

## Tóm tắt kết quả cốt lõi

1. **Trong `17` định lý *Đằng Sơn*, cần chia làm `3` nhóm rõ rệt:**
   - **Đúng tuyệt đối theo đại số an sao / quy ước phái** (khép kín `10/10` hoặc `12/12`): `loc_quyen_walk`, `loc_ton_kinh_da`, `dao_ma_cai_sat`, `tu_mo_tu_duong`, `menh_than_chu`, `tuan_triet`, `luu_ha_school` (riêng nhánh *Đằng Sơn*, khác *Thái Thứ Lang* ở `Canh, Đinh`), `khoi_viet_school` (nhánh truyền thống), và cấu trúc chùm của `hoa_ky_structure`.
   - **Gợi ý thống kê yếu–trung bình trên `168`/`161` ô độ sáng, nhạy theo sách và theo thang điểm:** *Trường Sinh* chỉ chạm sát ranh `α₁₂ = 0,004167` ở *Tân Biên* (`p_free = 0,0041`, `p_within_star = 0,00425` **trượt nhẹ ngưỡng**); *Ngũ Hành sao × cung* vượt `α₁₂` ở *Toàn Thư Hán* (`161` ô chuẩn, `r = 0,2555`, `p_within_star = 0,00305`) nhưng trượt rõ ở *Tân Biên* (`r = 0,1526`, `p_within_star = 0,067647`). **Không nên tuyên bố hai quy luật này là công thức sinh tuyệt đối**; chúng chỉ là xấp xỉ yếu, bổ sung cho quy luật trục đối cung mạnh hơn nhiều đã chứng minh ở Chuyên khảo `52–53`.
   - **Chưa cân bằng / không có ý nghĩa thống kê / lệch phái:** `conservation` (`6` dương / `8` âm, nhị thức 2 phía `p = 0,7905`), `tu_hoa_balance` (`15` dương / `25` âm, nhị thức 2 phía `p = 0,1539`), `hoa_linh_school` (`engine` theo truyền thống `12/12`, lệch *Đằng Sơn* ở `3/12` chi `Dậu, Sửu, Tỵ` = `9/12`), và `bat_quai_ngu_hanh` (`7/8` khớp, `Thiên Đồng` lệch; xác suất nhị thức 1 phía so với `1/5` là `p = 0,000084`, đáng chú ý nhưng cần lưu ý kích thước mẫu nhỏ `n = 8`, `6/14` sao không gắn quẻ và phân bố hành gốc `14` chính tinh không đều: `thủy: 5, thổ: 3, mộc: 2, hỏa: 2, kim: 2`).
2. **`4` đồ hình cổ trong `do_hinh_co.py` mang tính chất toán học rời rạc rất chặt chẽ (độc lập với mọi lời luận số phận):**
   - *Tiên Thiên Bát Quái:* `8/8` mục có hướng (`4` cặp đối tâm không thứ tự) thỏa phép bù bit nhị phân `a ⊕ b = 7` trong `Z₂³`.
   - *Lạc Thư:* `8/8` hàng/cột/chéo đều tổng `15` — là **ma phương chuẩn `3×3` duy nhất** mô-đun nhóm đối xứng hình vuông `D₄` (`8 / 362.880 = 1 / 45.360`).
   - *Hà Đồ:* `5/5` cặp sinh–thành có hiệu bằng `5` và trái tính chẵn/lẻ.
   - *Hậu Thiên Bát Quái:* phân bố `5` hành trên `8` quẻ gồm `mộc: 2, thổ: 2, kim: 2, hỏa: 1, thủy: 1`.

---

## 1. Kiểm định hoán vị `Monte Carlo` (`N = 20.000`) trên `3` bảng độ sáng

> **Ghi chú minh bạch về thang điểm (`scale sensitivity`) & cỡ mẫu `161` ô:** Hàm nội bộ trong `dang_son_verify.py` dùng thang `mieu_vuong_ham.json` (`miếu=4, vượng=3, đắc=2, bình=1, lạc=-1, hãm=-2`) và `_REL_STRENGTH` (`2, 2, 0, -1, -2`), cho `r = 0,2081` (*Trường Sinh*) và `r = 0,1332` (*Ngũ Hành*, `n = 168`). Để so sánh công bằng xuyên suốt `3` bảng sách (*Tân Biên*, *Toàn Thư Hán*, *Trung Châu*), `kiem_chung_dot_131.py` chuẩn hóa trên thang tuyến tính chung (`miếu=4, vượng=3, đắc=2, lợi=1,5, bình=1, nhàn=0,5, lạc=0,5, hãm/bất đắc=0` — lưu ý gộp bậc `"bất đắc" = "hãm" = 0,0` trong *Toàn Thư Hán*, còn `mieu_vuong_ham.json` thực tế có `0` ô `"lạc"`; quan hệ ngũ hành `2,0 / 1,5 / 1,0 / 0,5 / 0,0`). Với *Toàn Thư Hán*, bộ đọc lọc đúng `ghi_chu_ban_in` như `_bang_theo_hinh()` (`engine/tu_vi/mieu_vuong_ham.py`), loại ô trùng `Phá Quân` tại `Mùi` để giữ đúng **`161` ô chuẩn**.

| Bảng độ sáng (`n` ô) | Mô hình kiểm | `r_obs` | `p_free` (2 phía) | `p_within_star` (2 phía) | Vượt `Bonferroni` `α₁₂ = 0,004167`? |
| --- | --- | ---: | ---: | ---: | --- |
| *Tân Biên* (`168`) | *Trường Sinh* | `0,2239` | `0,0041` | `0,00425` | Sát ngưỡng: qua `free`, **trượt nhẹ `within_star`** (`+0,000083`) |
| *Tân Biên* (`168`) | *Ngũ Hành sao × cung* | `0,1526` | `0,050997` | `0,067647` | **Không vượt** |
| *Toàn Thư Hán* (`161`) | *Trường Sinh* | `0,1651` | `0,035448` | `0,034598` | **Không vượt** |
| *Toàn Thư Hán* (`161`) | *Ngũ Hành sao × cung* | **`0,2555`** | **`0,0014`** | **`0,00305`** | **Vượt cả hai** |
| *Trung Châu* (`168`) | *Trường Sinh* | `0,1816` | `0,020049` | `0,021849` | **Không vượt** |
| *Trung Châu* (`168`) | *Ngũ Hành sao × cung* | `0,2272` | `0,0033` | `0,0051` | Qua `free`, **trượt `within_star`** |

**Nhận xét khoa học (tránh thổi phồng):**
- Hai phép kiểm trong *từng sao* (`p_within_star`, giữ nguyên phân bố mức sáng vốn có của mỗi sao) chặt hơn hoán vị tự do.
- Trên tiêu chuẩn chặt này, chỉ duy nhất **`Ngũ Hành sao × cung` trên *Toàn Thư Hán* (`161` ô)** (`r = 0,2555`, `p = 0,00305`) vượt `α₁₂ = 0,004167`.
- *Đằng Sơn* Tập 1 (tr. 18) từng ghi nhận *ngũ hành chỉ là phép tính gần đúng*, do đó tương quan yếu `r ≈ 0,13–0,26` (chỉ giải thích khoảng `r² ≈ 1,8%–6,5%` phương sai!) nhất quán với nhận định đó: **kinh nghiệm cổ nhân có chứa quy luật xấp xỉ, nhưng phần lớn độ sáng được ấn định bởi truyền thừa trục đối cung và cặp Nhật–Nguyệt.**

Trung bình thang `dang_son_verify.py` trên *Tân Biên* (`n = 168`): `đồng hành = 2,147`, `cung sinh sao = 1,5`, `sao sinh cung = 1,375`, `sao khắc cung = 1,344`, `cung khắc sao = 1,0`.

---

## 2. Phân loại toàn bộ `17` định lý *Đằng Sơn* Q1

### 2.1. Nhóm A — Đúng theo đại số an sao / nhất quán phái (tất định)

| Tên phép kiểm | Kết quả thực chứng | Ghi chú trung thực |
| --- | --- | --- |
| `loc_quyen_walk` | `loc_match = 10/10`, `quyen_match = 10/10` (`perfect: true`) | Chuỗi bước *Lộc–Quyền* khép kín trong bảng `10` can |
| `hoa_ky_structure` | `duong_match_tu_vi_chum_minus_tuvi: true` | `5` can dương = chùm *Tử Vi* bỏ *Tử Vi*; `5` can âm kéo thêm *Xương/Khúc* |
| `star_hoa_participation` | `phu_tuong_sat_never_hoa: true`, `co_nguyet_vu_full_hoa: true` | *Phủ, Tướng, Sát* không hóa; *Cơ, Âm, Vũ* đủ `4` hóa; *Tử Vi, Lương* không *Kỵ* |
| `loc_ton_kinh_da` | `tien_kinh_hau_da = 10/10`, `avoids_tu_mo = 10/10`, `matches_season = 10/10` | Hệ quả trực tiếp từ bảng `Lộc Tồn` tránh `4` góc *Tứ Mộ* |
| `dao_ma_cai_sat` | `12/12` cả `4` sao (`Mộc Dục, Bệnh, Mộ, Tuyệt`) & `dao_sat_tam_hop = 12/12` | Đồng nhất với vòng *Trường Sinh* |
| `tu_mo_tu_duong` | `4/4` năm *Tứ Mộ*, khớp `Long Đức` `4/4`, `Đào Hoa – Thiên Không` `4/4` | Đúng theo nhánh *Tứ Dương* của *Đằng Sơn* |
| `menh_than_chu` | `menh_chu_match = 12/12`, `than_chu_match = 12/12` (`Tý = Linh Tinh`) | Đã hết lệch thiếu *Linh Tinh* |
| `tuan_triet` | `triet_match = 10/10`, `thai_tue_never_in_tuan: true` | Đúng định nghĩa Triệt và Tuần |
| `luu_ha_school` | `10/10` theo *Đằng Sơn*; khác *Thái Thứ Lang* tại `Canh, Đinh` | Khác biệt **trường phái**, không phải lỗi đúng/sai tuyệt đối |
| `khoi_viet_school` | `10/10` truyền thống (`Canh = Sửu/Mùi`, `Kỷ = Thân/Tý`) | Khớp nhánh *Đằng Sơn* ghi nhận |

### 2.2. Nhóm B — Tổ hợp, nhị thức và khác biệt trường phái (cần đọc thận trọng)

| Tên phép kiểm | Kết quả đo | Phép kiểm xác suất nền | Đánh giá khoa học |
| --- | --- | --- | --- |
| `tam_hop` | `Tử–Vũ–Liêm` (`hỏa→thổ→kim`) & `Sát–Phá–Tham` (`kim→thủy→mộc`) đều là chuỗi sinh | `1` tam hợp ngẫu nhiên: `30/125 = 0,24`; `4` bộ độc lập: `0,003318` | `14` chính tinh không chia thành `4` tam hợp rời; riêng `2` bộ nêu đích danh thì `0,24² = 5,76%` |
| `bat_quai_ngu_hanh` | `7/8` sao khớp hành quẻ (*Thiên Đồng* lệch; `6/14` sao không gắn quẻ) | Nhị thức 1 phía so với `1/5`: **`p = 0,000084`** | Tín hiệu đáng chú ý nhưng mẫu nhỏ (`n = 8`) và hành gốc `14` sao không đều (`thủy:5, thổ:3, mộc:2, hỏa:2, kim:2`) |
| `conservation` | `6` dương / `8` âm (`balanced_raw: false`) | Nhị thức 2 phía so với `0,5`: **`p = 0,7905`** | Chưa cân ở bảng truyền thống; cần bộ giá trị "cộng hưởng" nếu muốn kiểm giả thuyết riêng của tác giả |
| `tu_hoa_balance` | `15` dương / `25` âm (`Lộc 4/6, Quyền 4/6, Khoa 3/7, Kỵ 4/6`; sao phụ `3/3`) | Nhị thức 2 phía so với `0,5`: **`p = 0,1539`** | Lệch âm nhẹ theo hướng số lượng, **không** bác bỏ cân bằng ngẫu nhiên ở `α = 0,05` |
| `hoa_linh_school` | `12/12` theo truyền thống; `9/12` theo hiệu chỉnh *Đằng Sơn* | Lệch `3` chi `Dậu, Sửu, Tỵ` (`engine: [Mão, Tuất]` vs *Đằng Sơn*: `[Tuất, Mão]`) | Khác biệt **bản in / trường phái**, tôn trọng cả hai và giữ rõ xuất xứ |

---

## 3. Kiểm toán toán học `4` đồ hình cổ (`do_hinh_co.py`)

| Đồ hình | Cấu trúc toán học kiểm chứng | Kết quả vét cạn |
| --- | --- | --- |
| **Tiên Thiên Bát Quái** | Phép bù bit nhị phân trên `Z₂³` (`a ⊕ b = 7`) giữa mỗi quẻ và `doi_tam` | **`8 / 8` mục có hướng thỏa mãn** (`4` cặp đối tâm: `Càn↔Khôn`, `Tốn↔Chấn`, `Khảm↔Ly`, `Cấn↔Đoài`) |
| **Lạc Thư** | Ma phương chuẩn `3×3` (đủ `1..9`, tổng `3` hàng + `3` cột + `2` chéo = `15`) | **`8 / 8` đường = `15`**; vét cạn `9! = 362.880` hoán vị chỉ có đúng **`8`** ma phương (`1 / 45.360` — duy nhất mô-đun `D₄`) |
| **Hà Đồ** | `5` cặp *(sinh, thành)* cách nhau `5` đơn vị và khác tính chẵn/lẻ | **`5 / 5` cặp hiệu `= 5`** và **`5 / 5` trái chẵn/lẻ** (`1–6, 2–7, 3–8, 4–9, 5–10`) |
| **Hậu Thiên Bát Quái** | Phân bố ngũ hành trên `8` quẻ (theo mùa/phương vị) | `mộc: 2`, `thổ: 2`, `kim: 2`, `hỏa: 1`, `thủy: 1` (không đều hoàn toàn do `hỏa/thủy` chỉ có `1` quẻ) |

---

## 4. Kết luận & giới hạn nghiên cứu

- **Khẳng định chắc chắn:** Phần toán học rời rạc của `do_hinh_co.py` (*Z₂³*, ma phương `D₄`, đồng dư `mod 5`) và các bất biến an sao tất định trong `dang_son_verify.py` đúng tuyệt đối và tái lập được `100%`.
- **Tôn trọng nhưng không tuyệt đối hóa:** Các mô hình độ sáng *Trường Sinh* (`r = 0,1651–0,2239`) và *Ngũ Hành sao × cung* (`r = 0,1526–0,2555`) chỉ là **xấp xỉ yếu** (giải thích `≤ 6,5%` phương sai); bản thân *Đằng Sơn* cũng thừa nhận ngũ hành là xấp xỉ. Không dùng hai mô hình này để suy đoán số phận hay thay thế bảng độ sáng gốc của từng phái.
- **Không sửa mã vận hành `engine/` hay dữ liệu `data/`** trong chuyên khảo này.
