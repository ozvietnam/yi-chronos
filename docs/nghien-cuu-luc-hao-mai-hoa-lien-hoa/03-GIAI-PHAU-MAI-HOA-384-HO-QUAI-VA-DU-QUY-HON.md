# Đợt 190 — Giải Phẫu `384` Cấu Hình Mai Hoa (`64 × 6`), Định Lý Hút Hỗ Quái & Vá `7/16` Quẻ Du/Quy Hồn

> **Nguồn số liệu:** tái lập 100% xác định từ [`engine/mai_hoa/the_dung_van_phuong.py`](../../engine/mai_hoa/the_dung_van_phuong.py), [`engine/luc_hao/jingfang.py`](../../engine/luc_hao/jingfang.py), [`core/hexagram.py`](../../core/hexagram.py) và [`data/seeds/thieu_vi_hoa_paradigm.json`](../../data/seeds/thieu_vi_hoa_paradigm.json) qua [`scripts/luc_hao_lab/kiem_chung_mai_hoa_384.py`](../../scripts/luc_hao_lab/kiem_chung_mai_hoa_384.py), lưu tại [`so-lieu-mai-hoa-384.json`](so-lieu-mai-hoa-384.json), khóa kiểm thử [`tests/test_dot190_mai_hoa_384.py`](../../tests/test_dot190_mai_hoa_384.py) (`0-LLM`, ẩn danh, `PUBLIC-DOMAIN`).

## 1. Vá Lỗi Dữ Liệu Thật: `7 / 16` Quẻ *Du Hồn / Quy Hồn* Bị Sai, Trùng Hoặc Hoán Đổi

Đối chiếu trực tiếp bảng nền [`data/seeds/thieu_vi_hoa_paradigm.json`](../../data/seeds/thieu_vi_hoa_paradigm.json) với quy tắc Bát Cung Kinh Phòng chuẩn (`pos = 6` Du Hồn, `pos = 7` Quy Hồn):

| Nhóm | Trước vá | Sau vá (`16/16` khớp tuyệt đối `jingfang.py`) |
| --- | --- | --- |
| **8 quẻ Du Hồn** (`pos = 6`) | **Chỉ `4/8` đúng** (dư `Hỏa Thủy Vị Tế`, `Phong Lôi Ích`, `Phong Lôi Ích (bản 2)`, hoán đổi `Sơn Phong Cổ`) | *Hỏa Địa Tấn · Lôi Sơn Tiểu Quá · Phong Trạch Trung Phu · Sơn Lôi Di · Thiên Thủy Tụng · Thủy Thiên Nhu · Trạch Phong Đại Quá · Địa Hỏa Minh Di* |
| **8 quẻ Quy Hồn** (`pos = 7`) | **Chỉ `5/8` đúng** (chứa `Hỏa Sơn Lữ (?)`, `Phong Sơn Tiệm (bản 2)`, hoán đổi `Sơn Lôi Di`) | *Hỏa Thiên Đại Hữu · Lôi Trạch Quy Muội · Phong Sơn Tiệm · Sơn Phong Cổ · Thiên Hỏa Đồng Nhân · Thủy Địa Tỷ · Trạch Lôi Tùy · Địa Thủy Sư* |

## 2. Định Lý Hút Của Toán Tử *Hỗ Quái* (`64 → 16 → 4`)

Lấy `H(b₅b₄b₃b₂b₁b₀) = b₄b₃b₂b₃b₂b₁`:

- **Bước 1 (`64 → 16`):** nén đúng `4 : 1` đều tuyệt đối — mọi `16` quẻ Hỗ đều nhận đúng **`4`** quẻ tiền ảnh.
- **Bước 2 (`16 → 4`):** mọi `64` quẻ sụp đổ về đúng **`4` quẻ hút** (mỗi quẻ hút gom đều **`16/64 = 25,00%`**):
  - **`2` điểm bất động:** `000000` (*Khôn*) và `111111` (*Kiền*).
  - **`1` chu trình `2` bước:** `010101` (*Ký Tế*) ↔ `101010` (*Vị Tế*).
- **Định lý hút Hỗ Quái:** `64 → 16 → 4` (`2` điểm bất động + `1` chu trình `2` bước).

## 3. Phân Bố `384` Cấu Hình *Thể–Dụng–Hỗ–Biến* (`64` Quẻ × `6` Hào Động)

| Quan hệ *Thể–Dụng* | Quẻ Chánh (`/384`) | Quẻ Hỗ (`/384`) | Quẻ Biến (`/384`) | Nhãn |
| --- | ---: | ---: | ---: | --- |
| **Ngang nhau** | `84` (`21,88%`) | **`96` (`25,00%`)** | `84` (`21,88%`) | CÁT |
| **Thể khắc Dụng** | `78` (`20,31%`) | **`84` (`21,88%`)** | `78` (`20,31%`) | CÁT |
| **Dụng sinh Thể** | `72` (`18,75%`) | **`60` (`15,63%`)** | `72` (`18,75%`) | TIN MỪNG |
| **Thể sinh Dụng** | `72` (`18,75%`) | **`60` (`15,63%`)** | `72` (`18,75%`) | HAO TỔN |
| **Dụng khắc Thể** | `78` (`20,31%`) | **`84` (`21,88%`)** | `78` (`20,31%`) | HUNG |

- **Độ nghiêng tích cực nền `60,94%`:** `CÁT` (`162 = 42,19%`) + `TIN MỪNG` (`72 = 18,75%`) = **`234/384 (60,94%)`** thuận lợi, gấp **`3,00×`** nhóm `HUNG` (`78/384 = 20,31%`).
- **Ma trận chuyển Chánh → Biến đối xứng tuyệt đối:** `234 → 234`, `CÁT → HUNG = 34 == HUNG → CÁT`, `tích cực → không tích cực = 90 == chiều ngược lại`. Đáng chú ý: trong **`78`** lượt `HUNG` ở quẻ Chánh, có **`48/78 (61,54%)`** tự chuyển sang `CÁT/TIN MỪNG` ở quẻ Biến (`34 + 14`), chỉ **`12/78 (15,38%)`** giữ nguyên `HUNG`.
- **Quẻ Hỗ thiên về Ngang nhau & Khắc:** tăng `Ngang nhau` (`84 → 96`) và `Khắc` (`78 → 84`), đồng thời giảm `Sinh` (`72 → 60`).

## 4. Giới Hạn Kỹ Thuật Đã Ghi Nhận

- Hàm `la_que_ngang_nhau()` khớp đúng `0` dương tính giả nhưng **bỏ sót `8/14 (57,14%)`** quẻ thuần (*Chấn, Cấn, Khôn, Kiền, Ly, Tập Khảm, Tốn, Đoài*) khi truyền tên ngắn chuẩn từ `core.hexagram.get_hexagram_by_binary(b).name_vi` (vì bảng hiện tại ghi dạng `"Càn vi Thiên"`...). Đợt sau nên bổ sung phép tra theo nhị phân / cặp quái thay vì so khớp chuỗi con.
