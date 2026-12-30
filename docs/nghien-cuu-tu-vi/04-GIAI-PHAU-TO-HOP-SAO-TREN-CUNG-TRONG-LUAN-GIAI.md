# Báo Cáo Thực Chứng Đợt 4 — Giải Phẫu Tổ Hợp Sao Trên Cung Trong Luận Giải (`TN12–TN15`)

> **Trả lời trực diện câu hỏi của CEO Anh Thắng: *"Các tổ hợp sao trên cung trong luận giải thì sao?"***
>
> - **Mã nguồn tái lập:** [`scripts/tu_vi_lab/kiem_chung_dot_4.py`](../../scripts/tu_vi_lab/kiem_chung_dot_4.py) (`SEED = 20261231`, `62.69s`, `EXIT=0`)
> - **Số liệu gốc:** [`docs/nghien-cuu-tu-vi/so-lieu-dot-4.json`](so-lieu-dot-4.json)
> - **Ranh giới dữ liệu:** `A ∩ B = ∅` (`0` sửa repo web `yi`, `0` dữ liệu khách hàng đời tư, `0` khóa bí mật).

---

## 0. Tóm Tắt Điều Hành (`<= 30 giây` cho CEO Anh Thắng)

**Kết luận sắc gọn:** Ở tầng luận giải từng cung, **tổ hợp sao đi kèm (sao đôi, phụ/sát/hóa, sáng/tối) mới là nơi mang nhiều thông tin nhất (`+0.6972 bits`, còn lớn hơn riêng `Sao chính +0.6559 bits`)** và **có tính cấu trúc thật cao hơn ngẫu nhiên (`p = 0.0005`)** — **NHƯNG** hệ luật sách cổ khi vận hành trên máy đang dính **4 lỗi/giới hạn chí tử**:
1. **`40 / 4.182` luật đang bật là luật CHẾT (`0 / 518.400` lá bao giờ khớp!)** — trong đó phát hiện nóng **`26` lỗi tên sao trong `tan_bien_cung.json`** (`tuan_khong`/`triet_khong` thay vì `tuan`/`triet`) và **`14` luật bất khả thi toán học/độ sáng** (như `Phá Quân` hội `Thiên Lương/Thiên Phủ`, `Thiên Phủ Hóa Khoa`, `Hỏa–Linh` đồng cung theo công thức Bắc Phái).
2. **`87.79%` cung trên lá số dính ít nhất `1/6` sát tinh nếu tính cả hội chiếu** (so với `42.24%` nếu chỉ tính đồng cung — loãng gấp `2.078×`), khiến lời sách "hội sát tinh thì xấu" gần như luôn bật.
3. **Mâu thuẫn trực diện ngay trong cùng một cung:** Ghép `3` sách (*Toàn Thư + Trung Châu + Tân Biên*) khiến **`44.38%` cung-lá (`15.976 / 36.000`) tự nói ngược chính mình** (nặng nhất: **`Điền Trạch 71.77%`**, **`Phúc Đức 67.67%`**, **`Nô Bộc 67.33%`**).
4. **Kiểm định mù đôi ngoài tập mẫu `W2-07` (`TN15`):** Đưa toàn bộ tổ hợp sao trên cung chi tiết ra thử mù trên `40` nhân vật lịch sử chuẩn vàng (`sxtwl 40/40`) và `28` *Trích Thiên Tủy* nghiệm duy nhất → **`0/7` phép thử vượt `p_Bonf < 0.01`** (thậm chí *Trung Châu Q1* đạt `AUROC = 0.3538`, **`LOOCV 97 ý đồng dạng` đạt `40.0%`**, dưới cả tung đồng xu `50%`).

