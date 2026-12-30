# 23. Cây Phả Hệ 5 Bảng Độ Sáng & Đối Chiếu `han_viet.json` ↔ Tự Điển Lục Thư

Nghiên cứu **Đợt 44** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** mở rộng ma trận đối chiếu độ sáng `14` chính tinh lên **`5` bảng trích từ `4` đầu sách** (`10` cặp so sánh chéo — lưu ý `TT_Q2` và `TT_Q3` là hai quyển cùng bộ *Toàn Thư*, `TB` và `LGCT` cùng dòng *Tân Biên*) và kiểm định độc lập **`109` chữ đơn** trong `han_viet.json` (`am_tung_chu`, tách biệt với `386` cặp cụm `cap`) so với tự điển Lục Thư (`pack_tu_dien_luc_thu_hu_tu.json`). Mọi số liệu dưới đây tái lập hoàn toàn bằng `scripts/tu_vi_lab/kiem_chung_dot_44_5_bang_do_sang_va_han_viet.py` và lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-44-5-bang-do-sang-va-han-viet.json`.

> Lưu ý phương pháp: Đây là nghiên cứu **văn bản học và kiểm định thống kê** trên dữ liệu cổ tịch và sách hiện đại nhằm tách bạch **nguồn truyền bản nhất quán** khỏi **dị bản hoặc lỗi chế bản**. Khi chưa chứng minh được truyền bản nào phản ánh quy luật thực nghiệm cao hơn, cả hai dòng truyền bản đều được trích dẫn tôn trọng tác giả.

---

## 1. Năm bảng độ sáng đối chiếu

| Ký hiệu | Nguồn | Số ô có nhãn / `168` | Ghi chú lọc |
| --- | --- | ---: | --- |
| `TT_Q2` | *Tử Vi Đẩu Số Toàn Thư* Quyển 2 (`data/tu_vi/do_sang_toan_thu_zh.json`) | `161` | Hình khắc thô: loại `6` ô không ghi và `1` ô in hai lần (`Phá Quân@Mùi`), **không bù** `7` ô từ `loi_quyen_2.bu` (khác Đợt 29 gọi `nhom_sang()` có bù) |
| `TT_Q3` | *Tử Vi Đẩu Số Toàn Thư* Quyển 3 (`data/tu_dien_co_nguon/do_sang_toan_thu_zh_quyen3.json`) | `130` | Bản văn theo từng sao/cung Quyển 3 |
| `TB` | *Tử Vi Đẩu Số Tân Biên* (`data/tu_vi/do_sang_tan_bien.json`) | `168` | Đủ `14 × 12` ô |
| `TC` | Trung Châu phái (`data/tu_vi/do_sang_trung_chau.json`) | `168` | Đủ `14 × 12` ô (gồm mức `nhàn`, xếp cùng nhóm cực tính trung tính `bình`) |
| `LGCT` | *Luận giải các chính tinh* (`data/tu_dien_co_nguon/do_sang_luan_giai_chinh_tinh.json`) | `147` | Thang `5` mức (không có `lợi` và `bất đắc`); **khuyết `21` ô**: `9/12` cung `Thái Âm` và `12/12` cung `Vũ Khúc` |

Quy ước cực tính (`polarity`): `sáng` = `{miếu, vượng, đắc, lợi}` (theo thang điểm `lợi = +1`), `bình` = `{bình, nhàn}`, `tối` = `{hãm, bất đắc}`. *(Lưu ý khác biệt với `engine/tu_vi/mieu_vuong_ham.py`: hàm `_nhom()` xếp `lợi` vào `giữa`; phép kiểm độ nhạy tương ứng được ghi ngay bên dưới.)*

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
2. **Mức đồng thuận toàn bộ `5` bảng & độ nhạy cực tính:**
   - Trên **`109`** ô có đủ nhãn ở cả `5` bảng, chỉ **`32` ô** đồng thuận tuyệt đối nhãn (`miếu / vượng / ...`), còn **`80` ô** đồng thuận cực tính theo quy ước `lợi → sáng`.
   - **Kiểm độ nhạy theo `_nhom()` của `mieu_vuong_ham.py` (`lợi → bình`):** số ô đồng thuận cực tính trên `5` bảng giảm từ `80` xuống **`74`**, `7/10` cặp có thay đổi (chẳng hạn `TT_Q2↔TT_Q3`: `116/123 = 94,31%`, `TT_Q2↔TB`: `105/161 = 65,22%`, `TT_Q2↔TC`: `122/161 = 75,78%`, `TT_Q2↔LGCT`: `88/140 = 62,86%`, `TT_Q3↔TB`: `103/130 = 79,23%`, `TT_Q3↔TC`: `111/130 = 85,38%`, `TT_Q3↔LGCT`: `90/116 = 77,59%`). Kết luận tách thành `2` cụm truyền bản không đổi. Hệ quả thực tiễn là nên luôn ghi rõ **tên sách nguồn** đi kèm nhãn độ sáng.

---

## 3. Phân tích ô lệch duy nhất giữa `TB` và `LGCT`: `Thái Âm@Dần`

| Cung | `TT_Q2` | `TT_Q3` | `TB` | `TC` | `LGCT` |
| --- | --- | --- | --- | --- | --- |
| **Dần** | `ham` | `ham` | `ham` | `nhàn` | **`mieu`** |
| **Dậu** | `vuong` | `vuong` | `mieu` | `vuong` | *(khuyết)* |
| **Tuất** | `vuong` | `vuong` | `mieu` | `vuong` | `mieu` |
| **Hợi** | `mieu` | `mieu` | `mieu` | `mieu` | `mieu` |

Nguyên văn dòng trích trong `do_sang_luan_giai_chinh_tinh.json` tại `Thái Âm / dan` (trang tệp `20`): `"Miếu địa: Dần, Tuất, Hợi"`.

- **Hai chứng cứ bắt buộc giữ cạnh nhau (tránh suy diễn một chiều):**
  1. `LGCT` **không chỉ khuyết mỗi `Dậu`**: cả tệp `LGCT` khuyết **`21` ô**, gồm **`9/12` cung của `Thái Âm`** (`Tý, Sửu, Mão, Thìn, Tỵ, Ngọ, Mùi, Thân, Dậu` — do dòng `"Vượng địa: Thân, Tý"` trang tệp `20` không bắt được đề mục sao) và **`12/12` cung của `Vũ Khúc`** (lỗi tách dòng trang tệp `59`). Vì vậy việc thiếu `Dậu` ở `Thái Âm` không phải bằng chứng độc lập duy nhất.
  2. **Phản chứng nội tại trong `TT_Q2`:** dù hình khắc `TT_Q2` ghi `Thái Âm@Dần = hãm`, mục `loi_quyen_2.lech_hinh` của chính `do_sang_toan_thu_zh.json` lại ghi nhận **`Thái Âm@Dần = "miếu"` ở trang in `98`**.
- **Nhận định thận trọng:** Đặt cạnh bộ ba `Miếu địa` của *Tân Biên* (`Dậu, Tuất, Hợi`), khả năng chế bản/đánh máy nhầm một chữ tiếng Việt (`Dậu` → `Dần`) trong bản in *Luận giải các chính tinh* trang `20` vẫn rất đáng kiểm tra (lưu ý `TT_Q2`/`TC` đặt đỉnh của `Thái Âm` quanh `Tý–Sửu–Hợi`, còn `TB` đặt `Dậu` ở `miếu` trong khi `TT_Q2`/`TT_Q3`/`TC` xếp `Dậu = vượng`). Cần đối chiếu ảnh chụp gốc cả trang `20` *Luận giải các chính tinh* lẫn trang in `98` *Toàn Thư* Quyển 2 trước khi chỉnh nhãn.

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

### Hệ quả kỹ thuật (giới hạn chặt phạm vi kết luận)

- **Chỉ trên tập `109` chữ đơn `am_tung_chu`** (đã lọc qua bỏ phiếu): khớp tuyệt đối từng chữ với tự điển Lục Thư đạt **`101 / 109 = 92,66%`** (`0` chữ thiếu; `5` chữ dị âm/chính tả nêu trên là phân loại hậu kiểm thủ công, phần lớn do Lục Thư chỉ lưu `1` âm đại diện mỗi chữ như `đài`, `túc`, `thìn`; chỉ `3` chữ `为`, `之`, `性` là lỗi gióng thống kê rõ rệt).
- **Không suy rộng sang toàn bộ `386` cặp cụm `han_viet.json["cap"]`:** thống kê nội tại của chính `han_viet.json` ghi nhận `tu_kiem = {am_khop: 259, it_doi_chung: 68, am_lech: 59}` (`so_tu_chac: 128`, còn **`15,28%` `am_lech`** — ví dụ `港台` bị gióng nhầm thành `"Hương Cảng"`, còn `之性 → "Tính chất"` lại tự chấm `am_khop`). Do đó **không dùng mù `han_viet.json` thay cho tự điển Lục Thư** trong các bộ nạp tra cứu chính thức.
