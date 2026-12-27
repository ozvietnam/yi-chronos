# Khảo Sát & Thẩm Định Công Nghệ Cho `yi-chronos` — Đặc Biệt Dây Chuyền Đẳng Cấu 4 Tầng ("Sách Cổ >>> Ý Nghĩa >>> Quy Luật >>> Diễn Giải, Hình Tượng & Ví Dụ Hiện Đại")

- **Ngày lập:** `2026-12-27` · **Mốc đối chiếu:** `ozvietnam/yi-chronos` (`main @ dee32013`, sau PR `#145`)
- **Đơn vị thẩm định:** La Hán Công Nghệ (`ozvietnam/oz-deep-research`) · **Nguyên tắc bàn giao:** *Kit-Only* (chỉ bàn giao tài liệu kiến trúc và bộ kiểm mẫu độc lập, không sửa mã Python/Vue của kho đích).
- **Liên kết gốc:** `ADR-0004`, `ADR-0005`, `ADR-0011`, `ADR-0017`, `ADR-0036`, `ADR-0044`, `ADR-0045` & `Iron Rules #1–#9`.

---

## 1. Số Đo Thực Tế Trên Kho `yi-chronos` (`27/12/2026`)

| Hạng mục | Số đo thực tế | Nút thắt gốc |
|---|---|---|
| Tổng số ý tri thức (`atomic_questions`) | **`72.364`** ý (`atom_ghim`: `61.448` nguyên văn `84,9%`, `3.894` gần đúng, `3.146` diễn giải, `2.016` mất neo, `1.808` không thấy, `52` rỗng) | Đã ghim nguồn tốt (GĐ 1 `ADR-0004`), nhưng tầng diễn giải phía sau gần như trống |
| Bảng chú giải (`atom_commentaries`) | **`7.712 / 72.364`** (`10,66%`) | Chưa có cột tách quy luật trung gian (`MechanismIR`) và chưa duyệt (`founder_verified = 1`: **`0 / 7.712`**) |
| ↳ Giải nghĩa từ Hán-Việt cổ (`han_viet_explain`) | **`1.577 / 72.364`** (`2,18%`) | Thiếu bước neo tự động vào `data/tu_dien_co_nguon/` |
| ↳ Đúc kết quy luật/nguyên lý (`nguyen_ly`) | **`883 / 72.364`** (`1,22%`) | Không có biểu diễn quy luật trung gian có kiểu cứng |
| ↳ Diễn giải lời thường (`viet_thuan`) | **`7.711 / 72.364`** (`10,66%`) | Viết lại 1-bước, dễ trôi nghĩa (`ADR-0017`: `8/26` câu sai) |
| ↳ Hình tượng & bối cảnh ví dụ (`vi_du_doi_song`) | **`365 / 72.364`** (`0,50%`) | Thiếu miền bối cảnh hiện đại hóa và cổng kiểm chống sót vỏ phong kiến |
| Thư viện sách (`works` vs `doc_gg`) | **`16`** tác phẩm trong SQLite vs **`114`** cuốn (`34.142` trang, `58,1M` ký tự) đã trích lớp chữ | **Hai rủi ro bản quyền P0**: `PyMuPDF` (`AGPL-3.0`) & `works.work_id=18` (`tu_vi_tianji`, `CC-BY-NC`) |
| Tìm kiếm chữ Hán trên `FTS5` | `chunks_v2`: **`0/150`**, `tabular_verses`: **`0/15`**, `passages`: `144/407` | Bộ tách từ `unicode61` coi chuỗi chữ Hán liền nhau là 1 từ (GĐ 2 `ADR-0004` chưa đóng) |
| Đồ thị `atom_relations` | `107.030` cạnh (`104.584` có lý do) | Mới lan 1 bước, chưa dùng `Personalized PageRank` (`HippoRAG 2`) |
| Vận hành SQLite & môi trường Python | `data/yi_wiki/` lưu trần `7` tệp `.bak` (~`4,4 GB`), `4` `.venv*` | Thiếu sao lưu dòng WAL (`Litestream`) và gom gói (`uv`) |
| Giao diện (`client/webapp`, Vue 3.5 + Vite 7) | `App.vue` (`1.083`L), `BatTuPanel.vue` (`3.873`L), `ChieuDomKinhPanel.vue` (`3.816`L) | Thiếu `vue-router` / `pinia` / cuộn ảo và thẻ đọc "Thấu kính Cổ–Kim 4 tầng" |
| Độ phình ngữ cảnh nóng | `CLAUDE.md` (`72,6 KB`), `activeContext.md` (`78,0 KB` / `630`L), `roadmap.md` (`37,7 KB` / `264`L), `api/main.py` (`8.340`L) | Cần dời lịch sử sang `docs/lich-su/` và tách `APIRouter` theo môn |