```mermaid
flowchart LR
    A["Tô-pô 14 chính tinh (TN12)<br/>24/91 cặp đồng cung<br/>56/91 vĩnh viễn KHÔNG gặp<br/>Mệnh + chi khóa 0.0 bit"] --> B["7 bảng luật (4.182 luật)<br/>0 lỗi cú pháp<br/>40 luật CHẾT (0/518.400)<br/>26 lỗi alias + 14 bất khả"]
    B --> C["Tương tác phi tuyến (TN13)<br/>53.7%–82.0% sinh ý mới<br/>11.6%–31.0% LẬT NGƯỢC cực<br/>Gộp 3 phái: 44.38% tự xung"]
    B --> D["Ngữ nghĩa hợp thành (TN14)<br/>Gốc khí: 82.74% (465/562)<br/>vi_nam Q2 giải 84.38% can:<br/>dk (+0.70b) > Sao (+0.66b)"]
    C --> E["Kiểm định mù đôi W2-07 (TN15)<br/>0/7 đạt p_Bonf < 0.01<br/>TC=0.354 · TT=0.533 · TB=0.506<br/>LOOCV 97 ý = 40.0%"]
    D --> E
```

---

## 1. Thí Nghiệm 12 (`TN12`) — Tô-Pô Tổ Hợp, Pha Loãng Sát Tinh & Kiểm Toán `UNSAT` (`4.182` Luật)

### 1.1. Tô-Pô Cứng Của `14` Chính Tinh Trên `144` Ô (`12` vị trí Tử Vi × `12` địa chi)
| Đại lượng toán học | Giá trị chính xác | Ý nghĩa thực chiến |
|---|---:|---|
| Tổ hợp sao chính khả dĩ trong 1 cung | **`39` kiểu** (`24` VCD, `72` đơn thủ, `48` đồng cung đôi) | Không có sao nào luôn đơn thủ (`always_solo = 0`) |
| Số cung Vô Chính Diệu (VCD) trên mỗi lá | `0` cung (`2/12`), **`2` cung (`8/12`)**, `4` cung (`2/12`) | 2/3 số lá số có đúng 2 cung VCD |
| Cặp chính tinh đồng cung / $\binom{14}{2} = 91$ | **`24 / 91`** (`26.37%`) | `23` cặp trong `khop_la._CAP_DONG_CUNG` + **`Thái Dương – Thái Âm`** (Sửu/Mùi) |
| Cặp có thể đồng cung hoặc chiếu Tam Phương Tứ Chính | `35 / 91` (`38.46%`) | Chưa tới 4/10 cặp sao có thể nhìn thấy nhau trên lá gốc |
| **Cặp vĩnh viễn KHÔNG BAO GIỜ gặp/chiếu nhau** | **`56 / 91` (`61.54%`)** | Ví dụ: `Cự Môn` với `Tử Vi/Thiên Phủ/Vũ Khúc/Liêm Trinh/Tham Lang/Thất Sát/Phá Quân/Thiên Tướng/Thiên Lương/Thái Âm` |
| `Entropy` (độ bất định) cả bàn cờ khi **chỉ biết sao ở Mệnh** | **`0.87173 bits`** | Gần như khóa cứng cả 11 cung còn lại dù chưa biết địa chi |
| `Entropy` cả bàn cờ khi **biết sao ở Mệnh + địa chi + cờ VCD** | **`0.00000 bits`** | **Xác định duy nhất 100%** toàn bộ 12 cung chính tinh |

### 1.2. Định Lý Pha Loãng Sát Tinh & Bất Biến `Lộc Tồn ↔ Kình–Đà` (`3.600` lá = `43.200` cung-lá)
- **Tỷ lệ cung gặp `≥ 1` trong `6` sát tinh (`Kình, Đà, Hỏa, Linh, Không, Kiếp`):**
  - Chỉ xét **đồng cung**: **`42.24%`** (`0.42243`).
  - Xét cả **hội chiếu 4 cung (Tam Phương Tứ Chính)**: **`87.79%`** (`0.87792`) — loãng gấp **`2.078×`**. Đúng lý do `toan_thu_q3.py` phải chặn chỉ xét `đồng cung`!
