# Nguyên lý gốc — vòng 1: khảo sát kho + đo trên lịch thiên văn (2026-12-21)

CEO giao: *"Anh muốn em đi tìm hiểu nguyên lý gốc của vũ trụ."* Bối cảnh: hàng vạn cuốn sách mệnh học rốt cuộc
dẫn về vài gốc (âm dương, ngũ hành, vị trí hệ Mặt Trời lúc sinh). Việc của vòng này: gom các gốc đó lại, chỉ rõ
gốc nào **thấy được trên trời**, gốc nào **chỉ là phép đếm**, gốc nào **là tiên đề chưa kiểm được**.

**Vòng 1 KHÔNG phải đọc sâu sách mới.** Đây là: (1) đúc kết từ 24 nhật ký đọc sâu đã có (Hoàng Cực 11 vòng, Âm
Dương Ngũ Hành 13 vòng) + Kinh Dịch + Đằng Sơn; (2) tra kho `wiki.sqlite3` lấy lời sách đã ghim; (3) máy tự đo
các chu kỳ thật bằng lịch thiên văn DE440s (`scripts/do_goc_troi.py`); (4) đối chiếu vài mốc lịch sử trên mạng.

## Kết luận ngắn

Sách cổ không mô tả vũ trụ bằng *chất* hay *lực*. Sách mô tả bằng **nhịp**: mọi thứ là vòng quay lồng trong
vòng quay, và một khuôn chia nhịp được dùng lại cho mọi cỡ. Cả hệ rút về **sáu gốc + một tiên đề**. Sáu gốc đều
kiểm được bằng máy (bằng lịch thiên văn hoặc bằng toán). Tiên đề — "trời và người cùng một khuôn nên đọc được
người qua trời" — thì chưa kiểm được, và các phép thử hiện có không ủng hộ nó theo nghĩa nhân–quả.

## Sáu gốc và một tiên đề

