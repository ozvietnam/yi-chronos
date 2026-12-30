# Đợt 14 — Kiểm định bác bỏ Popper (tổ hợp chính xác) cho *"tam hợp = chuỗi ngũ hành sinh"* & từ khóa ranh giới từ trên `786` dòng Q4

- **Mục tiêu:** Kiểm định mệnh đề tại `data/tu_vi/sao_dinh_nghia_co_nguon.json` (`chan_ly_pho_quat.tam_hop_ngu_hanh_sinh`): *"tam hợp = chuỗi ngũ-hành-SINH (verify 100%): Liêm(hỏa)→Tử(thổ)→Vũ(kim); Sát(kim)→Phá(thủy)→Tham(mộc)"*.
- **Kịch bản tái lập:** `scripts/tu_vi_lab/kiem_dinh_tam_hop_ngu_hanh.py` — liệt kê **chính xác** toàn bộ `C(14,3) × C(11,3) = 60.060` cặp bộ 3 sao rời nhau (`0` sai số Monte Carlo), kiểm theo **bất kỳ hoán vị nào** (*khác thứ tự cố định và không có chu trình kín 3 phần tử trên vòng 5 hành*).
- **Tệp số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-14-tam-hop.json`.

## 1. Kiểm định trên `5` nhóm chính tinh (`14` sao)

| Nhóm sao | Ngũ hành gốc (`chinh_tinh.json`) | Hợp lệ theo hoán vị? | Hợp lệ thứ tự cố định? | Tổ hợp hành kép hợp lệ (theo hoán vị) | Chuỗi sinh đúng chiều |
|---|---|---|---:|---:|---|
| `Tử–Vũ–Liêm` | `Tử(thổ), Vũ(kim), Liêm(hỏa)` | **Có** | Không | `1 / 1` | `hỏa→thổ→kim` |
| `Sát–Phá–Tham` | `Sát(kim/hỏa), Phá(thủy), Tham(mộc/thủy)` | **Có** | Có (`1/4`) | `2 / 4` | `kim→thủy→mộc` hoặc `thủy→mộc→hỏa` |
| `Cơ–Nguyệt–Đồng–Lương` | `Cơ(mộc), Âm(thủy), Đồng(thủy), Lương(thổ)` | **Không** | Không | `0 / 1` | *(trùng `Thủy`, thiếu `Hỏa`, `Thổ` khắc `Thủy`)* |
| `Phủ–Tướng` | `Phủ(thổ), Tướng(thủy)` | **Không** | Không | `0 / 1` | *(`Thổ` khắc `Thủy`)* |
| `Cự–Nhật` | `Cự(thủy/thổ), Nhật(hỏa)` | **Không** | Không | `1 / 2` | `hỏa→thổ` *(chỉ khi chọn hành phụ `Cự(thổ)`)* |

## 2. Xác suất tổ hợp chính xác (`H0`: gán ngẫu nhiên trên `60.060` cặp bộ 3 rời nhau)

- Phân bố hành thứ nhất trên `14` chính tinh: **`hỏa: 2, kim: 2, mộc: 2, thổ: 3, thủy: 5`**.
- Cả 2 bộ 3 sao tình cờ tạo chuỗi sinh (theo hành thứ nhất): **`3.864 / 60.060` → `p = 0,064336`** (`> 0,05` — **KHÔNG bác bỏ `H0`**).
- Cho phép tự do chọn hành kép (`Tham Lang`, `Cự Môn`, `Thất Sát`): **`6.126 / 60.060` → `p = 0,101998`** (`> 0,10` — càng **KHÔNG bác bỏ `H0`**).
- Ít nhất 1 trong 2 bộ tình cờ tạo chuỗi sinh: **`27.156 / 60.060` → `p = 0,452148`** (`45,21%`).
- **Kết luận thẳng:** Không đủ bằng chứng thống kê gọi `"tam hợp = chuỗi ngũ-hành-SINH"` là *"luật phổ quát verify 100%"*; đây chỉ là quan sát mô tả cục bộ đúng cho `Tử–Vũ–Liêm` và một phần tổ hợp hành kép của `Sát–Phá–Tham`.

## 3. Phân bố từ khóa ranh giới từ (`(?<!\w)...(?!\w)`) trên `786` dòng phú *Toàn Thư Q4*

- Tổng số dòng: **`786`** (bao gồm **`545`** dòng `star = null`).
- Tích cực (`cát/quý/phú/diệu/vinh/hưng/phúc/thọ/lộc/tốt`): **`283`** (`36,0%`)
- Tiêu cực (`hung/bần/tiện/yểu/hình/khắc/cô/phá/sát/kỵ/hãm/họa`): **`204`** (`26,0%`)
- **Chứa đồng thời cả hai (câu điều kiện/rào đón):** **`67`** (`8,5%`)
- Trung tính: **`366`** (`46,6%`) · Kiểm cộng trừ: `283 + 204 - 67 + 366 = 786`.
- *(Giới hạn cần ghi rõ: phép đếm ranh giới từ loại bỏ trùng âm tiết như `nhưng`/`công`/`chung`/`phát`, nhưng một số từ khóa vẫn trùng tên sao — như `lộc`, `sát`, `hình`, `phá`, `kỵ` — hoặc đứng sau từ phủ định `không/chẳng/vô/bất`.)*