- **Bất biến tuyệt đối:** `Lộc Tồn thủ cung ⇒ Kình Dương – Đà La giáp 2 bên` đạt **`100.00%`** (`3.600 / 3.600`).
- **Phát hiện nhỏ về `bo_phu_tinh.py`:** Trong `bo_phu_tinh.luan_bo_phu_tinh`, trường `the="dong_cung"` kèm `du_cap=True` thực chất nghĩa là **"có ít nhất 1 sao đứng trong cung VÀ sao kia nằm ở bất kỳ thế nào trong `{đồng, giáp, xung, hội}`"** (ví dụ `hoa_linh` trả `dong_cung_full = 8.33%` dù theo công thức Bắc Phái trong `an_sao.py`, `Hỏa Tinh` và `Linh Tinh` chạy cùng chiều từ mốc khác nhau nên **không bao giờ thực sự đồng cung: `0 / 720` tổ hợp!**). *(Đính chính sau Đợt 81 / Chuyên khảo `42`: nhận định cũ tại đây rằng "`an_quy` (`Ân Quang – Thiên Quý`) `0%` đủ cặp trong Tam Phương" thực chất do lỗi `build_all_stars()` bỏ sót `sao_nho["thien_quy"]`; sau khi vá ở PR `#451`, `an_quy` đạt đúng **`144.000 / 518.400` (`27,7778%`)** đủ cặp và **`7.200` (`1,3889%`)** đồng cung cả hai tại `Mệnh`.)*

### 1.3. Kiểm Toán `UNSAT` (`0 / 518.400` Lá) Trên Toàn Bộ `4.182` Luật Đang Bật + `14` Luật `khong_the_co`
- **Cú pháp điều kiện `doc_dieu_kien`:** `0` lỗi parse trên toàn bộ `4.182` luật.
- **Tập `14` luật `khong_the_co` trong `trung_chau_q1.json`:** Xác nhận vét cạn **`14 / 14` thật sự có `0` lá khớp**.
- **Tập `4.182` luật đang bật (`7` bảng):** `59` luật `0-hit` ở Chặng 1 (`3.600` lá) → vét cạn Chặng 2 cứu lại `19` luật cực hiếm và **bắt sống `40` luật CHẾT (`0 / 518.400`)**:
  - **`26` luật chết do lỗi tên sao (`engine_alias_mismatch`) trong `tan_bien_cung.json`:** `13` luật ghi `sao: "tuan_khong"` và `13` luật ghi `sao: "triet_khong"`, trong khi `La` chỉ nạp `"tuan"` và `"triet"`! (**Sửa tên là sống lại ngay!**)
  - **`14` luật chết do bất khả thi toán học / bảng độ sáng (`astro_unsat`):**
    1. `toan_thu_q2:175`: `Phá Quân` ở Mệnh đòi `hoimot:thien_luong,thien_phu` (không bao giờ chiếu nhau).
    2. `toan_thu_q2:270`: `Hóa Lộc` đi với `Thiên Đồng` và hội `Thái Dương` (bất khả trên bảng `mac_dinh`).
    3. `toan_thu_q3:10081`, `10082`: `Văn Xương/Văn Khúc` tại `Dần/Ngọ/Tuất` (hoặc `Ngọ/Tuất`) gặp `Địa Không/Địa Kiếp` ở Huynh Đệ.
    4. `toan_thu_q3:10102`: `Hỏa Tinh co:linh_tinh` tại Huynh Đệ (`0/518.400` dưới công thức `an_sao.py` Bắc Phái; chỉ xảy ra nếu bật công thức Nam Phái).
    5. `toan_thu_q3:10228`, `10229`: `Thiên Cơ co:thien_luong` tại `Dần` hoặc `Thân` (chỉ đồng cung tại `Thìn/Tuất`).
    6. `toan_thu_q3:10018`, `10453`, `10700`, `10793` (`toi:vu_khuc`), `10921` (`toi:that_sat`), `10341` (`co:thai_am toi:thien_co`): không tồn tại ô `hãm` tương ứng trong bảng độ sáng `Toàn Thư`.
    7. `trung_chau_hoa_dieu:40045`: `Thiên Phủ Hóa Khoa` (không có trong bảng Tứ Hóa mặc định `mac_dinh`).

