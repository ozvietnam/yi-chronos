# 81. Kiểm Định Thiên Lệch Ngôn Ngữ Tự Nhiên Trên Bảng Tần Suất `1–9` (Hệ Pythagoras)

> **Phạm vi học thuật:** Chuyên khảo này chỉ trình bày kết quả **toán học – thống kê thuần túy** từ công cụ `scripts/tu_vi_lab/kiem_dinh_bang_tan_suat_1_9.py` (PR `#893`, commit `9f0905a92`), chuẩn bị cho Bước 4 của [Chuyên khảo 80](80-SAN-SANG-MO-KHOA-CAMPBELL-1931-2027-01-01.md). **Không** trích dẫn ấn phẩm đang khóa bản quyền, **không** dùng họ tên người thật, và **không** can thiệp giao diện người dùng.

---

## 1. Câu hỏi kiểm định

Khi ánh xạ bảng chữ cái Latin sang 9 chữ số Pythagoras (`A=1..I=9`, `J=1..R=9`, `S=1..Z=8`), nhiều cách đọc phổ biến lấy ngưỡng trung bình ngây thơ `L / 9` (tức giả định ngầm xác suất đồng đều **`1/9 ≈ 11,11%`** cho mỗi chữ số). Câu hỏi đặt ra là:

1. Riêng **cấu trúc bảng chữ cái `A..Z`** (`26` chữ) đã làm lệch xác suất bao nhiêu?
2. Tần suất tự nhiên của **tiếng Anh** và **tiếng Việt** làm lệch xác suất bao nhiêu so với `1/9`?
3. Với một chuỗi tên ngẫu nhiên thuần xác suất dài **`L = 15`** chữ cái, tỷ lệ báo cờ "thiếu số" hay "trội nhất" giả là bao nhiêu?

## 2. Dữ liệu & phương pháp đo (tái lập 100%)

- Lệnh tái lập: `PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_dinh_bang_tan_suat_1_9.py --trials 5000 --length 15 --seed 20270101 --json`
- **4 phân phối nền đối chiếu:**
  - `uniform_1_9`: xác suất đồng đều `1/9` mỗi chữ số.
  - `uniform_az_26`: `26` chữ cái đồng khả năng (`1..8` nhận `3/26 ≈ 11,54%`, riêng **`9 (I, R)`** chỉ nhận **`2/26 ≈ 7,69%`**).
  - `english_lewand_2000`: bảng tần suất chữ cái tiếng Anh công khai của Robert Lewand (2000), *Cryptological Mathematics* (chuẩn hóa từ tổng `99,999%` về `1,0`).
  - `vietnamese_repo_corpus`: đo trực tiếp tại snapshot **`HEAD` của PR `#902` (`82` tệp** `docs/nghien-cuu-tu-vi/*.md` — **bao gồm chính tệp này**, tổng **`173.009` chữ cái** sau khi loại khối mã, mã nội tuyến, URL, gấp dấu Unicode `NFKD`, `đ/Đ → d/D`, và bật `strict_native_syllables=True` để loại `F, J, W, Z`). *(Lưu ý tự quy chiếu: vì glob quét toàn thư mục `docs/nghien-cuu-tu-vi/*.md`, khi thêm chuyên khảo mới tổng số chữ tăng nhẹ — ví dụ `ab31cbc4`: `81` tệp / `170.016` chữ, `TVD = 0,1140`, `KL = 0,0340`, `N = 221`; `9f0905a92`: `81` tệp / `170.864` chữ, `TVD = 0,1139`, `KL = 0,0339`, `N = 222`.)*
- **Kiểm định thống kê:** Tính chính xác hàm gamma không đầy đủ chuẩn hóa $Q(df/2, \chi^2/2)$ (sai số kiểm chéo `< 1e-13`), khoảng cách biến thiên toàn phần (`TVD`), phân kỳ Kullback–Leibler (`D_KL`, đơn vị *nats*), và cỡ mẫu tối thiểu `N` sao cho tham số lệch tâm $\lambda = \chi^2(Np, Nq) \ge 15{,}5073$ (`df = 8`, $\alpha = 0{,}05$).

## 3. Bảng kết quả thực nghiệm

