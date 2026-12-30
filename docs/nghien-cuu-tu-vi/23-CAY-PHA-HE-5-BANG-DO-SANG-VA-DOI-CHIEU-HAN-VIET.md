# 23. Cây Phả Hệ 5 Bảng Độ Sáng & Đối Chiếu `han_viet.json` ↔ Tự Điển Lục Thư

Nghiên cứu **Đợt 44** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** mở rộng ma trận đối chiếu độ sáng `14` chính tinh từ `3` sách lên đủ **`5` bảng độc lập** (`10` cặp so sánh chéo) và kiểm định độc lập độ chuẩn xác của bảng âm `han_viet.json` (máy rút bằng thống kê đồng xuất hiện từ sách song ngữ) so với tự điển Lục Thư (`pack_tu_dien_luc_thu_hu_tu.json`). Mọi số liệu dưới đây tái lập hoàn toàn bằng `scripts/tu_vi_lab/kiem_chung_dot_44_5_bang_do_sang_va_han_viet.py` và lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-44-5-bang-do-sang-va-han-viet.json`.

> Lưu ý phương pháp: Đây là nghiên cứu **văn bản học và kiểm định thống kê** trên dữ liệu cổ tịch và sách hiện đại nhằm tách bạch **nguồn truyền bản nhất quán** khỏi **dị bản hoặc lỗi chế bản**. Khi chưa chứng minh được truyền bản nào phản ánh quy luật thực nghiệm cao hơn, cả hai dòng truyền bản đều được trích dẫn tôn trọng tác giả.

---

## 1. Năm bảng độ sáng đối chiếu

| Ký hiệu | Nguồn | Số ô có nhãn / `168` | Ghi chú lọc |
| --- | --- | ---: | --- |
| `TT_Q2` | *Tử Vi Đẩu Số Toàn Thư* Quyển 2 (`data/tu_vi/do_sang_toan_thu_zh.json`) | `161` | Loại `6` ô không ghi và `1` ô in hai lần (`Phá Quân@Mùi`) nhất quán với Đợt 29 và Đợt 36 |
| `TT_Q3` | *Tử Vi Đẩu Số Toàn Thư* Quyển 3 (`data/tu_dien_co_nguon/do_sang_toan_thu_zh_quyen3.json`) | `130` | Bản văn theo từng sao/cung Quyển 3 |
| `TB` | *Tử Vi Đẩu Số Tân Biên* (`data/tu_vi/do_sang_tan_bien.json`) | `168` | Đủ `14 × 12` ô |
| `TC` | Trung Châu phái (`data/tu_vi/do_sang_trung_chau.json`) | `168` | Đủ `14 × 12` ô (gồm mức `nhàn`, xếp cùng nhóm cực tính trung tính `bình`) |
| `LGCT` | *Luận giải các chính tinh* (`data/tu_dien_co_nguon/do_sang_luan_giai_chinh_tinh.json`) | `147` | Thang `5` mức (không có `lợi` và `bất đắc`) |

Quy ước cực tính (`polarity`): `sáng` = `{miếu, vượng, đắc, lợi}`, `bình` = `{bình, nhàn}`, `tối` = `{hãm, bất đắc}`.

---

## 2. Ma trận phả hệ `10` cặp so sánh

| Cặp bảng | Ô trùng | Khớp tuyệt đối | Tỷ lệ | Khớp cực tính | Tỷ lệ cực tính |
| --- | ---: | ---: | ---: | ---: | ---: |
| `TB` ↔ `LGCT` | `147` | **`146`** | **`99,32%`** | **`146`** | **`99,32%`** |
| `TT_Q2` ↔ `TT_Q3` | `123` | **`105`** | **`85,37%`** | **`118`** | **`95,93%`** |
| `TT_Q3` ↔ `TC` | `130` | **`103`** | **`79,23%`** | **`115`** | **`88,46%`** |
| `TT_Q2` ↔ `TC` | `161` | **`102`** | **`63,35%`** | **`127`** | **`78,88%`** |
| `TT_Q3` ↔ `TB` | `130` | `61` | `46,92%` | `107` | `82,31%` |
| `TT_Q3` ↔ `LGCT` | `116` | `51` | `43,97%` | `94` | `81,03%` |
| `TB` ↔ `TC` | `168` | `61` | `36,31%` | `112` | `66,67%` |
| `TC` ↔ `LGCT` | `147` | `52` | `35,37%` | `99` | `67,35%` |
| `TT_Q2` ↔ `TB` | `161` | `54` | `33,54%` | `116` | `72,05%` |
| `TT_Q2` ↔ `LGCT` | `140` | `43` | `30,71%` | `96` | `68,57%` |

### Kết luận cây phả hệ

1. **Hai cụm truyền bản tách biệt rõ rệt:**
   - **Cụm *Toàn Thư* – *Trung Châu*:** `TT_Q2`, `TT_Q3`, `TC` khớp tuyệt đối với nhau **`63,35% – 85,37%`** (cực tính **`78,88% – 95,93%`**). Trong đó `TT_Q3` gần `TC` (`79,23%`) hơn hẳn `TT_Q2` gần `TC` (`63,35%`), phù hợp với nhận định ở Đợt 36 rằng khi Q2 và Q3 bất đồng thì bản *Trung Châu* thường nghiêng về Q3.
   - **Cụm *Tân Biên* Việt Nam:** `TB` và `LGCT` gần như đồng nhất tuyệt đối (**`146 / 147 = 99,32%`**).
   - **Khoảng cách liên cụm:** Mọi cặp xuyên cụm chỉ khớp tuyệt đối **`30,71% – 46,92%`** (cực tính **`66,67% – 82,31%`**).
2. **Mức đồng thuận toàn bộ `5` bảng:**
   - Trên **`109`** ô có đủ nhãn ở cả `5` bảng, chỉ **`32` ô** đồng thuận tuyệt đối nhãn (`miếu / vượng / ...`), còn **`80` ô** đồng thuận cực tính (`sáng / bình / tối`). Hệ quả thực tiễn cho người tra cứu là nên luôn ghi rõ **tên sách nguồn** đi kèm nhãn độ sáng thay vì coi một bảng duy nhất là chuẩn tuyệt đối.

---

## 3. Phân tích ô lệch duy nhất giữa `TB` và `LGCT`: `Thái Âm@Dần`

| Cung | `TT_Q2` | `TT_Q3` | `TB` | `TC` | `LGCT` |
| --- | --- | --- | --- | --- | --- |
| **Dần** | `ham` | `ham` | `ham` | `nhàn` | **`mieu`** |
| **Dậu** | `vuong` | `vuong` | `mieu` | `vuong` | *(khuyết)* |
| **Tuất** | `vuong` | `vuong` | `mieu` | `vuong` | `mieu` |
| **Hợi** | `mieu` | `mieu` | `mieu` | `mieu` | `mieu` |

Nguyên văn dòng trích trong `do_sang_luan_giai_chinh_tinh.json` tại `Thái Âm / dan` (trang tệp `20`): `"Miếu địa: Dần, Tuất, Hợi"`.

- So sánh với bộ ba `Miếu địa` của *Tân Biên* (`Dậu, Tuất, Hợi`) và việc `LGCT` lại bỏ khuyết đúng cung **`Dậu`**, ta thấy **giả thuyết có cơ sở cao nhất là lỗi chế bản/đánh máy một chữ tiếng Việt (`Dậu` → `Dần`)** trong bản in PDF *Luận giải các chính tinh* trang `20` (về thiên văn học biểu tượng, Thái Âm cũng sáng nhất quanh trục `Dậu–Tuất–Hợi`, không phải `Dần`). Cần giữ nhãn gốc kèm chú thích cảnh báo cho tới khi đối chiếu ảnh chụp trang `20` của sách in gốc.

---

## 4. Đối chiếu `han_viet.json` (rút thống kê) ↔ Tự điển Lục Thư

Đối chiếu toàn bộ **`109`** chữ đơn trong `data/tu_dien_co_nguon/han_viet.json` (`am_tung_chu`) với `engine/yi_wiki/packs/pack_tu_dien_luc_thu_hu_tu.json`:

- **Trùng khớp hoàn toàn:** **`101 / 109` (`92,66%`)**; **`0`** chữ thiếu trong tự điển Lục Thư.
- **`8` chữ khác nhau** chia thành đúng `2` nhóm bản chất hoàn toàn khác nhau:

| Chữ | `han_viet.json` (thống kê) | Tự điển Lục Thư | Số cặp (`phiếu`) | Phân loại nguyên nhân |
| --- | --- | --- | ---: | --- |
| `为` | `là` | `vi` | `9` (`64`) | **Lỗi gióng dịch nghĩa:** máy rút nghĩa động từ tiếng Việt `"là"` thay vì âm Hán-Việt `vi` |
| `之` | `tính` | `chi` | `1` (`14`) | **Lỗi gióng lệch cụm:** cùng `1` cặp (`14` phiếu) với `性`, dấu hiệu lệch cụm `之性` ↔ `"tính chất"` |
| `性` | `chất` | `tính` | `1` (`14`) | **Lỗi gióng lệch cụm:** cặp đôi trực tiếp với `之` ở trên |
| `凤` | `phượng` | `phụng` | `2` (`20`) | **Dị âm hợp lệ:** hai cách đọc Nam/Bắc của chữ Phượng/Phụng |
| `台` | `thai` | `đài` | `2` (`22`) | **Đa âm hợp lệ:** `Tam Thai` (*thai*) vs `đài` thiên văn |
| `喜` | `hỉ` | `hỷ` | `2` (`36`) | **Biến thể chính tả `i/y` hợp lệ** |
| `宿` | `tú` | `túc` | `2` (`24`) | **Đa âm hợp lệ:** `tinh tú` (*tú*) vs `túc` (trọ lại) |
| `辰` | `thần` | `thìn` | `2` (`24`) | **Đa âm hợp lệ:** `tinh thần / nhật nguyệt tinh thần` (*thần*) vs Địa Chi `Thìn` |

### Hệ quả kỹ thuật

- Phép đối chiếu độc lập xác nhận thuật toán rút thống kê `han_viet.json` đạt độ sạch nền rất cao (`92,66%` khớp từng chữ, thực chất **`106 / 109 = 97,25%`** chấp nhận được nếu tính cả `5` đa âm/biến thể chính tả hợp lệ), đồng thời chỉ đích danh **`3` mục nhiễu thống kê** (`为`, `之`, `性`) để **không dùng mù `han_viet.json` thay cho tự điển Lục Thư** trong các bộ nạp tra cứu chính thức.