| Bảng luật | Số luật | `0-hit` Chặng 1 | Tỷ lệ khớp TB / lá | Trung vị | Hiếm `< 1%` |
|---|---:|---:|---:|---:|---:|
| `trung_chau_q1` | `1.172` | `9` | `2.69%` | `1.47%` | `339` |
| `tan_bien_cung` | `767` | **`26`** *(lỗi bí danh!)* | `2.91%` | `1.47%` | `144` |
| `toan_thu_q1` | `289` | `0` | `4.28%` | `3.08%` | `62` |
| `toan_thu_q2` | `464` | `9` | `10.48%` | `1.46%` | `199` |
| `toan_thu_q3` | `1.054` | `11` | `3.01%` | `1.64%` | `160` |
| `trung_chau_hoa_dieu` | `65` | `4` | `3.28%` | `0.83%` | `35` |
| `nguyet_do` | `371` | `0` | `10.29%` | `7.33%` | `34` |

---

## 2. Thí Nghiệm 13 (`TN13`) — Đảo Cực Phi Tuyến, Đồng Thuận Liên Phái & Tự Mâu Thuẫn Nội Cung

### 2.1. Tổ Hợp Sao Không Cộng Tuyến Tính — Mà **Lật Ngược Cực Nghĩa**
So sánh tập ý `dong` (`97` ý chuẩn, `19` cặp đối nghĩa trong `dong_dang.Y`) giữa **luật đơn/gốc** và **luật ghép tổ hợp (`co:, mot:, hoi:, hoa:, toi:...`)**:

| Trường phái | Luật có ý `dong` | Luật ghép tổ hợp | Sinh **ý mới** ngoài sao đơn | **Lật ngược `180°`** sang ý đối lập |
|---|---:|---:|---:|---:|
| *Toàn Thư* (Q1+Q3) | `888` | `587` | **`70.53%`** (`414`) | **`18.91%`** (`111`) |
| *Trung Châu* (Q1) | `872` | `654` | **`81.96%`** (`536`) | **`11.62%`** (`76`) |
| *Tân Biên* | `593` | `216` | **`53.70%`** (`116`) | **`31.02%`** (`67`) |

> Điều này chứng minh bằng số: **mọi mô hình đọc Tử Vi kiểu "cộng điểm từng sao rời"** đều sai ngay từ bản chất văn bản học, vì có từ **`11.6%` đến `31.0%`** tổ hợp ghép **lật ngược hoàn toàn nghĩa gốc** của sao đơn!

### 2.2. Đồng Thuận vs Xung Đột Trực Diện Liên Phái (`3.000` lá = `36.000` cung-lá, `2.000` hoán vị tráo lá)
| Cặp sách so sánh | Cung-lá chung | Đồng thuận `≥ 1` ý | Nền ngẫu nhiên (tráo lá) | Vượt nền (`Lift`) | `p-value` (hoán vị) | **Đụng độ trái nghĩa `(y, y_trai)`** | `Jaccard` TB |
|---|---:|---:|---:|---:|---:|---:|---:|
| *Toàn Thư* ↔ *Trung Châu* | `26.316` | **`77.47%`** | `65.69%` | `+11.79%` | `0.0005` | **`39.16%`** | `0.4028` |
| *Toàn Thư* ↔ *Tân Biên* | `23.303` | **`82.44%`** | `70.87%` | `+11.56%` | `0.0005` | **`40.94%`** | `0.4538` |
| *Trung Châu* ↔ *Tân Biên* | `22.835` | **`72.04%`** | `63.26%` | `+8.78%` | `0.0005` | **`37.13%`** | `0.3372` |

