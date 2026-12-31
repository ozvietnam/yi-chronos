# 82. Thiên Lệch Nhân Khẩu Học Của 14 Họ Phổ Biến Việt Nam Trên Bảng Số `1–9`

> **Phạm vi học thuật:** Tiếp nối [Chuyên khảo 81](81-KIEM-DINH-THIEN-LECH-NGON-NGU-BANG-1-9.md), chuyên khảo này tách riêng tác động **nhân khẩu học thuần túy** của `14` họ phổ biến Việt Nam (tổng thô **`89,1%`** dân số, theo tổng hợp công khai từ Lê Trung Hoa, *Họ và tên người Việt Nam*, NXB Khoa học Xã hội) thông qua công cụ `scripts/tu_vi_lab/kiem_dinh_ho_viet_nam_1_9.py`. **Không** dùng dữ liệu cá nhân, **không** trích dẫn ấn phẩm đang khóa bản quyền, và **không** can thiệp giao diện người dùng.

---

## 1. Vì sao phải tách riêng phần "Họ" ở Việt Nam?

Trong bảng chữ số Pythagoras (`A=1..I=9`, `J=1..R=9`, `S=1..Z=8`), riêng họ **`NGUYỄN`** (`38,4%` dân số; chuẩn hóa trong nhóm `14` họ = `43,1%`) khi gấp dấu thành `NGUYEN` cho dãy chữ số **`[5, 7, 3, 7, 5, 5]`** — tức **`3` chữ số `5` (`50%`)**, **`2` chữ số `7` (`33,3%`)**, **`1` chữ số `3` (`16,7%`)**, và **khuyết trọn `6` chữ số (`1, 2, 4, 6, 8, 9`)**.

Độ dài trung bình có trọng số của phần họ trong nhóm `14` họ là **`4,5208` chữ cái** (chiếm xấp xỉ **`35%–45%`** tổng độ dài một họ tên 3–4 chữ gồm `10–15` chữ cái).

## 2. Phân phối chữ số `1–9`: Chỉ phần họ & mô hình phối trộn

- **Biến thể Bắc:** `Hoàng` (`5,1%`) & `Vũ` (`3,9%`).
- **Biến thể Nam:** `Huỳnh` (`5,1%`) & `Võ` (`3,9%`). *(Lưu ý thú vị: `Huỳnh = [8,3,7,5,8]` vs `Hoàng = [8,6,1,5,7]` giữ nguyên `1` chữ số `7`, tăng `8`/`3`, giảm `1`/`6`; đồng thời `Võ = [4,6]` vs `Vũ = [4,3]` bù lại một phần số `6` và kéo mức tăng ròng của số `3` về `13,73% → 14,03%`.)*
- **Mô hình phối trộn (`w_surname = 0,35 / 0,40 / 0,45`):** Trộn tuyến tính giữa xác suất phần họ (Bắc) và tần suất chữ cái tiếng Việt đo từ kho học thuật (**`83` tệp / `175.836` chữ cái** `docs/nghien-cuu-tu-vi/*.md` bao gồm tệp này).

| Số | Chữ | Đều `1/9` | Chỉ họ (Bắc) | Chỉ họ (Nam) | Trộn `w=0,35` | Trộn `w=0,40` | Trộn `w=0,45` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | AJS | 11,11% | 7,40% | 6,13% | 11,01% | 10,73% | 10,45% |
| 2 | BKT | 11,11% | **3,23%** | **3,23%** | 8,10% | 7,73% | 7,35% |
| 3 | CLU | 11,11% | 13,73% | 14,03% | 15,07% | 14,97% | 14,87% |
| 4 | DMV | 11,11% | **3,85%** | **3,85%** | **6,07%** | **5,90%** | **5,72%** |
| 5 | ENW | 11,11% | **37,16%** | **37,16%** | **23,38%** | **24,44%** | **25,50%** |
| 6 | FOX | 11,11% | **2,51%** | **2,21%** | 7,01% | 6,67% | 6,32% |
| 7 | GPY | 11,11% | **24,43%** | **24,43%** | 14,35% | 15,12% | 15,90% |
| 8 | HQZ | 11,11% | 4,47% | 5,73% | 8,17% | 7,89% | 7,60% |
| 9 | IR | 11,11% | **3,23%** | **3,23%** | 6,84% | 6,56% | 6,29% |

