# Đợt 187 — Giải Phẫu Toàn Phần `64` Quẻ Kinh Phòng × `60` Nhật Thần (`3.840` Bàn) & `4.096` Cặp Biến Quẻ

> **Nguồn số liệu:** tái lập 100% xác định từ [`engine/luc_hao/jingfang.py`](../../engine/luc_hao/jingfang.py) & [`engine/luc_hao/constants.py`](../../engine/luc_hao/constants.py) qua [`scripts/luc_hao_lab/kiem_chung_luc_hao_64x60.py`](../../scripts/luc_hao_lab/kiem_chung_luc_hao_64x60.py), lưu tại [`so-lieu-luc-hao-64x60.json`](so-lieu-luc-hao-64x60.json), khóa kiểm thử [`tests/test_dot187_luc_hao_64x60.py`](../../tests/test_dot187_luc_hao_64x60.py) (`0-LLM`, ẩn danh, `PUBLIC-DOMAIN`).

## 1. Cấu Trúc `64` Quẻ Bát Cung (`384` Hào Nạp Giáp)

- **Đồng đều tuyệt đối `12` Địa Chi (`χ² = 0,0000`, `df = 11`):** mọi `12/12` Địa Chi (*Tý* đến *Hợi*) đều xuất hiện **đúng `32/384` lần**, `8/8` cung đều có đúng `8` quẻ, `Thế` luôn khác `Ứng` (`0/64` trùng) và phân bố vị trí `Thế`: `{1: 8, 2: 8, 3: 16, 4: 16, 5: 8, 6: 8}` *(tương phản rõ với phép Khảo Khắc Thiết Bản `χ² = 36,40` nơi Dần/Thân/Dậu bằng `0/60`)*.
- **Ngược lại, `Lục Thân` lệch mạnh `1,59×` giữa `Huynh Đệ` và `Tử Tôn`:**

| Lục Thân | Số hào / `384` | Tỷ lệ | Tại `Thế` (`/64`) | Tại `Ứng` (`/64`) | Số quẻ bị vắng (`/64`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Huynh Đệ** | **`92`** | **`23,96%`** | `14` | **`9`** (`14,06%`) | **`6`** (`9,38%`) |
| **Phụ Mẫu** | `82` | `21,35%` | `10` | **`18`** (`28,13%`) | `10` (`15,63%`) |
| **Quan Quỷ** | `78` | `20,31%` | `13` | `14` | `8` (`12,50%`) |
| **Thê Tài** | `74` | `19,27%` | **`15`** | `13` | **`16`** (`25,00%`) |
| **Tử Tôn** | **`58`** | **`15,10%`** | `12` | `10` | **`16`** (`25,00%`) |

## 2. Mức Độ Phủ *Phục Thần* Trên Cả `64/64` Quẻ

- **Chỉ `20/64` quẻ (`31,25%`) đủ mặt cả `5/5` Lục Thân trên hào hiện.**
- Có tới **`44/64` quẻ (`68,75%`)** bị thiếu ít nhất `1` Lục Thân: **`32/64` (`50,00%`)** thiếu `1` loại, và **`12/64` (`18,75%`)** thiếu đồng thời `2` loại (*gồm `3` quẻ cung Cấn, `3` cung Chấn, `2` cung Càn, `2` cung Ly, `1` cung Tốn, `1` cung Đoài*).
- **Chứng minh phủ kín `64/64` (`100%`):** cả `8/8` quẻ thuần bản cung (*Bát Thuần*) đều có đủ `5/5` Lục Thân (`0` thiếu), nhờ vậy cơ chế *Phục Thần* Kinh Phòng khôi phục trọn **`64/64` quẻ** về đủ `5/5` (`0` trường hợp không cứu được).

## 3. Xác Suất Thực Tế Của *Tuần Không* (`64 × 60 = 3.840` Bàn)

| Biến cố *Tuần Không* | Số bàn / `3.840` | Tỷ lệ chính xác | Ghi chú |
| --- | ---: | ---: | --- |
| Hào **Thế** gặp Không | **`640`** | **`16,67%`** | Đúng `1/6` |
| Hào **Ứng** gặp Không | **`640`** | **`16,67%`** | Đúng `1/6` |
| **Cả Thế lẫn Ứng** cùng Không | **`80`** | **`2,08%`** | Đúng `1/48` |
| **Ít nhất `1` hào** trong quẻ gặp Không | **`3.060`** | **`79,69%`** | Gần `4/5` số bàn gieo |

- **Phân phối đối xứng tuyệt đối `780 : 2.280 : 780`:** `0` hào Không **`780` (`20,31%`)** · `1` hào Không **`2.280` (`59,38%`)** · `2` hào Không **`780` (`20,31%`)** · **`0` bàn** có từ `3` hào Không trở lên.

## 4. Luật Xác Suất Chính Xác `64 × 64 = 4.096` Cặp Biến Quẻ (`3` Đồng Xu `1:3:3:1`)

Tổng xác suất kiểm trên đủ `4.096` cặp bằng **`1,0000000000`**, số hào động kỳ vọng **`1,5` hào/quẻ**:

| Số hào động | Số cặp / `4.096` | Xác suất | Tỷ lệ % |
| ---: | ---: | ---: | ---: |
| `0` (*tĩnh quái*) | `64` | `0,17797852` | **`17,80%`** |
| `1` | `384` | `0,35595703` | **`35,60%`** |
| `2` | `960` | `0,29663086` | `29,66%` |
| `3` | `1.280` | `0,13183594` | `13,18%` |
| `4` | `960` | `0,03295898` | `3,30%` |
| `5` | `384` | `0,00439453` | `0,44%` |
| `6` (*toàn động*) | `64` | `0,00024414` | `0,02%` (`1/262.144` mỗi cặp cụ thể) |

- Xác suất có ít nhất `1` hào động: **`82,2021%`** (khớp sát với kết quả mô phỏng `82,83%` tại Chuyên khảo 01).

> **Ý nghĩa chống ảo giác:** gần **`80%`** số bàn Lục Hào đều có ít nhất `1` hào gặp *Tuần Không*, và hơn **`68%`** quẻ đều khuyết ít nhất `1` Lục Thân — vì vậy các hiện tượng này là **nền thống kê bình thường của cấu trúc Bát Cung**, không phải dấu hiệu “hiếm gặp” hay “đặc biệt xấu”.
