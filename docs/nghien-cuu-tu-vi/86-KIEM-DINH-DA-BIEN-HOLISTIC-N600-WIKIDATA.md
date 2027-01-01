# Chuyên khảo 86 — Kiểm định đa biến `holistic_verifier` trên `N = 600` nhân vật lịch sử Wikidata

> **Mã nguồn tái lập `100%`:** [`scripts/tu_vi_lab/kiem_chung_dot_430_n600_holistic.py`](../../scripts/tu_vi_lab/kiem_chung_dot_430_n600_holistic.py) · **Số liệu:** [`so-lieu-dot-430-n600-holistic.json`](so-lieu-dot-430-n600-holistic.json) · **Mẫu công cộng:** [`cohort-lich-su-600-wikidata.json`](cohort-lich-su-600-wikidata.json) (`0-LLM`, `Zero-PII`, `SEED = 20270102`, `MC_PERMS = 20.000`, `16,13s`).

## 1. Mục tiêu & Kỷ luật chống p-hacking
Kiểm định khách quan mô-đun [`engine/tu_vi/holistic_verifier.py`](../../engine/tu_vi/holistic_verifier.py) (Thanh–Trọc toàn cục Tam phương Tứ chính + phổ khí chất 5 trục) trên trọn tập `N = 600` nhân vật lịch sử công cộng Wikidata (`300` `van_nghe` vs `300` `quan_chinh_khoa`, cân bằng `5` thời kỳ `1750–1949` × `10` chữ số năm `mod 10`, tách rời Cohort `100`, loại ngày `01/01` giả định).

Không điều chỉnh siêu tham số, không lọc mẫu, kiểm chứng theo `20.000` hoán vị khóa tầng (`era × year_mod_10`, `50` tầng) kèm hiệu chỉnh **Benjamini–Hochberg FDR (`q < 0,05`)**.

## 2. Kết quả chính (báo cáo trung thực `4` trục)

### M1 — Độ đa dạng chống Barnum (`179.700` cặp duy nhất = `600 × 599 / 2`)
| Lớp đo | TB Jaccard | Trung vị | P90 | Cặp trùng `100%` | Từ vựng |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chữ ký cấu trúc rời rạc (`mode`, `VCD`, `Tuần/Triệt`, `P1/P2`, sao Thanh/Trọc) | **`0,2676`** | `0,2500` | `0,4091` | `0,025%` | `98` |
| Văn bản `tier1_plain_vi.lines` (tập từ chữ thường) | **`0,6754`** | `0,6562` | `0,8939` | **`3,773%`** | `104` |

**Phát hiện sản phẩm thật:** cấu trúc lõi phân biệt lá số khá tốt (`0,2676`), nhưng **tầng văn bản `tier1_plain_vi.lines` lặp khung cao (`0,6754`)** vì `93,0%` lá số cùng kích hoạt câu `has_counterbalance` và chỉ dùng kho từ `104` từ cố định. Hướng cải tiến sản phẩm: đưa điểm khác biệt cụ thể theo nhóm sao/cung nổi trội vào Tầng 1 để hạ trùng lặp câu chữ mà không gán nhãn định mệnh.

### M2 — Tỷ lệ nền & độ lệch cấu trúc (`anchor = Ngọ 12:00`)
- Chế độ Thanh–Trọc: `can_bang_dan_xen = 274` (`45,7%`), `tro_luc_troi = 209` (`34,8%`), `ma_sat_troi = 117` (`19,5%`), entropy `1,5063` bit.
- `thanh_ratio` TB `0,6307 ± 0,1506`; `troc_ratio` TB `0,3693`; `vo_chinh_dieu_menh = 17,33%`; `has_counterbalance = 93,0%`.
- **Phát hiện lệch cơ học ở trục `"Thực tế & kỷ luật"`:** chỉ xuất hiện làm `primary_style` ở **`16/600` (`2,67%`)** so với `130–157/600` (`21,7%–26,2%`) ở 4 trục còn lại (TB `11,96%` so với `18,35%–25,81%`). Nguyên nhân trực tiếp từ thiết kế `engine/tu_vi/holistic_verifier.py`: nhóm `thuc_te` chỉ có **`2` chính tinh** (`Vũ Khúc`, `Liêm Trinh`) trong khi `4` nhóm kia đều có **`3` chính tinh**.

