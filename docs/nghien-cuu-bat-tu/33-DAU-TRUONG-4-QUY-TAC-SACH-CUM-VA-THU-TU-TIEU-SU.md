# Chuyên khảo 33 — Đấu Trường `4` Quy Tắc Cổ Điển Trên Tập Sạch Cụm (`219 / 202` Câu Đầu) & Xác Thực Thứ Tự Tiểu Sử

> **Đợt 144 (`TN73–TN74`)** · Đưa trọn **`4` quy tắc cổ điển** (*Phù ức* tuyến tính · *Cực vượng / Tòng `>= 80%`* · *Điều hầu* bảng Thiệu Vĩ Hoa · *Lục Xung* thuần túy) lên đấu trường sạch cụm lá (`219 / 202` câu đầu tiên mỗi lá, **0 tương quan nội lá**) và từng tầng độ dài ghi chép (`n_full = 0, 1, 2+`), đồng thời xác thực thứ tự thời gian tiểu sử của *Trích Thiên Tủy Xiển Vi* · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN73` — Đấu trường `4` quy tắc trên `7` lát cắt sạch cụm & phân tầng `n_full`

### 1.1. Tỷ lệ dự đoán đúng trên từng lát cắt

| Lát cắt dữ liệu | Số dòng | *Phù ức* tuyến tính | *Tòng `>= 80%`* | *Điều hầu* (can đầu) | *Điều hầu* (mọi can) | *Không Lục Xung* |
|---|---:|---:|---:|---:|---:|---:|
| Toàn bộ (`386`) | `386` | `52,07%` | `56,22%` | `44,56%` | `42,49%` | — |
| Có *Địa chi* (`353`) | `353` | `52,69%` | `54,96%` | `44,19%` | `43,91%` | **`59,21%`** |
| **Câu đầu mỗi lá (`219`, sạch cụm)** | `219` | `55,25%` | `57,08%` | `41,55%` | `41,10%` | — |
| **Câu đầu có *Địa chi* (`202`, sạch cụm)** | `202` | `54,95%` | `55,94%` | `40,59%` | `41,09%` | **`62,38%`** |
| Chỉ *Địa chi* lẻ (`n_full = 0`) | `84` | `53,57%` | `58,33%` | `44,05%` | `44,05%` | **`73,81%`** |
| Đơn trụ đủ (`n_full = 1`) | `199` | `48,24%` | `51,76%` | `46,23%` | `45,23%` | **`56,28%`** |
| Đa trụ (`n_full >= 2`) | `70` | **`64,29%`** | `60,00%` | `38,57%` | `40,00%` | `50,00%` |

### 1.2. Đối đầu trực diện `McNemar` & kiểm chứng riêng ngưỡng *Tòng `>= 80%`*

- ***Không Lục Xung* vs *Phù ức*:**
  - `branch_353`: `102` vs `79` (`p = 0,101733`).
  - `first_202` (sạch cụm): `61` vs `46` (`p = 0,175640`; *riêng phép thử thuận–nghịch nội tại của Lục Xung trên `first_202` đạt `66,67%` vs `48,28%`, `−18,39` điểm `%`, `Fisher p = 0,017202`*).
  - **`n_full = 0` (`84` dòng chỉ có *Địa chi*):** **`30` vs `13` (`p thô = 0,013718`, chưa hiệu chỉnh đa kiểm định qua `7` lát cắt; lưu ý tầng này chứa `34,52%` từ mất mát từ Chuyên khảo 32)** — *Lục Xung* thắng vượt trội!
  - `n_full = 1` (`199` dòng): `55` vs `39` (`p = 0,121371`).
  - `n_full >= 2` (`70` dòng đa trụ): `17` vs `27` (`p = 0,174171`, *Phù ức* nhỉnh hơn nhưng không đạt ý nghĩa thống kê).
- ***Tòng `>= 80%`* vs *Phù ức*:**
  - `all_386`: `46` vs `30` (`p = 0,084646`); `first_219`: `20` vs `16` (`p = 0,617719`); `first_202`: `18` vs `16` (`p = 0,864166`).
  - Riêng tập con **`>= 80%`** (`76` dòng / `36` câu đầu mỗi lá): đổi chiều từ `39,47%` lên `60,53%` (`+19,00` điểm `%`, `Fisher p = 0,152714`), câu đầu mỗi lá `55,56%` (`+16,67` điểm `%`, `p = 0,481498`) — **cùng chiều nhưng chưa đủ lực thống kê để khẳng định mốc `80%` là quy luật chắc chắn**.
- ***Điều hầu* (`BANG_DIEU_HAU` — tra thô theo hành trội của vận):**
  - Đứng **cuối bảng ở cả `7/7` lát cắt** (`38,57%–46,23%`)!
  - `all_386` (mọi can): **`42,49%`** (`44,15%` vs `59,09%`, **`−14,94` điểm `%`**, `Fisher p thô = 0,004275`).
  - `first_219` (sạch cụm, mọi can): **`41,10%`** (`50,94%` vs `68,14%`, **`−17,20` điểm `%`**, `Fisher p thô = 0,012881`).
  - `first_202` (sạch cụm, can đầu): **`40,59%`** (`52,63%` vs `66,67%`, `−14,04` điểm `%`, `p thô = 0,053408`).
  - *Giải thích thận trọng:* phép tra thô chỉ kiểm hành trội của vận (phá hòa cố định theo thứ tự *Mộc, Hỏa, Thổ, Kim, Thủy*) có trùng can điều hầu trong bảng Thiệu Vĩ Hoa hay không (`1–5` can tùy ô); kết quả ngược dấu **chỉ chứng minh cách tra đơn giản này không khớp lối bình của Nhậm Thiết Tiều** (chính Thiệu Vĩ Hoa cũng ghi rõ bảng này do bạn đọc tặng, chưa rõ xuất xứ), **tuyệt đối không** hiểu là *"cứ đi ngược Điều hầu là tốt"*.

---

## 2. Kết quả `TN74` — Xác thực thứ tự thời gian tiểu sử trong bộ `386` lời bình

| Thứ tự câu trong mỗi lá (`entry_idx`) | Số dòng | Vận tốt (`%`) | Có từ mất mát (`亡/死/卒/不禄`) | Tỷ lệ `n_full >= 2` |
|---|---:|---:|---:|---:|
| Câu thứ nhất (`0`) | `219` | **`59,82%`** | `35/219` (**`15,98%`**) | `42/219` (`19,18%`) |
| Câu thứ hai (`1`) | `113` | `46,90%` | `37/113` (**`32,74%`**) | `23/113` (`20,35%`) |
| Câu thứ ba trở đi (`2+`) | `54` | **`29,63%`** | `23/54` (**`42,59%`**) | `5/54` (`9,26%`) |

- **Từ mất mát tăng vọt theo thứ tự câu:** từ **`15,98%`** ở câu đầu lên **`32,74%`** (`2,05×`) ở câu thứ hai và **`42,59%`** (`2,67×`) từ câu thứ ba trở đi.
- **Gộp `entry_idx >= 1` vs `0`:** chênh lệch từ mất mát **`+19,95` điểm `%`**, **`Fisher p = 0,000009`**.
- Ngược lại, tỷ lệ câu đa trụ (`n_full >= 2`) giữa câu đầu và câu sau không lệch hệ thống (`p = 0,594905`).
- **Ý nghĩa:** thứ tự dòng trong bộ dữ liệu *Trích Thiên Tủy* **bảo toàn thật sự trật tự tiểu sử theo thời gian** (thường kể giai đoạn phát đạt trước, giai đoạn suy và mất sau). Đây là lý do trực tiếp giải thích vì sao phải tách riêng `219` câu đầu mỗi lá khi kiểm định bác bỏ.

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Thứ tự câu trong bộ `386` lời bình *Trích Thiên Tủy* phản ánh **thứ tự tiểu sử thật**: tỷ lệ từ mất mát tăng từ **`15,98%` → `32,74%` → `42,59%`** (`>= 1` vs `0`: **`+19,95` điểm `%`, `p = 0,000009`**) | Kiểm thử *Điều hầu* bằng đúng câu gốc *Cùng Thông Bảo Giám* kèm điều kiện có/không trong lá (thay vì tra thô theo hành trội của vận) trên nguồn cổ thư khác | Gộp chung câu đầu đời và câu cuối đời thành các mẫu độc lập ngang nhau |
| Quy tắc *Điều hầu* tra thô theo hành trội **đứng cuối ở cả `7/7` lát cắt** (`38,57%–46,23%`; `all_386`: `42,49%`, `p thô = 0,004275`; `first_219`: `41,10%`, `p thô = 0,012881`) | — | Dùng bảng *Điều hầu* tra thô làm bộ chấm vận tự động hoặc suy diễn ngược *"cứ trái Điều hầu là gặp vận tốt"* |
| *Không Lục Xung* dẫn đầu ở `branch_353` (`59,21%`), `first_202` (`62,38%`), `n_full = 0` (`73,81%`, `McNemar` thắng *Phù ức* `p = 0,013718`), và `n_full = 1` (`56,28%`) | Ngưỡng *Tòng `>= 80%`* vẫn là **giả thuyết mở**: trên `76` dòng (`36` câu đầu) đều giữ hướng dương (`+19,00 / +16,67` điểm `%`) nhưng trượt `Fisher` (`p = 0,152714 / 0,481498`) và `McNemar` (`p = 0,617719` trên `first_219`) | Coi mốc `80%` hay *Phù ức* tuyến tính là quy luật dự đoán đã thắng tuyệt đối trong sách cổ |