### 2.3. Tỷ Lệ **Tự Mâu Thuẫn Nội Cung** (`Intra-Palace Self-Contradiction`)
Trên cùng 1 cung của cùng 1 lá số, xác suất xuất hiện **đồng thời cả hai vế trái nghĩa `(y, y_trai)`**:
- Riêng **từng sách một mình**: *Toàn Thư* **`22.12%`**, *Trung Châu* **`16.02%`**, *Tân Biên* **`10.90%`**.
- **Khi gộp cả 3 sách trên một màn hình:** **`44.38%` (`15.976 / 36.000` cung-lá)!**
  - Cao nhất: **`Điền Trạch 71.77%`**, **`Phúc Đức 67.67%`**, **`Nô Bộc 67.33%`**, **`Phụ Mẫu 63.47%`**, **`Quan Lộc 55.53%`**, **`Phu Thê 49.10%`**, **`Tử Tức 47.60%`**, **`Huynh Đệ 45.07%`**, `Tài Bạch 29.93%`, `Thiên Di 17.60%`, `Mệnh 17.47%`.

> **Nghịch lý cần thấy rõ:** Lý do người đọc thấy "phần luận giải cung nói rất đầy đủ, sát đời" một phần đến từ việc **`44.38%` cung đang phát cùng lúc cả hai chiều tốt lẫn xấu** (ví dụ: *"vừa có nhà đất vừa nhà cửa hay đổi khó giữ"*, *"vừa sống thảnh thơi vừa hay lo khó yên lòng"*).

---

## 3. Thí Nghiệm 14 (`TN14`) — Ngữ Nghĩa Hợp Thành (`goc_khi.json`), Luật Can Năm & Phân Rã `Shannon MI`

- **Kiểm toán `goc_khi.json` (`32` sao):** Dẫn xuất được **`465 / 562` (`82.74%`)** ý (`237` sách nói thẳng `sach`, `228` suy từ khí gốc `suy`, trong đó `49` phải dùng tương tác cặp `cap`, `93` phụ thuộc điều kiện `dk`, `15` dựa ngũ hành/Đẩu). Còn **`97 / 562` (`17.26%`)** ý đồng thuận liên phái **chưa dẫn xuất được từ khí đơn** (`35` chưa rõ, `32` ngược với khí gốc, `19` con số đếm, `11` phụ thuộc sao đi kèm).
- **Giải mã luật chỉ định riêng Thiên Can năm sinh (`toan_thu_q2.json`):** Trong `128` luật `can:`, **`108 / 128` (`84.38%`)** thực chất được giải thích gọn bằng sự hiện diện của `Lộc Tồn / Kình Dương / Tứ Hóa` theo can năm chiếu về đúng cung (như hàm `vi_nam` đã mã hóa) — chỉ còn `20` luật (`15.62%`) chưa giải thích được.
- **Phân rã `Mutual Information` (lượng thông tin tương hỗ trên `2.929` cặp luật–ý, `H(Ý) = 6.11362 bits`):**
  - Biết **`Cung`**: **`3.51081 bits` (`57.43%`)** — hơn nửa nội dung chỉ do chủ đề cung quyết định.
  - Cộng thêm **`Sao chính`**: **`+0.65593 bits` (`+10.73%`)** → `4.16674 bits`.
  - Cộng thêm **`Điều kiện tổ hợp sao đi kèm / sáng tối / hóa (dk)`**: **`+0.69720 bits` (`+11.40%`)** → **`4.86394 bits` (`79.56%`)**!
  - **Còn dư `1.24968 bits` (`20.44%`)** nằm ở sự bất đồng giữa các sách hoặc tên cặp/chi tiết chưa mã hóa hết trong `ops`.

---

## 4. Thí Nghiệm 15 (`TN15 / W2-07`) — Kiểm Định Mù Đôi Thực Nghiệm Tổ Hợp Sao Trên Cung

Áp cùng giao thức chuẩn **`run_w2_07_blind_protocol`** (`20.000` hoán vị, `Bonferroni × 7`, **0 chỉnh trọng số sau khi nhìn nhãn**) với phân cực tiên nghiệm khóa cứng trên `19` cặp đối nghĩa `dong_dang.Y` + `14 Bộ Phụ Tinh theo Thế`:

