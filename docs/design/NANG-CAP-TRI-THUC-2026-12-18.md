# Nâng cấp kho tri thức yi: học từ hs-code-api (18/12/2026)

> **Trạng thái:** **ĐÃ CHỐT 18/12** — CEO chọn cả hai phương án khuyên ở mục 6. Quyết định ghi tại
> [`ADR-0004`](../decisions/0004-nang-cap-tri-thuc-ghim-nguon.md); ADR đó tách lại con số 5.465 theo nguồn thật
> (2.032 ý ghim được vào bảng `sao_noi_dung`, còn 3.433 ý phải soát lại).
> **Người soạn:** Claude, theo yêu cầu CEO ngày 18/12: *"học các dự án quản trị nhiều data để nâng cấp chính repo
> của em lên tầng cao mới"*.
> **Đo lại được:** `.venv/bin/python3 scripts/do_ghim_trich.py` (chỉ đọc, ~5 giây, không gọi mô hình AI).
> **Tài liệu trước:** [`mang-luoi-tri-thuc-bao-cao-2026-06-26.md`](mang-luoi-tri-thuc-bao-cao-2026-06-26.md) (soát
> "bộ não" tháng 6) và [`pike-rag-yi-chronos-schema-2026.md`](pike-rag-yi-chronos-schema-2026.md) (thiết kế bộ tìm hiện có).

## 1. Vì sao học từ hs-code-api

Hai dự án có cùng một hình dạng:

| | hs-code-api | yi |
|---|---|---|
| Kho gốc | Biểu thuế, chú giải, văn bản luật: **nguyên văn, đánh số tới từng câu** | Sách cổ Tử Vi, Mai Hoa, Bát Tự, Kinh Dịch… |
| Việc phải làm | Từ "vạn vật" quy về **một mã HS** có căn cứ | Từ một câu hỏi về người, tìm ra **câu sách gốc** nói về đúng cấu hình đó |
| Ai đọc | AI đọc luật và lập luận; **máy chỉ kiểm câu trích có thật** | Hội đồng sage đọc sách; hiện **chưa máy nào kiểm** |

Điểm cốt lõi của hs-code-api (ADR-0005): *"Repo là bản đồ luật; LLM là người đọc."* Kho giữ nguyên văn và các mối
nối; AI đọc và phán đoán; **máy kiểm điều kiểm được**: câu trích có đúng từng chữ không. Đây chính là luật
"quote-or-silence" (có nguồn mới nói, không có thì im) của yi. Chỉ khác: yi đang giữ luật này **bằng lời dặn trong
prompt**, còn hs-code-api giữ **bằng máy**.

## 2. Đo trên kho yi ngày 18/12 (máy, không AI)

**a) Câu trích của mỗi "ý" (atom: một mẩu tri thức hỏi–đáp tách từ sách) có nằm trong đoạn sách gốc không?**

Đã bỏ định dạng (in đậm, ngoặc kép, khoảng trắng) trước khi so, nên chỉ đếm sai thật.

| Loại | Số ý | Nghĩa |
|---|---:|---|
| Nguyên văn | **55.116** (81,6%) | Trích đúng từng chữ, ghim được vào sách |
| Gần đúng (≥ 90) | 3.841 | Sai dấu câu / lỗi quét chữ nhỏ |
| Lệch (70–90) | 2.215 | Đã bị AI **viết lại**, không còn là lời sách |
| Không thấy (< 70) | 6.328 | Neo trỏ sai đoạn, hoặc trích bịa |
| Rỗng | 3 | |
| **Tổng** | **67.503** | |

- 6.328 "không thấy" tập trung ở các lô nạp **không qua đoạn sách** (`sao_noi_dung_v1` 2.603, `legacy-q1q3` 980,
  bản chép video YouTube/TikTok ~540). Nhiều phần là **neo trỏ sai chỗ**, chưa chắc là bịa. Phải soát mới biết.
- **5.465 ý đang mang dấu "đã duyệt"** (`founder_verified = 1`) nhưng câu trích **không ghim được** vào sách
  (3.290 không thấy + 2.175 lệch). Lý do: lô máy sinh được tự duyệt (CEO uỷ quyền 01/07), mà lúc đó chưa có máy kiểm trích.

**b) Tìm theo chữ Hán**

