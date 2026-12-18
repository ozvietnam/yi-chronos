# ADR-0004: Nâng cấp kho tri thức theo bài học hs-code-api; ghim nguồn trước

- **Ngày:** 2026-12-18
- **Người/AI quyết:** CEO chốt (chọn cả ba phương án khuyên ngày 18/12); Claude soạn
- **Trạng thái:** **đã chốt**
- **Kế hoạch chi tiết:** [`docs/design/NANG-CAP-TRI-THUC-2026-12-18.md`](../design/NANG-CAP-TRI-THUC-2026-12-18.md)

## Bối cảnh

CEO yêu cầu học các dự án quản trị nhiều dữ liệu, trước hết là hs-code-api, để nâng cấp yi. Bài học cốt lõi của
hs-code-api (ADR-0005, ADR-0013 của kho đó): kho giữ nguyên văn và các mối nối; AI đọc và phán đoán; máy kiểm điều
kiểm được, tức câu trích có đúng từng chữ trong nguồn không.

yi đã có luật quote-or-silence nhưng chỉ giữ bằng lời dặn trong prompt. Đo ngày 18/12 (`scripts/do_ghim_trich.py`,
chỉ đọc):

- 55.116 / 67.503 ý trích nguyên văn.
- Tìm theo chữ Hán gần như không ra: `chunks_v2` 0/150, `passages` 144/407, `tabular_verses` 0/15.
- Tách tiếp các ý không ghim được theo **nguồn thật** của chúng:

| Nhóm | Tất cả | Đang "đã duyệt" | Thực chất |
|---|---:|---:|---|
| Nguyên văn trong bảng `sao_noi_dung` | 2.603 | 2.032 | Đúng lời sách; neo trỏ vào đoạn giữ chỗ thay vì bảng nguồn |
| Diễn giải (AI viết lại, khớp 70–90) | 1.933 | 1.896 | Không còn là lời sách |
| Đúc kết từ video (Bôn Ba, Huy Tuấn, Nguyệt Đồ) | 938 | 741 | Vốn là tóm tắt lời nói, chưa máy nào đối chiếu với bản chép |
| Không thấy (neo có chữ thật nhưng không chứa câu trích) | 1.053 | 796 | Nghi trích bịa hoặc neo sai |
| Mất neo (đoạn neo chỉ có dấu trang / quá ngắn) | 2.016 | 0 | Cần tìm lại nguồn |

Con số 5.465 ý "đã duyệt mà không ghim được" báo CEO lúc hỏi = 2.032 + 1.896 + 741 + 796. Sau khi tách theo
nguồn thật, **2.032 ý ghim được** vào bảng `sao_noi_dung`, nên số phải soát lại còn **3.433**.

**Cập nhật 19/12 (khi thi hành):** lệnh `scripts/ghim_nguon.py` (bản `ghim_v1`) chốt **3.423 ý** bị hạ
(2.632 diễn giải gồm cả đúc kết video + 791 không thấy), lô `ghim_v1-20261219`. Chênh 10 ý so với bản đo
vì luật máy kỹ hơn: tìm lại được 20 ý neo lệch (câu trích nằm ở đoạn khác cùng sách), và câu trích chỉ sai
một chữ so với đoạn neo ngắn được tính "gần đúng" thay vì "mất neo". Kết quả toàn kho: 57.739 nguyên văn,
3.834 gần đúng, 2.864 diễn giải, 1.047 không thấy, 2.016 mất neo, 3 rỗng; 0 ý chưa có trạng thái.

## Các phương án đã cân nhắc

- **A.** Giữ nguyên, chỉ dặn kỹ hơn trong prompt. Loại: đó chính là cách đang để 18% câu trích trôi.
- **B.** Xoá các ý không ghim được. Loại: mất dữ liệu, và nhiều ý chỉ là neo sai hoặc đúc kết có chủ ý.
- **C.** Ghim nguồn bằng máy, gắn nhãn căn cứ, hạ dấu duyệt những ý không ghim được (có sổ ghi để quay lại),
  rồi đi tiếp 4 giai đoạn sau theo kế hoạch. **Chọn.**

## Quyết định

1. **Đi đúng thứ tự 5 giai đoạn:** (1) ghim nguồn, (2) tìm chữ Hán, (3) máy kiểm vết đầu ra + nhãn căn cứ,
   (4) phản biện khi tách ý, (5) củng cố ban đêm + lan đồ thị nhiều bước. Đạt cổng mới sang giai đoạn sau.
2. **Hạ về "cần soát lại"** (`founder_verified` 1 → 0) **3.433 ý** (số máy chốt khi thi hành: 3.423) đã duyệt mà không ghim được (diễn giải, đúc
   kết video, không thấy). Mỗi lần hạ ghi một dòng vào bảng sổ để khôi phục được. Không xoá gì. Soát bằng máy GPU
   nhà trước, rồi đưa lên bàn Duyệt Atoms.
3. **2.032 ý của kho nội-dung-sao giữ dấu duyệt**: ghim lại vào bảng nguồn thật `sao_noi_dung`.
4. Ý không ghim được **vẫn được tìm**, nhưng không bao giờ được trình bày là lời sách. Sage thấy chúng dưới nhãn
   "diễn giải / đúc kết", tách khỏi phần "trích nguyên văn".
5. Ý mới vào kho (kể cả kết quả việc GPU #133/#134) đều phải qua bước ghim; trạng thái ghim không được để trống.

## Vì sao ⭐

- Quote-or-silence là luật lõi của yi (Iron Rule #9, feedback "quote-or-silence"). Luật chỉ đứng vững khi **máy
  kiểm được**: lời dặn trong prompt đã để 18% câu trích trôi mà không ai biết.
- Máy chỉ kiểm "trích có thật", không phán nghĩa (ADR-0005 hs-code-api). AI vẫn là người đọc. Như vậy không đụng
  paradigm đọc đồng dạng (Iron Rule #4/#6/#8).
- Hạ dấu thay vì xoá: giữ "dê" để sau còn tìm lại "lễ" (nguyên tắc tiếc dê tiếc lễ, Iron Rule #5).

## Hệ quả

- **Được:** người đọc biết câu nào là lời sách thật; sage không trích bịa lọt ra ngoài; số đo chạy lại được bằng
  một lệnh.
- **Mất / đánh đổi:** 3.423 ý tạm rời bàn "đã duyệt", nên các tính năng chỉ đọc ý đã duyệt (ví dụ `than_cu.py`)
  có thể ít trích hơn tới khi soát xong. Thêm 2 bảng vào `wiki.sqlite3` (`atom_ghim` + sổ `atom_ghim_ha_dau`;
  không thêm cột vào `atomic_questions` vì bảng đó có trigger dựng lại FTS mỗi lần sửa); máy chủ cần chạy bước nâng
  cấp DB sau khi deploy.
- **Ảnh hưởng tới:** bảng mới `atom_ghim` + `atom_ghim_ha_dau`, bộ tìm `engine/atomization/retriever.py`, phần bơm tri thức cho
  sage `engine/ai/expert_context.py`, bước tách ý `engine/atomization/atomizer.py`, cổng kiểm tra.
