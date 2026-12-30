# Đợt 14 — Kiểm định bác bỏ Popper cho tuyên bố *"tam hợp = chuỗi ngũ hành sinh (verify 100%)"* & phân bố sắc thái `786` dòng Q4

- **Mục tiêu:** Kiểm định mệnh đề ghi tại `data/tu_vi/sao_dinh_nghia_co_nguon.json` (`chan_ly_pho_quat.tam_hop_ngu_hanh_sinh`): *"tam hợp = chuỗi ngũ-hành-SINH (verify 100%): Liêm(hỏa)→Tử(thổ)→Vũ(kim); Sát(kim)→Phá(thủy)→Tham(mộc)"*.
- **Kịch bản tái lập:** `scripts/tu_vi_lab/kiem_dinh_tam_hop_ngu_hanh.py` (`Monte Carlo = 50.000` phép lấy mẫu ngẫu nhiên không hoàn lại, `seed = 20261230`, `α = 0,05`).
- **Tệp số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-14-tam-hop.json`.

## 1. Kiểm định trên cả `5` nhóm chính tinh (`14` sao)

| Nhóm sao | Ngũ hành gốc (`chinh_tinh.json`) | Hành thứ nhất tạo chuỗi sinh? | Số cách chọn hành kép tạo chuỗi sinh | Ghi chú |
|---|---|---|---:|---|
| `Tử–Vũ–Liêm` | `Tử(thổ), Vũ(kim), Liêm(hỏa)` | **Có** (`hỏa→thổ→kim`) | `1 / 1` | Đúng thật |
| `Sát–Phá–Tham` | `Sát(kim/hỏa), Phá(thủy), Tham(mộc/thủy)` | **Có** (`kim→thủy→mộc`) | `2 / 4` | Chọn `Sát(hỏa)` vẫn tạo `thủy→mộc→hỏa`; chọn `Tham(thủy)` thì **gãy** |
| `Cơ–Nguyệt–Đồng–Lương` | `Cơ(mộc), Âm(thủy), Đồng(thủy), Lương(thổ)` | **Không** | `0 / 1` | Lặp `Thủy`, thiếu `Hỏa`, `Thổ` khắc `Thủy` |
| `Phủ–Tướng` | `Phủ(thổ), Tướng(thủy)` | **Không** | `0 / 1` | `Thổ` khắc `Thủy` |
| `Cự–Nhật` | `Cự(thủy/thổ), Nhật(hỏa)` | **Không** | `1 / 2` | Chỉ sinh khi chọn hành phụ `Cự(thổ)` (`hỏa→thổ`) |

## 2. Xác suất ngẫu nhiên `Monte Carlo` (`50.000` lần, `seed = 20261230`)

- Phân bố hành thứ nhất trên `14` chính tinh: **`thủy: 5, thổ: 3, hỏa: 2, kim: 2, mộc: 2`**.
- **Giả thuyết rỗng `H0`:** rút ngẫu nhiên 2 bộ 3 sao rời nhau từ `14` chính tinh (không dựa quy luật an sao) vẫn tình cờ có cả 2 bộ tạo chuỗi tương sinh:
  - Dùng hành thứ nhất: **`p = 0,0639`** (`> 0,05` — **KHÔNG bác bỏ `H0`**).
  - Cho phép tự do chọn hành kép (`Sát`, `Tham`, `Cự`): **`p = 0,1019`** (`> 0,10` — càng **KHÔNG bác bỏ `H0`**).
  - Xác suất ít nhất 1 trong 2 bộ tình cờ tạo chuỗi sinh: **`0,4501`** (`45,01%`).
- **Kết luận thẳng:** Không đủ bằng chứng thống kê gọi `"tam hợp = chuỗi ngũ-hành-SINH"` là **"luật phổ quát verify 100%"**. Đây chỉ là **quan sát mô tả cục bộ** đúng cho `Tử–Vũ–Liêm` và một nửa tổ hợp hành kép của `Sát–Phá–Tham` (tồn tại nhiều biến thể khác không theo chuỗi sinh).

## 3. Phân bố từ khóa sắc thái trên `786` dòng phú *Toàn Thư Q4* (`q4_phu_thi_corpus.json`)
- Tổng số dòng: **`786`**
- Có từ khóa tích cực (`cát/quý/phú/diệu/...`): **`294`** (`37,4%`)
- Có từ khóa tiêu cực (`hung/bần/tiện/yểu/...`): **`227`** (`28,9%`)
- **Chứa đồng thời cả hai (câu điều kiện/rào đón):** **`79`** (`10,1%`)
- Trung tính (mô tả/tên sao/ngữ cảnh): **`344`** (`43,8%`)
- *(Lưu ý: đây là đếm từ khóa thô — `q4_phu_thi_corpus.json` có `545/786` dòng chưa gắn nhãn sao `star = null`, nên không dùng làm phân tích sắc thái theo từng sao.)*