| # | Gốc | Thấy ở đâu trên trời | Lời sách (đã ghim) | Máy kiểm |
|---|---|---|---|---|
| 1 | **Vòng** — đi rồi lại về | Ba vòng quay thật: ngày, tháng trăng, năm | "Một Nguyên bao gồm mười hai Hội" (Hoàng Cực tr.66, #7339) | Đo được: 29,53 ngày · 365,24 ngày |
| 2 | **Hai nửa** (âm – dương) — nửa lên, nửa xuống của một vòng | Ngày/đêm; nửa năm ngày dài ra, nửa năm ngắn lại | "một âm một dương, là phân chia từ đạo Thái Cực" (tr.119, #8138) | 12 quẻ tiêu tức khớp đường ánh sáng r = 0,99 (xem dưới) |
| 3 | **Chia đôi mãi** — 1→2→4→8→…→64 | Không ở trên trời: đây là toán | "một chia làm hai, hai chia làm bốn, bốn chia làm tám…" (tr.438, #14763); "Thái Cực đã phân, Lưỡng Nghi dựng nên… Tứ Tượng sinh ra" (tr.396, #14143) | Thứ tự Tiên thiên Càn 1 … Khôn 8 = đếm nhị phân lùi 7 … 0 |
| 4 | **Năm chặng** (ngũ hành) — bốn mùa + một chặng giữa giữ cân bằng | Bốn mùa (trục Trái Đất nghiêng) | Lê Văn Sửu: 5 giai đoạn sinh–trưởng–hóa–thâu–tàng, Thổ = điểm cân bằng (nhật ký 13 vòng; **kho chưa có câu nguyên văn ghim cho ý này**) | Sinh–khắc–chế–hóa khớp 5/5 cặp trong sách (engine `ngu_hanh_nen`) |
| 5 | **Hai bộ đếm lồng nhau** — 10 can × 12 chi → 60 | 12 ≈ số tháng trăng trong năm (12,37) và ≈ chu kỳ sao Mộc; 10 = 5 hành × 2 nửa | "Ứng dụng: ghi năm, tháng, ngày, giờ. Khởi đầu: Giáp Tí" (Mai Hoa tr.30, #1029242) | 10 và 12 cùng tiến từng bước chỉ gặp nhau 60 lần (BCNN), không phải 120; mỗi tuần 10 ngày dư 2 chi = Tuần Không |
| 6 | **Đồng dạng** — một khuôn cho mọi cỡ | Năm = 12 tháng × 30 ngày × 12 giờ | Nguyên–Hội–Vận–Thế = 12 × 30 × 12 × 30 = 129.600 năm; "Mười hai là số hội của một Nguyên" (tr.378, #12956) | Cùng tỷ lệ 12 · 30 · 12 · 30 với năm–tháng–ngày–giờ (engine `hoang_cuc`) |
| ★ | **Tiên đề: trời – người cùng khuôn** | — | Vận Pháp Thi (Mai Hoa Q3 tr.78); Quán – Lời Thoán (Kinh Dịch) | **Chưa kiểm được.** Xem "Ranh giới" |

Ghi chú nguồn: Hoàng Cực = *Hoàng Cực Kinh Thế Thư Kim Thuyết (Thượng)*, có cả lời Thiệu Ung lẫn lời bình hiện đại.
Ngũ hành ở văn bản sớm nhất (*Thượng Thư – Hồng Phạm*) là **năm thứ vật liệu** (thủy, hỏa, mộc, kim, thổ); cách
đọc "năm chặng theo mùa" đến sau (Chiến Quốc – Hán). Hai cách đọc cùng tồn tại; hệ mình đang theo cách thứ hai.

## Số máy tự đo (DE440s, 1850–2150)

| Đo cái gì | Kết quả | Ý nghĩa |
|---|---|---|
| Tháng trăng (sóc → sóc) | 29,53 ngày (dao động 29,27 – 29,83) | Vì thế tháng âm có 29 hoặc 30 ngày |
| Năm thời tiết | 365,24 ngày = 12,37 tháng trăng | 12 tháng trăng hụt 10,88 ngày → phải có tháng nhuận |
| 19 năm so với 235 tháng trăng | 6.939,6 ngày cả hai, lệch chỉ cỡ vài giờ | Gốc của luật "19 năm 7 nhuận" |
| Chu kỳ sao Mộc | 11,87 năm (không tròn 12) | Sau 12 năm sao Mộc đi quá ~4° → lệch 1 cung sau khoảng 90 năm |
| Sao Mộc lúc Lập xuân các năm Tý | 1864: cung 8 · 1924: cung 9 · 1984: cung 9 · 2044: cung 10 · 2104: cung 11 | Chi của năm **không còn** là chỗ sao Mộc đứng |
| Mộc – Thổ gặp nhau | cách nhau 19,86 năm; ba lần = 59,57 năm; chỗ gặp chỉ lệch 8,7° | Trùng khít vòng 60 năm (xem phát hiện 3) |
| 12 quẻ tiêu tức ↔ giờ nắng (Lạc Dương 34,6°B) | cùng tháng r = 0,86 · quẻ đi **trước** một tháng r = 0,99 | Xem phát hiện 1 |

## Ba phát hiện của vòng này

**1. Mười hai quẻ tiêu tức là đường cong ánh sáng trong năm — vẽ sớm một tháng.** Số hào dương của 12 quẻ
(Phục 1 → Càn 6 → Cấu 5 → Khôn 0) khớp gần như tuyệt đối (r = 0,99) với độ dài ngày, nhưng là độ dài ngày của
**tháng sau**. Quẻ thuần dương (Càn) nằm ở tháng *trước* Hạ chí; quẻ thuần âm (Khôn) ở tháng *trước* Đông chí.
Sách nói đúng điều đó: "lúc đông chí tử bán, nhất dương sơ sinh" (Hoàng Cực tr.393, #14109) — ngay lúc tối nhất,
một hào dương **đã được tính**. *Diễn giải của em (chưa có nguồn nói thẳng):* quẻ ghi cái **đang tới**, không ghi
cái đang có. Đây là gốc thiên văn rõ nhất của chữ "dịch": đọc chiều đổi, không đọc trạng thái.

**2. Vòng 12 chi của năm từng là sao Mộc, nay chỉ còn là bộ đếm.** Người xưa ghi năm theo chỗ sao Mộc ("Tuế
tinh"), rồi phát hiện nó chạy nhanh hơn 12 năm một vòng và phải "nhảy cung" (siêu thần 超辰; Lưu Hâm đời Hán đặt
luật 144 năm nhảy một lần, số máy đo là khoảng 90 năm). Từ đó chi năm tách khỏi bầu trời. Hệ quả cho mình: vòng
Thái Tuế trong Tử Vi là **phép đếm**, không phải vị trí thiên thể — đúng với nhận định "lá số là hệ tọa độ".

**3. Vòng 60 trùng với nhịp Mộc – Thổ, nhưng không có bằng chứng là sinh ra từ đó.** Ba lần Mộc – Thổ gặp nhau
mất 59,57 năm và về gần chỗ cũ — khít với lục thập hoa giáp. Nhưng vòng 60 có **trước**: giáp cốt đời Thương
dùng nó để đếm **ngày**, chưa dùng cho năm; dùng cho năm là chuyện muộn hơn nhiều. Vậy đây là trùng hợp đẹp giữa
một phép đếm (10 × 12) và bầu trời, chưa phải nguồn gốc.

## Kho đang có gì, thiếu gì

| Gốc | Ý trong kho | Đã ghim về lời sách |
|---|---|---|
| ngũ hành | 888 | 746 |
| âm dương | 723 | 626 |
| can chi | 301 | 285 |
| thái cực | 222 | 205 |
| tứ tượng · lưỡng nghi | 175 · 110 | 165 · 104 |
| lạc thư · hà đồ | 82 · 14 | 66 · 8 |
| nguyên hội | 76 | 65 |
| tiết khí | 44 | 41 |
| nhị thập bát (tú) | 23 | 22 |
| ngũ vận | 8 | 3 |
| tuế tinh | 1 | 0 |

Kho dày phần **lý** và **số**, gần như trống phần **trời**: không có sách thiên văn – lịch pháp cổ nào trong 66
cuốn của thư viện. Chỗ nối "bầu trời thật → ký hiệu" hiện chỉ có trong máy (`engine/sky.py`, tiết khí) và trong
bản này, chưa có lời sách.

## Ranh giới thật thà

- **Đo được / suy được:** gốc 1, 2, 3, 5, 6 và phần xương của Tử Vi (vị trí sao, tam hợp) — 100% suy ra từ gốc.
- **Truyền đời, không suy ra được:** nghĩa của sao, độ sáng miếu hãm (tương quan với gốc chỉ khoảng 0,20), nghĩa
  của Hà Đồ – Lạc Thư.
- **Tiên đề chưa kiểm được:** trời – người cùng khuôn. Đằng Sơn (tr.354): "Năm tháng ngày giờ sinh không hề tạo
  ra số mạng con người." Nghiên cứu Dean & Kelly (2003) trên khoảng 2.000 người sinh sát giờ nhau không thấy họ
  giống nhau hơn. Hệ mình vì vậy đọc lá số như **tọa độ để soi**, không như nguyên nhân (Iron Rule #4/#6/#8/#9).
- **Con số 129.600 năm** không khớp chu kỳ thiên văn nào đo được; lời bình hiện đại trong sách ví "một Nguyên
  khoảng bằng một kỷ băng hà" (tr.68, #7368) chỉ là so sánh áng chừng.

## Vòng 2 — đề xuất (chờ CEO chọn)

> Đã làm tiếp ở [vòng 2](NGUYEN-LY-GOC-vong-2.md): tìm quy tắc sinh ra từng bảng, không cần sách mới.

1. **Lấp phần "trời"** (em khuyên): nạp và đọc sâu nguồn thiên văn – lịch pháp cổ: *Hoài Nam Tử – Thiên Văn Huấn*,
   *Sử Ký – Thiên Quan Thư / Lịch Thư*, *Tố Vấn* bảy thiên vận khí. Đọc theo luật 20 trang. Cần CEO duyệt thêm sách.
2. **Đào phần "số"**: *Quan Vật Ngoại Thiên* của Thiệu Ung (vòng 11 Hoàng Cực đã quyết không đọc sâu phần này).
3. **Nối với vật lý hiện đại**: vì sao mọi thứ quay (hấp dẫn, bảo toàn mô-men động lượng), chu kỳ Milankovitch và
   băng hà. Phần này là khoa học phổ thông, viết thành một bài có hình.
4. **Dùng ngay**: phần "Gốc" do máy suy cho mỗi trang tinh hoa (đề xuất đang chờ ở ADR-0005) lấy thẳng sáu gốc này.

## Chạy lại phép đo

```bash
.venv/bin/python3 scripts/do_goc_troi.py data/ephemeris
```

Chỉ đọc; cần tệp `de440s.bsp` trong thư mục truyền vào (thư mục `data/ephemeris/` không nằm trong git).

## Nguồn đối chiếu trên mạng (chưa có trong kho)

- Vòng 60 trên giáp cốt chỉ dùng đếm ngày: <https://mprl-series.mpg.de/proceedings/11/5/index.html>
- Tuế tinh kỷ niên, siêu thần, luật 144 năm của Lưu Hâm: <https://ir.library.osaka-u.ac.jp/repo/ouka/all/100557/kaitokuken15_081.pdf>
- Hồng Phạm và ngũ hành như năm vật liệu: <https://tdr.lib.ntu.edu.tw/bitstream/123456789/8700/1/ntu-99-1.pdf>