| Phép thử / Bộ máy tổ hợp cung | Tập `Q4` nội mẫu (`n=113`) `AUROC` | **`40` lịch sử chuẩn vàng (`20+/20-`) `AUROC`** | `p_raw` (1 phía) | **`p_Bonf` (`× 7`)** | Phán quyết (`α = 0.01`) |
|---|---:|---:|---:|---:|---|
| *Trung Châu Q1* (`1.172` luật) | `0.5850` (`p=0.2216`) | **`0.3538`** *(ngược chiều!)* | `0.9179` | **`1.0000`** | **BÁC BỎ** |
| *Toàn Thư Q1+Q2+Q3* (`1.807` luật) | `0.5367` (`p=0.1258`) | `0.5325` | `0.3523` | **`1.0000`** | **BÁC BỎ** |
| *Tân Biên* (`767` luật) | `0.4340` (`p=0.6814`) | `0.5063` | `0.7120` | **`1.0000`** | **BÁC BỎ** |
| `14 Bộ Phụ Tinh theo Thế` | `0.5083` (`p=0.3277`) | `0.5888` | `0.1275` | **`0.8925`** | **BÁC BỎ** |
| `Đồng thuận 3 phái (≥ 2/3)` | `0.5347` (`p=0.2903`) | `0.5200` | `0.4383` | **`1.0000`** | **BÁC BỎ** |
| *Trích Thiên Tủy* nghiệm duy nhất (`n=28`, `3 phái`) | — | `0.6667` (`Bo14=0.5000`) | `0.1025` | **`0.7175`** | **BÁC BỎ** |
| `LOOCV Ridge 97 ý đồng dạng` (`40` lịch sử) | — | Acc = **`0.4000`** (null: `0.4911 ± 0.1037`) | `0.8363` | **`1.0000`** | **BÁC BỎ** |

> **Kết luận tối hậu về tổ hợp sao trên cung:** Kể cả khi dùng đủ `4.182` luật tổ hợp chi tiết của cả `3` phái lớn + `14 Bộ Phụ Tinh`, khả năng dự đoán kết cục đời thật ngoài tập mẫu vẫn là **`0/7` vượt ngưỡng `p_Bonf < 0.01`** (thậm chí vector `97` ý đồng dạng qua học máy chéo `LOOCV` chỉ đạt `40.0%`, thua tung đồng xu `50%`). **Chú ý hội tụ liên viện:** Song song ngay trong lúc đó, Viện Bát Tự Thực Chứng (`yi-bat-tu` Đợt 2, `01a2bd5b`) cũng đo được **`0/6` phép thử `W2-07` vượt `Bonferroni < 0.01` (`tất cả p_Bonf = 1.0`)**, **`68.5%` năm báo động kép** (Tử Vi `71.77%`), và **`100%` thập kỷ cảnh báo** (Tử Vi `100%`)!

---

## 5. 4 Việc Kỹ Thuật Cụ Thể `yi-chronos` Nên Sửa Ngay Ở Tầng Tổ Hợp Cung

1. **Sửa lỗi `26` luật chết trong `data/tu_vi/tan_bien_cung.json`:** Đổi mã `"tuan_khong"` → `"tuan"` và `"triet_khong"` → `"triet"` (hoặc map bí danh trong `nguyet_do.La`) để hồi sinh toàn bộ `26` luật Tân Biên đang chết im lặng (`0 / 518.400`).
2. **Gắn cờ minh bạch cho `14` luật `astro_unsat` & `bo_phu_tinh.py`:** Sửa nhãn hiển thị của `bo_phu_tinh.py` để phân biệt *"cả hai sao cùng ô"* với *"1 sao trong cung + sao kia hội chiếu"*, và dán nhãn *"Chỉ áp dụng Nam Phái"* cho `toan_thu_q3:10102` (`Hỏa–Linh đồng cung`) hoặc kiểm tra lại `13` luật `astro_unsat` còn lại.
3. **Bổ sung `('Thái Dương', 'Thái Âm')` vào ghi chú tài liệu `_CAP_DONG_CUNG`:** Để rõ sự khác biệt giữa `24` cặp đồng cung toán học và `23` cặp `khop_la` cố ý giữ.
4. **Dập ảo giác tự mâu thuẫn `44.38%` trên giao diện 12 cung:** Khi 3 sách cùng bật cả hai vế `(y, y_trai)` (như `Điền Trạch 71.77%`), **tuyệt đối không in liền mạch kiểu "đúng cả hai"** — phải gom thành khung **"Điểm phân hóa giữa các trường phái (Sách A nói X / Sách B nói ngược lại Y)"** kèm ghi rõ **`11.6%–31.0%` tổ hợp lật cực** và **không bao giờ dùng để đoán định số phận**.