| Bảng | Số lần 5 từ mẫu (天府 化忌 紫微 擎羊 命宮) có trong kho | Bộ tìm kiếm tìm ra |
|---|---:|---:|
| `chunks_v2` (đoạn sách đã tách) | 150 | **0** |
| `passages` (gồm 1.848 đoạn Thiên Kỷ tiếng Trung) | 407 | 144 |
| `tabular_verses` (điều văn Thiết Bản) | 15 | **0** |

Nguyên nhân: bộ tách từ `unicode61` coi cả dãy chữ Hán viết liền là **một từ**. Tiếng Việt có dấu cách nên vẫn tìm
tốt (Thiên Phủ: 675 kết quả). Nghĩa là **phần lớn kho nguyên văn tiếng Trung hiện "vô hình"** với tìm kiếm theo chữ.
Chỉ tìm theo nghĩa (vector) là còn với tới.

**c) Đã có sẵn, KHÔNG làm lại**

- Tìm lai (hybrid: tìm theo nghĩa + tìm theo chữ, trộn bằng RRF) cộng lan một bước qua 107.030 cạnh `atom_relations`,
  trong đó 104.584 cạnh có lý do: `engine/atomization/retriever.py` (P6, #61).
- Luật quote-or-silence; trường `chua_co_nguon` ở các tầng nghĩa.

## 3. Sáu kỹ thuật học được, và cách áp vào yi

| # | Kỹ thuật ở hs-code-api | Áp vào yi |
|---|---|---|
| K1 | **Ghim toạ độ** (ADR-0013, M-31). Câu trích không chép lại; lưu `(id đoạn, từ ký tự…đến ký tự)`, đọc ra bằng cắt chữ gốc. | Mỗi ý có thêm **trạng thái ghim** + toạ độ. Ý không ghim được vẫn giữ nhưng **không được dùng làm "lời sách"** khi luận. Ý mới (kể cả hai việc GPU #133/#134) phải ghim được mới vào kho. |
| K2 | **Máy kiểm vết** (`kiem_vet`, ADR-0011). Máy không phán nghĩa, chỉ kiểm trích có thật, trả lý do để AI trích lại. | Lớp kiểm sau Hội đồng sage / luận lá số: câu nào đặt trong ngoặc trích phải ghim được vào sách; không ghim được thì bỏ ngoặc và ghi "diễn giải". Quote-or-silence **chuyển từ lời dặn sang máy**. |
| K3 | **Đa hướng truy hồi, kiểm chéo** (ADR-0013): A tên → câu (khớp cụm), B đi theo bậc, C lan đồ thị (PageRank cá nhân hoá, kiểu HippoRAG 2), vector chỉ là lối phụ. | (a) **Sửa tìm chữ Hán**: thêm bảng tìm kiếm phụ tách từng chữ Hán. (b) Lan nhiều bước có xếp hạng thay cho lan 1 bước. (c) Đo xem hướng nào thực sự góp câu đúng. |
| K4 | **Đọc một lần, người đọc khác người phản biện** (ADR-0011). Điểm mơ hồ đi đúng một vòng: giải thích, chứng minh bằng nguyên văn, phản biện, kết luận. Vừa làm vừa ghi **sổ tay "vì sao hay tra sai"**. | Tách ý hiện chỉ dùng một mô hình. Thêm vòng phản biện bằng mô hình **khác họ**; ghi `DIEM_MO_HO`; mở sổ tay "vì sao hay luận sai" theo từng sao / cung. Áp ngay khi nhập kết quả GPU #133/#134. |
| K5 | **Bậc căn cứ** (`basis`) + **bảng chưa duyệt chỉ tư vấn** (ADR-0017). Kết luận nào cũng mang nhãn; dữ liệu chưa duyệt không được lật kết luận. | Mỗi câu luận mang nhãn `NGUYEN_VAN` / `DIEN_GIAI` / `CHUA_CO_NGUON`. Ý chưa ghim được chỉ đứng làm tư vấn. |
| K6 | **Củng cố ban đêm** (`ngu-dem`, ADR-0013 GĐ4). Ban ngày ghi nhanh; ban đêm chạy lô bằng mô hình rẻ. Khớp thì thêm tên gọi / cạnh (nhãn BỔ TRỢ, **không sửa nguyên văn**); lệch thì xếp hàng chờ soát. | Câu hỏi thật trong ngày + chỗ `chua_co_nguon` → hàng chờ "sách nào còn thiếu". Chạy trên máy GPU nhà / .131, **không đụng Claude**. |

**Kỷ luật đi kèm** (học từ ADR-0002, ADR-0005, ADR-0011):

- Mỗi giai đoạn có **cổng máy**, và phải phá thử chính cái cổng.
- **Một vào, một ra:** thứ mới thay thứ cũ nào thì ghi kèm ngày gỡ thứ cũ.
- Báo số kiểu *"dùng N lần thì mấy lần sai"*.
- Kiểm chỉ chạy khi đã nêu trước nghi ngờ cần kiểm. Không chạy bộ rồi vá từng ca.

## 4. Không học (khác bài toán)

- Mã HS có **một đáp án đúng**. Về con người thì yi **không có đáp án đúng để chốt** (Iron Rule #4/#6/#9: đọc đồng
  dạng, không đoán). Vì vậy không mang sang cơ chế "hai hướng gặp nhau thì chốt mã", cũng không làm "thực thể
  chốt mã". Kiểm chéo chỉ áp cho câu hỏi **"câu sách nào nói về cấu hình này"**, không áp cho kết luận về đời người.
- Ba làn duyệt PR theo rủi ro (ADR-0020) hợp đội nhiều người viết mã. yi hiện chủ yếu một người làm, nên **để sau**.

## 5. Lộ trình 5 giai đoạn

Mỗi giai đoạn được đo bằng một ca đi trọn trước khi sang giai đoạn sau.

| GĐ | Việc | Cổng (đạt mới sang GĐ sau) | Ai chạy |
|---|---|---|---|
| 1 | **Ghim nguồn (K1).** Công cụ tất định ghi trạng thái ghim + toạ độ cho 67.503 ý (bảng riêng `atom_ghim`, không xoá gì). Ý không ghim được không còn được bơm vào sage dưới dạng lời sách. | Dựng lại ra đúng số đếm của bảng mục 2a; 0 ý mới vào kho mà không ghim; test vào `gate_files.txt` | Máy, 0 AI |
| 2 | **Tìm chữ Hán (K3a).** Bảng tìm kiếm phụ tách từng chữ Hán cho `chunks_v2`, `passages`, `tabular_verses`. | 5 từ mẫu: số tìm ra = số có trong kho (150 / 407 / 15) | Máy, 0 AI |
| 3 | **Kiểm vết đầu ra + nhãn căn cứ (K2, K5).** | 20 câu hỏi vàng: 0 câu trích không ghim lọt ra người dùng | Máy, 0 AI |
| 4 | **Phản biện khi tách ý (K4).** Áp cho kết quả GPU #133/#134 khi nhập về; mở sổ tay "vì sao hay luận sai". | Lô #133/#134: báo N ý, mấy ý ghim được, mấy điểm mơ hồ | GPU nhà + mô hình miễn phí |
| 5 | **Ngủ đêm (K6)** + lan đồ thị nhiều bước (K3b), sau khi có số đo của GĐ 3. | Báo một đêm: N câu hỏi, mấy câu thiếu sách, mấy câu mới được nối | Cron .131, không Claude |

Hạn mức: GĐ 1–3 là mã tất định, không tốn lượt mô hình. GĐ 4–5 chạy trên GPU nhà hoặc mô hình miễn phí. Claude chỉ
thiết kế và soát.

## 6. CEO cần quyết

1. **Thứ tự.** Khuyên đi đúng 1 → 5: ghim nguồn trước, vì mọi bước sau đều dựa vào nó.
2. **5.465 ý "đã duyệt" mà không ghim được.** Khuyên: hạ về "cần soát lại". Dữ liệu giữ nguyên, không xoá; chỉ ngừng
   dùng các ý này làm lời sách cho tới khi soát xong. Soát bằng máy GPU nhà, rồi đưa lên bàn Duyệt Atoms.

## Nguồn đã đọc (hs-code-api `origin/main` 87c77fb3d, 18/12/2026)

- `AGENTS.md`, `docs/TONG-QUAN.md`, `docs/ke-hoach-mong-v2.md`
- ADR-0002, 0005, 0011, 0012, 0013, 0014, 0017, 0020
- `lib/tri-thuc/{ghim-toa-do,kiem-vet,lien-tuong,ngu-dem}.js`
- oz-infra-codex `brain/ket-luan/thuc-the-hs-2026-11-30.md` (HSGraphAgent ACL 2026, HippoRAG 2, sleep-time compute, KAG)