## 3. Khoảng cách & xác suất báo cờ giả (`L = 15`, `5.000` phép thử, `seed=20270102`)

| Kịch bản | `TVD` vs `1/9` | `KL` (*nats*) | `N` tối thiểu ($\lambda \ge 15{,}5073$) | `P(>=1 số thiếu)` | Trội nhất số `5` (*) | Trội nhất số `7` (*) | Thiếu số `4` | Thiếu số `6` | Thiếu số `9` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Chỉ họ (Bắc) | `0,4199` | `0,4415` | **`15`** | — | — | — | — | — | — |
| Chỉ họ (Nam) | `0,4229` | `0,4432` | **`15`** | — | — | — | — | — | — |
| Trộn `w=0,35` | `0,1946` | `0,1026` | **`68`** | `94,38%` | `57,30%` | `20,92%` | `38,48%` | `33,28%` | `35,74%` |
| Trộn `w=0,40` | `0,2120` | `0,1191` | **`58`** | **`95,36%`** | **`59,96%`** | `22,14%` | `38,78%` | `35,78%` | `35,96%` |
| Trộn `w=0,45` | `0,2293` | `0,1370` | **`50`** | `95,62%` | `62,60%` | `24,14%` | `42,00%` | `36,82%` | `36,68%` |

*(*) `dominant_rate_by_digit` tính mọi chữ số đồng hạng cao nhất (`cnt == max_c`) nên tổng qua 9 chữ số có thể lớn hơn `100%`.*

## 4. Kết luận phương pháp luận & cảnh báo hiệu ứng *Barnum*

1. **Riêng phần họ đã lệch `TVD ≈ 0,42` (gấp ~`3,7×` mức văn xuôi tiếng Việt `0,1139` ở Chuyên khảo 81, `82` tệp):** Chỉ cần **`15` chữ cái** (khoảng `3` họ) đã bác bỏ giả thuyết đều `1/9` ở mức $\alpha = 0{,}05$.
2. **Hiệu ứng nhân khẩu học khổng lồ ở số `5` và số `7`:** Trong mô hình trộn `w = 0,40`, riêng cơ cấu `14` họ phổ biến đẩy số `5` lên **`24,44%`** (trội nhất **`59,96%`** số chuỗi `15` chữ — đúng `6/10` trường hợp) và số `7` lên **`15,12%`**, đồng thời khiến **`95,36%`** chuỗi bị khuyết ít nhất `1` chữ số (`4`: `38,78%`, `9`: `35,96%`, `6`: `35,78%`).
3. **Yêu cầu minh bạch bắt buộc trước khi hiển thị cho người dùng Việt:** Mọi công cụ phân tích tần suất chữ số từ họ tên tại Việt Nam **phải tách riêng đóng góp của họ và so với tỷ lệ nền tiếng Việt có trọng số họ**, tuyệt đối không gán nhãn "thiếu/trội đặc biệt" theo ngưỡng ngây thơ `L / 9`.
4. **Giới hạn phương pháp:** Tỷ trọng `14` họ chỉ là ước lượng tổng hợp công khai (~`89,1%` dân số, chưa tính phân bố khác biệt theo vùng miền/dân tộc hay tên đệm `Văn`/`Thị` rất phổ biến — sẽ càng khuếch đại số `5`/`4`/`2`/`8` nếu đưa thêm!). Bước tiếp theo cần đối chứng với dữ liệu thống kê tần suất tên đệm công khai ẩn danh nếu muốn mô hình hóa chính xác hơn.