> **Cảnh báo bản quyền P0 (Xử lý trước khi mở rộng thương mại thu xu):**
> 1. `engine/yi_publishing/layout_detector_pymupdf.py` đang phụ thuộc `PyMuPDF` (**`AGPL-3.0`**) và pipeline cũ gọi `MinerU` (`NOASSERTION`/gốc AGPL). Cần chuyển sang `pypdfium2` + `Docling` (`MIT`) + `PaddleOCR` (`Apache-2.0`).
> 2. Trong `wiki.sqlite3`, `works.work_id = 18` (`tu_vi_tianji`, `1.848` trích đoạn) mang giấy phép **`CC-BY-NC` (phi thương mại)**, nhưng bảng `works` chưa có cột `license_spdx` / `commercial_allowed` để chặn cứng nguồn phi thương mại khỏi bài thu xu (`10 xu` / `99 xu`).

---

## 2. Chấm Điểm Công Nghệ & Cơ Sở Khoa Học Đã Kiểm Chứng (`27/12/2026`)

| Ứng viên | Vai trò nâng cấp | Giấy phép | Sao | Cập nhật gần nhất | Điểm |
|---|---|---|---:|---:|---:|
| [typst/typst](https://github.com/typst/typst) | Chế bản PDF song ngữ Hán–Việt + Ruby + SVG thay `Pandoc+WeasyPrint` | `Apache-2.0` | `58.107` | `1` ngày | **95** |
| [astral-sh/uv](https://github.com/astral-sh/uv) | Gom sạch `4` `.venv*` & khóa chặt Python `3.12`/`3.14` | `Apache-2.0` | `93.929` | `3` ngày | **95** |
| [docling-project/docling](https://github.com/docling-project/docling) | Bóc bố cục `Bookflow v3.1` (bảng/hình/khung chữ) sạch bản quyền | `MIT` | `72.489` | `0` ngày | **94** |
| [PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) | Nhận dạng chữ Hán–Việt & bảng biểu thay `MinerU` | `Apache-2.0` | `95.046` | `24` ngày | **93** |
| [BoundaryML/baml](https://github.com/BoundaryML/baml) | Ép cấu trúc thẻ quy luật trung gian `MechanismIR` đa nhà cung cấp | `Apache-2.0` | `9.722` | `0` ngày | **93** |
| [567-labs/instructor](https://github.com/567-labs/instructor) | Khóa lược đồ `Pydantic` + tự sửa khi thiếu trường (thay thế song song `baml`) | `MIT` | `14.227` | `5` ngày | **92** |
| [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | Chấm hồi quy tự động dây chuyền 4 tầng trên bộ mẫu vàng | `MIT` | `28.920` | `0` ngày | **92** |
| [stanfordnlp/dspy](https://github.com/stanfordnlp/dspy) | Tối ưu có kiểm định từng bước dịch/chú giải cổ văn | `MIT` | `39.694` | `1` ngày | **91** |
| [vuejs/router](https://github.com/vuejs/router) + [pinia](https://github.com/vuejs/pinia) | Đường dẫn sâu (`/tu-vi/...`, `/thu-vien/...`) & tách `App.vue` | `MIT` | `4.726` / `14.796` | `1–2` ngày | **91** |
| [TanStack/virtual](https://github.com/TanStack/virtual) | Cuộn ảo mượt cho danh sách hàng trăm câu sách & bảng điều văn | `MIT` | `7.273` | `4` ngày | **90** |
| [OSU-NLP-Group/HippoRAG](https://github.com/OSU-NLP-Group/HippoRAG) | Lan đồ thị đa bước `Personalized PageRank` trên `107.030` cạnh | `MIT` | `4.211` | `82` ngày | **90** |
| [OpenSPG/KAG](https://github.com/OpenSPG/KAG) | Suy luận kết hợp đồ thị + ràng buộc logic điều kiện | `Apache-2.0` | `9.248` | `38` ngày | **89** |
| [benbjohnson/litestream](https://github.com/benbjohnson/litestream) | Sao lưu dòng WAL liên tục cho SQLite thay `4,4 GB` file `.bak` | `Apache-2.0` | `14.878` | `1` ngày | **89** |
| [pypdfium2-team/pypdfium2](https://github.com/pypdfium2-team/pypdfium2) | Đọc PDF/render ảnh trang thay `PyMuPDF` (`AGPL-3.0`) | `Apache-2.0`/`BSD` | `891` | `1` ngày | **88** |

**Cơ sở khoa học gốc (`OpenAlex` / `DOI`):**
- Dedre Gentner (1983), *"Structure-mapping: A theoretical framework for analogy"* (`DOI: 10.1207/s15516709cog0702_3`, `7.321` trích dẫn) & Falkenhainer, Forbus, Gentner (1989), *"The structure-mapping engine"* (`DOI: 10.1016/0004-3702(89)90077-5`, `1.775` trích dẫn): ánh xạ ẩn dụ đúng phải **giữ nguyên cấu trúc quan hệ nhân–quả**, không chép bề mặt từ ngữ.
- **YARN Framework (2026)**, *"Enhancing Structural Mapping with LLM-derived Abstractions for Analogical Reasoning in Narratives"* (`DOI: 10.48550/arxiv.2603.29997`): chứng minh phải trích tầng trừu tượng cấu trúc trung gian trước khi chuyển sang bối cảnh truyện/ví dụ mới.
- *"A multi agent classical Chinese translation method based on large language models"* (*Nature Scientific Reports*, 2025, `DOI: 10.1038/s41598-025-23904-0`) & **C³Bench** (`DOI: 10.48550/arxiv.2405.17732`): chứng minh dịch/giải nghĩa cổ văn **đa chặng có neo từ điển** vượt xa nhắc lệnh 1-bước.
- Chuẩn **CTS URN & Stand-off Annotation** (*Digital Classics*): tách nguyên văn bất biến (`urn:yi:<corpus>:<work>:p<page>:<start>-<end>`) khỏi mọi lớp chú giải và ví dụ hiện đại để nhiều trường phái cùng đứng song song (`Iron Rule #3`).

**Danh sách `daBo` (Cấm dùng lại):**
- `pymupdf/PyMuPDF` (`AGPL-3.0`) · `opendatalab/MinerU` (`NOASSERTION`/gốc AGPL).
- `SCUT-DLVCLab/C3bench` & `kanripo/KR1a0001` (kho mã `NONE`, ngưng đẩy `638` và `3.572` ngày — chỉ tham khảo bài báo).
- Đưa nguồn `CC-BY-NC` (`works.work_id=18` Thiên Kỷ) vào bài luận thu phí thương mại.
- Viết lại câu sách cổ 1-bước không có `MechanismIR`, hoặc để cùng một họ mô hình tự viết tự chấm (lỗi `8/26` của `ADR-0017`).

---

## 3. Trọng Tâm Kiến Trúc: Dây Chuyền Đẳng Cấu 4 Tầng ("Sách Cổ >>> Ý Nghĩa >>> Quy Luật >>> Hiện Đại")

Vì sao `commentary_gen.py` thất bại và `ADR-0017` phải lùi về bảng thay chữ tĩnh `loi_de.py`? Vì prompt cũ ép LLM làm **4 việc khác bản chất trong 1 bước** (giải nghĩa cổ ngữ + suy nguyên lý + giữ điều kiện + bịa ví dụ) và cho **cùng 1 họ mô hình (`MiniMax`) tự chấm**, dẫn đến: lệch sắc thái (*"tài ăn nói"* → *"tài lẻu lỏn"*), lật thế `Thể–Dụng` (`ADR-0044`), và sót bối cảnh phong kiến (*thi hương, nạp thiếp, làm quan*).

```mermaid
flowchart LR
  T1["Tầng 1 · Sách Cổ Bất Biến<br/>(URN + atom_ghim + license_spdx)"] --> T2["Tầng 2 · Ý Nghĩa Cổ Ngữ<br/>(Neo data/tu_dien_co_nguon/ có số trang)"]
  T2 --> T3["Tầng 3 · Quy Luật Trung Gian<br/>(MechanismIR khóa schema qua BAML/Instructor)"]
  T3 --> T4["Tầng 4 · Ngôn Ngữ, Hình Tượng & Ví Dụ 2026<br/>(6 miền đời sống hiện đại)"]
  T4 --> G1{"Cổng Máy 0-LLM<br/>Cực tính · Thể-Dụng · Chống phán số · Chống vỏ cổ"}
  G1 -->|"Qua"| G2{"Phản Biện Khác Họ<br/>(Người viết ≠ Người chấm)"}
  G1 -->|"Trượt"| FIX["Trả lý do cụ thể & sửa tối đa 1 vòng"]
  G2 -->|"ĐẠT"| DB["Lưu Stand-Off SQLite<br/>(atom_mechanism_ir + atom_modern_exemplars)"]
  DB --> UI["Thấu Kính Cổ–Kim 4 Tầng<br/>(CoKimLensCard.vue)"]
```

### Lược đồ dữ liệu Stand-Off đề xuất (SQLite, không sửa nguyên văn `atomic_questions`)
```sql
CREATE TABLE IF NOT EXISTS atom_mechanism_ir (
  ir_id INTEGER PRIMARY KEY AUTOINCREMENT,
  atom_id INTEGER NOT NULL UNIQUE,
  urn TEXT NOT NULL,                      -- vd: urn:yi:tuvidauso:q1:p12:40-180
  glosses_json TEXT NOT NULL,             -- Tầng 2: [{term, classicalSense, lexiconPageRef}]
  condition_ast_json TEXT NOT NULL,       -- {scope: 'UNIVERSAL'|'CONDITIONAL', predicates: [...]}
  khi_vector TEXT NOT NULL,               -- HOI_TU | PHAT_TAN | XUNG_KICH | KIM_GIU | CHUYEN_HOA
  khi_mechanism TEXT NOT NULL,
  tam_mechanism TEXT NOT NULL,            -- Dạng động từ (Iron Rule #8/#9, khe Thọ -> Ái)
  polarity TEXT NOT NULL,                 -- THUAN | CAN_GIU | HAI_MAT
  the_dung_relation TEXT NOT NULL,        -- THE_SINH_DUNG | DUNG_SINH_THE | ... | NA
  archaic_artifacts_json TEXT NOT NULL,   -- Danh sách vỏ phong kiến phải thay ở Tầng 4
  writer_model TEXT NOT NULL,
  judge_model TEXT NOT NULL,
  verified_at INTEGER NOT NULL,
  FOREIGN KEY (atom_id) REFERENCES atomic_questions(atom_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS atom_modern_exemplars (
  exemplar_id INTEGER PRIMARY KEY AUTOINCREMENT,
  ir_id INTEGER NOT NULL,
  context_domain TEXT NOT NULL,           -- 1 trong 6 miền hiện đại
  modern_explanation TEXT NOT NULL,
  modern_metaphor TEXT NOT NULL,
  modern_example TEXT NOT NULL,
  self_reflection_prompt TEXT NOT NULL,
  reviewer_status TEXT NOT NULL DEFAULT 'PENDING', -- PENDING | APPROVED | REJECTED
  created_at INTEGER NOT NULL,
  FOREIGN KEY (ir_id) REFERENCES atom_mechanism_ir(ir_id) ON DELETE CASCADE
);
```

### 6 Miền Bối Cảnh Hiện Đại (Thay hẳn vỏ phong kiến)
1. `cong_viec_quan_tri` — Công sở, quản lý nhóm, áp lực KPI & giao tiếp điều phối.
2. `khoi_nghiep_tai_chinh` — Dòng tiền, phân bổ vốn, đàm phán hợp đồng & rủi ro chu kỳ.
3. `chuyen_mon_sang_tao` — Nghiên cứu sâu, thiết kế sản phẩm, công nghệ & tri thức chuyên biệt.
4. `hon_nhan_gia_dinh_hien_dai` — Chia sẻ trách nhiệm, ranh giới tài chính/cảm xúc vợ chồng & nuôi dạy con.
5. `suc_khoe_nhip_song` — Nhịp sinh học, phục hồi năng lượng, giảm quá tải thần kinh (kèm nhắc không thay y tế).
6. `hoc_tap_chuyen_nganh` — Tự học suốt đời, chuyển đổi nghề & rèn kỹ năng thích ứng AI.

### Kế hoạch chạy lô 3 đợt tiết kiệm chi phí
- **Đợt 1 (Ưu tiên cao nhất — mở khóa ngay khách hàng & `ADR-0005`):** **`168` trang Tinh Hoa** + **`~2.422` câu sách thật đang tới bài luận**. Viết bằng mô hình giá rẻ / GPU nội bộ, chấm chéo bằng **họ mô hình khác hẳn** (`Người viết ≠ Người chấm`), chạy qua `promptfoo` với bộ 26 ca bẫy `ADR-0017` + 10 ca `Thể–Dụng` `ADR-0044`.
- **Đợt 2 (Tích sản nền):** `~69.942` ý còn lại chạy slot đêm trên trạm GPU nội bộ theo chuẩn không tốn phí biên.
- **Đợt 3 (Mạng lưới đa môn):** Tạo vector `bge-m3` + đồ thị `HippoRAG` cho các thẻ `MechanismIR` đã duyệt để đối chiếu đẳng cấu xuyên trường phái (Tử Vi ⇄ Bát Tự ⇄ Mai Hoa ⇄ Kinh Dịch).

---

## 4. Lộ Trình Nâng Cấp 4 Trụ Cột Còn Lại

### A. Thư viện & Xuất bản sách (`Bookflow v3.1`)
1. Thêm cột `license_spdx TEXT`, `commercial_allowed INTEGER DEFAULT 0` vào bảng `works`; mặc định `commercial_allowed = 0` với `tu_vi_tianji` (`CC-BY-NC`) để chặn ở cửa `bien_tap.py` và `la_cho_sage.py`.
2. Đổi `layout_detector_pymupdf.py` sang `pypdfium2` + `Docling` (`MIT`) + `PaddleOCR` (`Apache-2.0`); gỡ phụ thuộc `PyMuPDF` (`AGPL-3.0`).
3. Hợp nhất dần các script `q1..q4_book_compile.py`, `mai_hoa_book_compile.py` về **1 khuôn `Typst` (`Apache-2.0`)** song ngữ Hán–Việt (hỗ trợ chú âm Ruby, hình vẽ SVG vector sắc nét, hết hẳn lỗi 616 ảnh PNG emoji rác).

### B. Data, Tìm kiếm chữ Hán & Đồ thị tri thức
1. **Đóng dứt điểm GĐ 2 `ADR-0004` (`0` thư viện C ngoài):** Dùng bộ tách từ lai `CJK Unigram + Bigram` khi ghi cột phụ tìm kiếm vào `chunks_v2_fts`, `passages_fts`, `tabular_verses_fts`, `atomic_questions_fts` (mở khóa từ `0/150` → **`150/150`**, `0/15` → **`15/15`**).
2. **Nâng cấp `engine/atomization/retriever.py`:** Thay lan 1 bước bằng **`Personalized PageRank` (`HippoRAG 2`)** trên `107.030` cạnh `atom_relations`, kết hợp lọc logic điều kiện lá số trước khi trộn RRF.
3. **Bảo vệ dữ liệu SQLite:** Triển khai `Litestream` (`Apache-2.0`) sao lưu dòng WAL liên tục sang kho lưu trữ đối tượng, rồi dọn sạch `7` bản `.bak` (`~4,4 GB`) đang nằm trần trong `data/yi_wiki/`.
4. **Hội tụ đầu nối mô hình:** Bổ sung 1 đầu nối cổng định tuyến chuẩn OpenAI trong `engine/ai/registry.py` để khi khóa Gemini/DeepSeek hết hạn vẫn có chuỗi dự phòng ổn định và gọi được mô hình khác họ khi chấm chéo.

### C. Giao diện Web (`client/webapp` — Vue 3.5 + Vite 7)
1. Cài `vue-router` + `pinia`: chuyển `App.vue` (`1.083` dòng) sang định tuyến URL sâu (`/tu-vi/...`, `/mai-hoa/...`, `/thu-vien/<slug>`), hỗ trợ chia sẻ link và SEO tự nhiên cho thư viện sách công khai.
2. Tách nhỏ các siêu component (`BatTuPanel.vue` `3.873`L, `ChieuDomKinhPanel.vue` `3.816`L, `CungPhuTheBacPhaiPanel.vue` `2.116`L) thành từng thẻ con và thêm `@tanstack/vue-virtual` cho danh sách câu sách dài.
3. Ra mắt thẻ **"Thấu Kính Cổ–Kim 4 Tầng" (`CoKimLensCard.vue`)**: mặc định mở sạch *Lời hiện đại + Hình tượng & Ví dụ 2026* + nút tự soi; bấm nhẹ mở lần lượt *Quy luật Khí & Tâm*, *Giải nghĩa từ cổ (có số trang)*, *Nguyên văn sách cổ & trường phái*.

### D. Vệ sinh kho & Ngữ cảnh nóng
1. Gom 4 thư mục `.venv*` về `uv` (`pyproject.toml` + `uv.lock`).
2. Dời phần lịch sử cũ trong `docs/activeContext.md` (`78 KB` → `<= 6 KB`), `docs/roadmap.md` (`37,7 KB` → `<= 8 KB`) sang `docs/lich-su/`; tách `CLAUDE.md` (`72,6 KB`) và `api/main.py` (`8.340` dòng) thành từng nhóm `APIRouter`.
3. Dọn dần các tệp `.png` chụp màn hình cũ ở thư mục gốc khỏi không gian làm việc.

---

## 5. Bộ Kit Tham Chiếu & Kế Hoạch Áp Dụng 30 Phút

- **Bộ kiểm mẫu tham chiếu (`0-dep` Node `22+`):** Đã giao kèm trên kho `ozvietnam/oz-deep-research` tại `src/core/yi-chronos-classical-to-modern-isomorphic-kit.mjs` cùng báo cáo gốc `reports/2026-12-27-yi-chronos-kien-truc-thu-vien-data-ui-va-4-tang-sach-co.md`.
- **Thứ tự khuyến nghị cho Tư lệnh `yi-chronos`:**
  1. *(Tuần 1 — P0 bản quyền + P0 tìm kiếm):* Thêm cột `license_spdx` / `commercial_allowed` khóa `tu_vi_tianji`; chạy chỉ mục phụ `CJK Unigram + Bigram` đóng GĐ 2 `ADR-0004`.
  2. *(Tuần 1–2 — Trọng tâm CEO giao):* Tạo 2 bảng `atom_mechanism_ir` + `atom_modern_exemplars`, dựng cổng kiểm kép `0-LLM` + `promptfoo` với 26 ca bẫy `ADR-0017` và 10 ca `Thể–Dụng` `ADR-0044`, chạy thí điểm 14 trang Tinh Hoa + 200 câu Tử Vi/Mai Hoa có chấm chéo khác họ.
  3. *(Tuần 2–3 — Giao diện & Bookflow):* Gắn `CoKimLensCard.vue` + `vue-router` cho màn hình đọc sách/lá số; thử 1 quyển mẫu bằng `Typst` + `Docling` (gỡ `PyMuPDF`).
  4. *(Tuần 4 — Hạ tầng):* `uv` + `Litestream` + rút gọn `activeContext.md` / `roadmap.md`.