| Số | Chữ | Đều `1/9` | Đều `A–Z` (`26`) | Tiếng Anh (Lewand 2000) | Tiếng Việt (`82` tệp, `173.009` chữ) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | AJS | 11,11% | 11,54% | 14,65% | 12,96% |
| 2 | BKT | 11,11% | 11,54% | 11,32% | 10,72% |
| 3 | CLU | 11,11% | 11,54% | 9,57% | **15,82%** |
| 4 | DMV | 11,11% | 11,54% | 7,64% | **7,26%** |
| 5 | ENW | 11,11% | 11,54% | **21,81%** | **15,95%** |
| 6 | FOX | 11,11% | 11,54% | 9,89% | 9,42% |
| 7 | GPY | 11,11% | 11,54% | **5,92%** | 8,92% |
| 8 | HQZ | 11,11% | 11,54% | 6,26% | 10,16% |
| 9 | IR | 11,11% | **7,69%** | 12,95% | 8,80% |

## 4. Khoảng cách & xác suất báo cờ giả (`L = 15`, `5.000` phép thử)

| Phân phối | `TVD` vs `1/9` | `KL` (*nats*) | `N` tối thiểu ($\lambda \ge 15{,}5073$) | `P(>=1 số thiếu)` | Thiếu số `4` | Trội nhất số `5` (*) | Trội nhất số `3` (*) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `uniform_1_9` | `0,0000` | `0,0000` | `—` | `88,02%` | `16,48%` | `17,38%` | `17,14%` |
| `uniform_az_26` | `0,0342` | `0,0066` | `1.311` | `87,96%` | `16,38%` | `19,20%` | `18,80%` |
| `english_lewand_2000` | `0,1629` | `0,0819` | **`88`** | **`93,28%`** | `30,84%` | **`52,42%`** | `10,40%` |
| `vietnamese_repo_corpus` | `0,1139` | `0,0339` | **`222`** | **`91,38%`** | **`32,62%`** | **`32,84%`** | **`31,32%`** |

*(*) `dominant_rate_by_digit` tính mọi chữ số đồng hạng cao nhất (`cnt == max_c`) nên tổng qua 9 chữ số có thể lớn hơn `100%`.*

## 5. Hàm ý phương pháp luận (tách bạch toán học khỏi suy diễn)

1. **Không được dùng `L / 9` làm ngưỡng "cân bằng tự nhiên":** Chỉ cần `88` chữ cái tiếng Anh (hoặc `222` chữ cái tiếng Việt) đã đủ bác bỏ giả thuyết đều `1/9` ở mức ý nghĩa $\alpha = 0{,}05$.
2. **Thiếu ít nhất một số là trạng thái bình thường của chuỗi 15 chữ:** Ngay cả trên phân phối đều tuyệt đối `1/9`, có tới `88,02%` chuỗi dài `15` chữ bị thiếu ít nhất 1 chữ số; khi dùng ngôn ngữ thật, con số này lên **`91,38%`** (Việt) và **`93,28%`** (Anh).
3. **Thiên lệch đặc trưng giữa tiếng Việt và tiếng Anh:** Ở tiếng Anh, chữ `E` + `N` đẩy số `5` lên `21,81%` (trội nhất `52,42%` số phép thử) và `G, P, Y` khiến số `7` rơi xuống `5,92%`. Ở tiếng Việt, ngoài số `5` (`15,95%`), cụm âm tiết chứa `C, L, U` đẩy số `3` lên **`15,82%`**, trong khi số `4` (`D, M, V`) chỉ chiếm **`7,26%`** (tỷ lệ vắng mặt `32,62%` ở tên `15` chữ ngẫu nhiên).
4. **Giới hạn mẫu đo:** Kho văn bản học thuật tiếng Việt có thể hơi khác phân phối riêng của **họ tên Việt** (nơi các họ `Nguyễn`, `Trần`, `Lê`, `Phạm` xuất hiện dày đặc hơn văn xuôi). Bước tiếp theo khi phân tích sâu hơn phải đo đối chứng với phân phối thống kê họ tên công khai tổng hợp (ẩn danh, không dùng danh sách cá nhân) và công bố rõ tỷ lệ nền trước khi diễn giải bất kỳ chữ số nào.

---

*Ghi chú: Đợt 248 đồng thời bổ sung 4 kiểm tra biên cho `kiem_dinh_bang_tan_suat_1_9.py` (chặn `observed < 0`, chặn `ZeroDivisionError` trong `D_KL`, kiểm tổng `digit_probs == 1,0` trong mô phỏng Monte Carlo và làm rõ định nghĩa tham số lệch tâm `lambda`).*