### M3 — Phân biệt miền (`quan_chinh_khoa` vs `van_nghe`, `20.000` hoán vị, BH-FDR)
| Chỉ tiêu | AUROC | TB Quân–Chính–Khoa | TB Văn–Nghệ | `p` (2 phía) | `q` (BH-FDR) | Ý nghĩa `q<0,05` |
| --- | ---: | ---: | ---: | ---: | ---: | :---: |
| `thanh_ratio` | `0,4903` | `0,6279` | `0,6335` | `0,678416` | `0,99925` | Không |
| `axis_tu_chu` | `0,4942` | `19,0533` | `19,6700` | `0,791610` | `0,99925` | Không |
| `axis_muu_luoc` | `0,4891` | `25,3033` | `26,3233` | `0,620219` | `0,99925` | Không |
| `axis_hanh_dong` | `0,5175` | `19,3133` | `17,3867` | `0,418329` | `0,99925` | Không |
| `axis_thuc_te` | `0,5000` | `11,9667` | `11,9433` | `0,999250` | `0,99925` | Không |
| `axis_ket_noi` | `0,4976` | `24,3633` | `24,6767` | `0,911254` | `0,99925` | Không |
| `multivariate_5axis_loeo_centroid` | `0,4451` | `-0,1784` | `0,0666` | `0,076046` | `0,532323` | Không |

- **Kết luận trung thực:** **`0/7`** chỉ tiêu đạt ý nghĩa thống kê sau BH-FDR (`q >= 0,532323`; riêng mô hình đa biến `LOEO` unit-centroid được **refit hoàn toàn trong từng vòng hoán vị** để tránh ép thấp `p` giả tạo). Tương quan Spearman giữa `thanh_ratio` và tuổi đỉnh cao (`n = 566`): `rho = -0,0146`, `p = 0,728028` (không có tín hiệu). Mô hình không được quảng bá như công cụ dự báo nghề nghiệp hay tuổi thành đạt.

### M4 — Độ nhạy thiếu giờ sinh (`12` địa chi × `600` = `7.200` lá số)
- Tỷ lệ đổi `primary_style_vi` khi xoay qua `12` giờ: **`100,0%` (`600/600` nhân vật)**; trung bình **`3,978`** nhãn nổi bật khác nhau trên mỗi người.
- `within_person_thanh_sd = 0,1476` vs `between_person_thanh_mean_sd = 0,0739` → **tỷ số tín hiệu / nhiễu giờ sinh `SNR = 0,5006`** (nhiễu giờ sinh lớn gấp **`2×`** biến thiên theo ngày sinh).
- `AUROC` của `thanh_ratio` qua `12` giờ dao động từ **`0,4390` (Hợi)** đến **`0,5179` (Dậu)**, trung bình **`0,4880`**.

## 3. Giới hạn & Hành động tiếp theo
1. Vì `SNR = 0,5006` và `100%` đảo nhãn theo giờ sinh, dữ liệu Wikidata **không có giờ sinh** không thể xác nhận hay bác bỏ hoàn toàn các quy tắc phụ thuộc giờ sinh — cần bộ dữ liệu có giờ sinh thật được ghi chép tin cậy nếu muốn kiểm định xa hơn.
2. **Việc kỹ thuật ưu tiên từ số liệu thật:**
   - Cân bằng mật độ sao nền (chia theo số sao của nhóm hoặc ghi rõ tỷ lệ nền `2/14` vs `3/14`) cho trục `"Thực tế & kỷ luật"` trong `holistic_verifier.py`.
   - Làm giàu diễn đạt cụ thể trong `tier1_plain_vi.lines` để hạ Jaccard văn bản từ `0,6754` xuống dưới `0,45` (chống cảm giác na ná kiểu Barnum).