---

## 6. Minh Oan Văn Bản Học & Chuẩn Tôn Trọng Tác Giả (Chỉ Đạo CEO Anh Thắng — `28/12/2026`)

> *"Không nên dùng phán định số phận, mà nên dùng là kinh nghiệm cổ nhân, tất nhiên là có xác suất đúng / gần đúng; nhưng nếu chưa chứng minh được nó sai, thì vẫn cần trích dẫn đầy đủ sách, nhưng một cách tôn trọng tác giả."* — **CEO Anh Thắng (`ADR-0002`)**

### 6.1. Rất Nhiều Luật "Chết `0/518.400`" Thực Chất Là Do Máy Áp Nhầm Hệ Quy Chiếu Lên Tác Giả
Không được vội gán lỗi cho tiền nhân khi chưa đối chiếu đúng hệ an sao và bảng tra của chính sách đó:
- **`trung_chau_hoa_dieu:40045` (*Thiên Phủ Hóa Khoa*):** Không phải tác giả viết bậy — **Vương Đình Chi** (*Trung Châu*) ghi chép cẩn trọng truyền thống `Nhâm Khoa = Thiên Phủ` vốn có mặt ở **`10/21` sách** trong kho (`TN9`). Chỉ vì máy đang kiểm dưới bảng mặc định (`Nhâm Khoa = Tả Phù`) nên luật này bị ép thành `0/518.400`.
- **`toan_thu_q3:10102` (*Hỏa Tinh đồng cung Linh Tinh*):** Hoàn toàn khả thi trong phái an **Hỏa/Linh thuận–nghịch theo Âm Dương (Nam Phái)**. Nó chỉ bằng `0/720` khi ép chạy dưới công thức chạy cùng chiều Bắc Phái của `an_sao.py`.
- **`26` luật `tuan_khong` / `triet_khong` trong `tan_bien_cung.json`:** Là kinh nghiệm của cụ **Vân Đằng Thái Thứ Lang** (*Tân Biên*), bị tắt hoàn toàn chỉ vì lệch tên biến giữa dữ liệu (`tuan_khong`/`triet_khong`) và bộ nạp (`tuan`/`triet` trong `nguyet_do.La`).

### 6.2. Lực Thống Kê (`Statistical Power`) & Kỷ Luật Giữ Trích Dẫn
Với **`N = 40`** (`20+/20-`, `SE₀ = 0.0924`) và `Bonferroni × 7`, `TN15` chỉ đủ lực `80%` để bác bỏ khả năng **tiên tri định mệnh cứng (`AUROC ≥ 0.853`)**. Muốn đủ lực kiểm chứng kinh nghiệm xác suất vừa phải (`AUROC = 0.55–0.65`) cần **`N ≈ 217–1.951`** ca. Do đó:
- **Gỡ bỏ giọng "phán định số phận"**, chuyển sang khung **"Kinh nghiệm quan sát có xác suất của cổ nhân / học giả tiền bối"**.
- **Giữ nguyên trích dẫn đầy đủ và tôn trọng tác giả** (tên tác giả, tên sách, quyển, trang) cho mọi quan sát chưa bị chứng minh sai toán học.
- **Tôn trọng khác biệt trường phái:** Khi hai sách ghi nhận trái chiều (`37.1%–40.9%`), đặt song song rõ ràng kèm đúng bảng độ sáng/Tứ Hóa/phép an của từng tác giả để người đọc tự đối chiếu và suy ngẫm.
