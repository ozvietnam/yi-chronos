# Kiến trúc Thư viện Wiki Khoa học & 6 Tầng Giải Mã Tư Duy Cổ Nhân (`yi-chronos`)

> **Ngày:** 2026-12-28 · **Từ:** La Hán Công Nghệ (`oz-deep-research`) · **Phạm vi:** Tài liệu thiết kế `PUBLIC-SAFE` (100% trích dẫn cổ tịch `PUBLIC-DOMAIN`, không chứa dữ liệu cá nhân, khóa bí mật hay nguồn `CC-BY-NC`/`ZONE_B`).
> **Cơ sở:** Kiểm toán trực tiếp trên `origin/main @ f5017b449`, các kho SQLite hiện hành (`wiki.sqlite3`, `lexicon.sqlite3`, `knowledge_graph.sqlite3`), và thẩm định chuẩn công nghệ 3 lớp (`SPDX` + `robots.txt` + độ sống kho).

---

## 1. Vì sao thư viện hiện tại chưa trở thành Wiki khoa học thực thụ?

Hiện trạng `yi-chronos` có **"Ngũ Phân Kho"** (5 kho dữ liệu tách rời):

| Kho | Thực trạng đo ngày 2026-12-28 | Hạn chế đối với nghiên cứu khoa học |
|---|---|---|
| 1. Kệ sách xuất bản (`data/yi_publishing/`, `BanDocSach5Lop.vue`) | `47` sách trong `books.json`, `114` cuốn `doc_gg/` (`PR #150/#159`) | Đọc theo từng trang quét rời, chưa kết tinh thành chuyên khảo khái niệm |
| 2. Kho hỏi-đáp (`data/yi_wiki/wiki.sqlite3`, 632 MB) | `72.364` `atomic_questions`, `5.799` `chunks_v2`, `3.521` `concept_index`, `37` `authors` | Chỉ **`3/37`** tác giả có `foundational_axioms`, **`6/37`** có `hermeneutic_style` (Chu Hy, Trình Di, Trình Hạo đều trống `[]`); **`1.853/3.521` (`52,6%`)** `concept_index` thiếu chữ Hán gốc; `WikiPopup.vue` chỉ hiện hộp nổi 480px vài dòng |
| 3. Từ điển vũ trụ luận (`data/yi_lexicon/lexicon.sqlite3`, 438 KB) | `195` `concepts`, `351` `mappings`, `20` `contextual_meanings` + `453` mục 4 cột `W00..W04` (`PR #156/#158`) | Tách rời `wiki.sqlite3.concept_index`; mới dừng ở ngăn kéo tra từ (`TuDien4CotDrawer.vue`) |
| 4. Đồ thị tri thức (`data/knowledge_graph/knowledge_graph.sqlite3`, 151 KB) | `2` run, `41` nút, `12` cạnh, **`0` `kg_spacetime`**, **`0` `kg_reading_cards`** | Đúng hướng khoa học (`counter_evidence_json`, `kg_hyperedges`) nhưng chưa vận hành |
| 5. Nhật ký đọc sâu thủ công (`docs/design/NGUYEN-LY-GOC-vong-1..8.md`) | `6` gốc + `1` tiên đề, 12 quẻ tiêu tức `r = 0,99` sớm 1 tháng, `4` biên tự dừng | Tri thức sắc bén nhất nhưng nằm trong tệp `.md`, chưa chảy vào DB Wiki |

### 6 căn bệnh hiểu nông của thợ cũ (bằng chứng đo thật)

1. **Máy chém cắt vụn ngữ cảnh (`COLOPHON_OR_NOISE_ATOM`):** `91,4%` lượt `extraction_runs` do mô hình cục bộ/rẻ (`qwen3-30b-a3b` `8.718` lượt, `MiniMax-M2` `2.338`, `qwen3-coder-30b` `1.724`) băm cả dòng bìa/tên người khắc in thành câu hỏi giả (ví dụ `atom_id=9573..9577` trong `tu-vi-dau-so-toan-thu-zh`).
2. **Trống rỗng nguyên lý & nhại chữ (`PARROT_TRANSLITERATION_BLOAT`):** **`64.652/72.364` ý (`89,34%`) không có chú giải**; toàn kho chỉ có **`883` ý (`1,22%`)** có `nguyen_ly > 10` ký tự và **`172` ý (`0,24%`)** có `cross_school_notes`. Hai lô `qwen3-instruct-tuong-te-v1` (`1.255`) và `legacy-q1q3-ingest` (`980`) có `0%` `han_viet_explain` & `0%` `nguyen_ly`; ở `atom_id=9578..9580` (*Thái Vi Phú*), ô `vi_du_doi_song` chép lặp nguyên văn `viet_thuan`.
3. **Mù 5 thủ pháp nén chữ cổ văn (`UNDECODED_CLASSICAL_COMPRESSION`):** `commentary_gen.py` ép `100-400` ký tự cho "user thường", bỏ sót **Tỉnh lược (`TINH_LUOC`)**, **Hỗ văn kiến nghĩa (`HO_VAN`)**, **Đối ngẫu cực biên (`DOI_NGAU_BIEN_PHAP`)**, **Tá tượng ngôn lý (`TA_TUONG_NGON_LY`)**, và **Khảo dị cú đậu/cổ nghĩa (`CU_DAU_DA_NGHIA` — ví dụ `处 | 理性` vs `处理 | 性` trong `ADR-0006`)**.
4. **Phi lịch sử & mất tiên đề (`MISSING_HISTORICAL_EPISTEMIC_FRAME`):** Prompt chú giải chỉ nạp `2.500` ký tự đoạn lẻ, không truyền triều đại (`era`), hệ tiên đề tác giả (`authorAxioms`), hệ tọa độ (`coordinateFrame`) hay đối tượng đang phản biện (`polemicalTarget`).
5. **Thiếu điều kiện đảo chiều & biên tự dừng (`MISSING_REVERSAL_OR_STOP_BOUNDARY`):** Chỉ ghi chiều thuận, bỏ qua khi nào quy luật đảo chiều (`冬日希火，夏日喜冰`) và biên tự dừng `妄知` (*Hoàng Cực* tr.110, 295).
6. **Không có ngôn ngữ hình tượng hóa (`MISSING_IMAGE_SCHEMA_SPEC`):** Tư duy cổ nhân dựa trên *Tượng — Đồ — Thư*, nhưng dữ liệu chú giải hoàn toàn phẳng chữ, thiếu đặc tả lực đồ/sóng pha để vẽ sơ đồ trực quan.

---

## 2. Chuẩn công nghệ & học thuật quốc tế (đã kiểm `SPDX` & `robots.txt`)

- **Chọn dùng (`MIT` / `Apache-2.0` / `ISC`):**
  - `scaife-viewer/scaife-viewer` (`MIT`, cập nhật 4 ngày) — mẫu định danh **`CTS URN`** (`urn:cts:yi:<mon>.<sach>.<ban>:<passage>`) & đọc đối chiếu dị bản/chú sớ (`Critical Apparatus`).
  - `DiscourseGraphs/discourse-graph` (`Apache-2.0`, cập nhật 0 ngày) — chuẩn nút diễn ngôn khoa học `Question -> Claim -> Evidence -> Context -> Counter/Reversal`.
  - `cytoscape/cytoscape.js` (`MIT`, `11.349★`) — hiển thị đồ thị khái niệm & mạng tranh luận liên phái tương tác.
  - `CloudCannon/pagefind` (`MIT`, `5.653★`) — chỉ mục tìm kiếm tĩnh siêu tốc cho chuyên khảo Wiki xuất bản.
  - `typst/typst` (`Apache-2.0`, `58.127★`) — chế bản sách chuyên khảo song ngữ kèm sơ đồ vector `SVG`.
  - **Thử nghiệm tiếp:** `OSU-NLP-Group/HippoRAG` (`MIT`), `stanfordnlp/dspy` (`MIT`), `markmap/markmap` (`MIT`), `d3/d3-force` (`ISC`).
- **Loại / Cấm:**
  - `Capitains/MyCapytain` (`MPL-2.0`, ngưng cập nhật `1.405` ngày).
  - `kieler/elkjs` (GitHub trả `NOASSERTION` — chưa khóa sạch giấy phép).
  - `ctext.org` & `plato.stanford.edu` (`robots.txt: DISALLOW_ROOT` — **tuyệt đối cấm cào tự động**, chỉ tham khảo phương pháp học thuật).

---

## 3. Kiến trúc "Viện Nghiên Cứu Cổ Học Số" (6 tầng giải mã)

```mermaid
flowchart LR
  S["Sách cổ gốc<br/>PUBLIC-DOMAIN"] --> T1["Tầng 1: Khảo chứng<br/>CTS URN + Cú đậu + 4 cột"]
  T1 --> T2["Tầng 2: Bối cảnh<br/>Triều đại + Tiên đề + Đối tượng phản biện"]
  T2 --> T3["Tầng 3: Cách nói<br/>5 thủ pháp nén chữ (Tỉnh lược/Hỗ văn/Tá tượng...)"]
  T3 --> T4["Tầng 4: Cách nghĩ<br/>Cơ chế nhân quả + Đảo chiều + Biên tự dừng"]
  T4 --> T5["Tầng 5: Hình tượng hóa<br/>6 Sơ đồ Image-Schema SVG 0-LLM"]
  T5 --> T6["Tầng 6: Wiki khoa học<br/>Discourse Graph + Liên phái + Bằng chứng ghim"]
  T6 --> G{"Cổng kiểm toán 0-LLM<br/>& Khác họ mô hình chấm"}
```

### 6 Sơ đồ Hình tượng Chuẩn (`Image Schemas` — vẽ SVG thông số hóa `0-LLM`, bảng màu Sơn Mài & Giấy Dó)
1. `FORCE_VECTOR_FIELD` — Lực đồ Sinh-Khắc-Chế-Hóa & Tam Phương Tứ Chính.
2. `PHASE_WAVE_12` — Sóng chu kỳ Tiêu Trưởng (tích nén -> chạm ngưỡng -> bật phát -> điều tiết).
3. `CONTAINER_BOUNDARY` — Ranh giới Nội-Ngoại / Thể-Dụng.
4. `BALANCE_FULCRUM` — Đòn bẩy Trung Hòa (ví dụ *Đông Hỏa Hạ Băng*).
5. `ROOT_BRANCH_FLOW` — Mạch Gốc-Ngọn (ví dụ *Thông Căn — Thấu Can*).
6. `OBSERVER_MIRROR` — Gương Trống Nước Yên (*Dĩ Vật Quan Vật*).

---

## 4. Lược đồ SQLite nâng cấp hợp nhất 5 kho (chạy song song bảng cũ, không phá API hiện tại)

```sql
-- 1. Bài chuyên khảo Wiki khoa học (hợp nhất concept_index, lexicon, nhật ký đọc sâu)
CREATE TABLE IF NOT EXISTS wiki_monographs (
  monograph_id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL UNIQUE,
  kind TEXT NOT NULL CHECK (kind IN (
    'CONCEPT_MONOGRAPH', 'PRINCIPLE_AXIOM', 'CLASSICAL_PASSAGE_EXEGESIS',
    'CROSS_SCHOOL_CONTROVERSY', 'AUTHOR_EPISTEMOLOGY'
  )),
  title_vi TEXT NOT NULL,
  canonical_zh TEXT NOT NULL,
  era TEXT NOT NULL,
  origin_school TEXT NOT NULL,
  polemical_target TEXT,
  epistemic_stop_boundary TEXT NOT NULL,
  etymology_4col_ids_json TEXT NOT NULL DEFAULT '[]',
  source_license_spdx TEXT NOT NULL DEFAULT 'PUBLIC-DOMAIN',
  comprehension_score INTEGER NOT NULL DEFAULT 0,
  writer_model TEXT,
  reviewer_model TEXT,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'reviewed', 'published')),
  updated_at INTEGER NOT NULL
);

-- 2. Lớp khảo chứng văn bản & cú đậu theo định danh CTS URN bất biến
CREATE TABLE IF NOT EXISTS passage_apparatus (
  apparatus_id INTEGER PRIMARY KEY AUTOINCREMENT,
  cts_urn TEXT NOT NULL UNIQUE,
  book_corpus_id TEXT NOT NULL,
  classical_zh TEXT NOT NULL,
  han_viet_reading TEXT,
  plain_translation_vi TEXT NOT NULL,
  punctuation_variants_json TEXT NOT NULL DEFAULT '[]',
  rhetorical_devices_json TEXT NOT NULL DEFAULT '[]',
  implicit_premises_json TEXT NOT NULL DEFAULT '[]',
  unpacked_proposition_vi TEXT NOT NULL,
  exact_span_verified INTEGER NOT NULL DEFAULT 0,
  legacy_atom_id INTEGER,
  updated_at INTEGER NOT NULL
);

-- 3. Mệnh đề diễn ngôn khoa học (Question -> Claim -> Evidence -> Counter/Reversal)
CREATE TABLE IF NOT EXISTS discourse_claims (
  claim_id TEXT PRIMARY KEY,
  monograph_id INTEGER NOT NULL REFERENCES wiki_monographs(monograph_id),
  node_type TEXT NOT NULL CHECK (node_type IN ('QUESTION', 'CLAIM', 'EVIDENCE', 'REVERSAL', 'BOUNDARY')),
  statement_vi TEXT NOT NULL,
  cts_urn TEXT,
  quote_zh TEXT,
  exact_span_verified INTEGER NOT NULL DEFAULT 0,
  confidence REAL NOT NULL DEFAULT 0.0,
  school TEXT NOT NULL
);

-- 4. Cạnh quan hệ diễn ngôn định kiểu
CREATE TABLE IF NOT EXISTS discourse_edges (
  edge_id INTEGER PRIMARY KEY AUTOINCREMENT,
  from_claim_id TEXT NOT NULL REFERENCES discourse_claims(claim_id),
  to_claim_id TEXT NOT NULL REFERENCES discourse_claims(claim_id),
  relation TEXT NOT NULL CHECK (relation IN (
    'SUPPORTS', 'QUALIFIES', 'OPPOSES', 'REVERSES_UNDER',
    'DERIVED_FROM_AXIOM', 'ISOMORPHIC_WITH'
  )),
  rationale_vi TEXT,
  UNIQUE(from_claim_id, to_claim_id, relation)
);

-- 5. Đặc tả Sơ đồ Hình tượng hóa (biên dịch SVG thông số hóa 0-LLM)
CREATE TABLE IF NOT EXISTS image_schemas (
  schema_id INTEGER PRIMARY KEY AUTOINCREMENT,
  monograph_id INTEGER NOT NULL REFERENCES wiki_monographs(monograph_id),
  schema_type TEXT NOT NULL CHECK (schema_type IN (
    'FORCE_VECTOR_FIELD', 'PHASE_WAVE_12', 'CONTAINER_BOUNDARY',
    'BALANCE_FULCRUM', 'ROOT_BRANCH_FLOW', 'OBSERVER_MIRROR'
  )),
  title_vi TEXT NOT NULL,
  source_image_vi TEXT NOT NULL,
  nodes_json TEXT NOT NULL,
  vectors_json TEXT NOT NULL,
  structural_mappings_json TEXT NOT NULL,
  rendered_svg TEXT,
  updated_at INTEGER NOT NULL
);
```

---

## 5. Hợp đồng API & giao diện Chuyên khảo Wiki (thay thế `WikiPopup.vue` 480px)

- `GET /api/wiki/monographs/{slug}` — trả đủ: `monograph` + `apparatus[]` (kèm `cts_urn`, bóc 5 thủ pháp nén chữ) + `claims[]` + `edges[]` + `imageSchema` (có sẵn `rendered_svg` an toàn XSS) + `etymology4Col[]` (nối kho `W00..W04`).
- `GET /api/wiki/graph/{slug}?depth=2` — trả nút/cạnh `Discourse Graph` để `cytoscape.js` hiển thị mạng lưới tranh luận liên phái.
- Giao diện người đọc (`WikiMonographPage.vue`, giữ bảng màu Sơn Mài & Giấy Dó Cổ Thư, `0%` màu tím AI):
  1. **Mở đầu 15 giây:** Định nghĩa tường minh + Sơ đồ Hình tượng SVG sống.
  2. **Tab Nguyên văn & Cách nói:** Đối chiếu `CTS URN`, `cú đậu`, thủ pháp nén chữ (`Tỉnh lược`, `Hỗ văn`, `Đối ngẫu`, `Tá tượng`), và vế ẩn được khôi phục.
  3. **Tab Bối cảnh & Cách nghĩ:** Triều đại, hệ tiên đề tác giả, đối tượng phản biện, điều kiện đảo chiều và biên tự dừng `妄知`.
  4. **Tab Liên phái & Bằng chứng:** Bảng *Đồng thuận vs Khác biệt* liên phái, mọi mệnh đề đều bấm mở được câu trích nguyên văn đã ghim.

---

## 6. Quy trình "Tam Chuyên Gia Độc Lập" (chống ảo giác & chống hiểu nông)

| Vai | Công cụ đề xuất | Trách nhiệm bắt buộc |
|---|---|---|
| **1. Khảo chứng gia** | Sổ nguồn NotebookLM (`16/16` sổ sống) + `doc_gg/` | Chốt `CTS URN`, dị bản `cú đậu`, cổ nghĩa 4 cột, `era`, `authorAxioms`, `polemicalTarget` |
| **2. Cơ chế & Hình tượng gia** | Mô hình suy luận mạnh / GPU nội bộ tách bước | Giải nén 5 thủ pháp cổ văn, dựng `causalSteps`, `reversalConditions`, `epistemicStopBoundary`, đặc tả `imageSchema` |
| **3. Giám định viên + Cổng máy** | Mô hình **khác họ** với người viết + `auditComprehensionDepth` (`0-LLM`) | Bắt 6 bệnh thợ cũ, kiểm `writerFamily != reviewerFamily`, khóa `CC-BY-NC`/`ZONE_B` và luật chống phán vận (`Iron #4/#6/#8/#9`) |

---

## 7. Ba mẫu giải mã 6 tầng đối chứng (`PUBLIC-DOMAIN`)

1. ***Tử Vi Đẩu Số Toàn Thư — Thái Vi Phú*** (`urn:cts:yi:tu_vi.toan_thu.ming_kanben:1.thai_vi_phu.4`):
   - *Nguyên văn:* `星分佈一十二垣，數定乎三十六位，入廟為奇，失數為虛`.
   - *Thợ cũ (`atom_id=9580`)*: `vi_du_doi_song` chép lặp `viet_thuan`, không bóc hỗ văn, không điều kiện đảo chiều, không hình tượng -> **< 25/100 điểm (6 lỗi)**.
   - *6 Tầng mới:* Bóc `HO_VAN` + `TINH_LUOC` + `DOI_NGAU_BIEN_PHAP`, khôi phục mạng `12 cung × 3 trục = 36 vị thế`, điều kiện đảo chiều (cứu giải/Tuần Triệt), sơ đồ `FORCE_VECTOR_FIELD` -> **>= 95/100 điểm**.
2. ***Chu Dịch — Quẻ Dự (Đại Tượng)*** (`urn:cts:yi:chu_dich.thap_duc.khong_dinh_thiet:16.dai_tuong.1`):
   - *Nguyên văn:* `象曰：雷出地奮，豫；先王以作樂崇德`.
   - *6 Tầng mới:* Bóc `TA_TUONG_NGON_LY` + `TINH_LUOC`, sơ đồ `PHASE_WAVE_12` (tích nén trong đất -> chạm ngưỡng -> sấm bật phát -> âm nhạc định nhịp kỷ luật), đảo chiều hào Thượng Lục (*Minh Dự*).
3. ***Hoàng Cực Kinh Thế — Quan Vật Nội Thiên*** (`urn:cts:yi:hoang_cuc.quan_vat.noi_thien:12.291`):
   - *Nguyên văn:* `不以我觀物者，以物觀物之謂也；如冬日希火，夏日喜冰`.
   - *6 Tầng mới:* Bóc `DOI_NGAU_BIEN_PHAP` + `TA_TUONG_NGON_LY` + `CU_DAU_DA_NGHIA`, sơ đồ `BALANCE_FULCRUM` (*Đông Hỏa — Hạ Băng*), biên tự dừng `妄知`.

---

## 8. Lộ trình 4 pha thi công an toàn
1. **Pha 1 (Tuần 1 — 0-LLM):** Thêm 5 bảng SQLite song song bảng cũ, gắn cổng pháp y chặn rác bìa sách & bản nhại chữ.
2. **Pha 2 (Tuần 2):** Bổ sung `foundational_axioms`/`hermeneutic_style` cho `34/37` tác giả còn trống; chuyển `6` gốc + `1` tiên đề + `4` biên tự dừng từ `docs/design/` vào `wiki_monographs`.
3. **Pha 3 (Tuần 3–4):** Giải mã 6 tầng theo lô `PUBLIC-DOMAIN` có chấm chéo khác họ mô hình (giữ khóa `CC-BY-NC`/`ZONE_B`).
4. **Pha 4 (Tuần 5+):** Mở `WikiMonographPage.vue` kèm SVG hình tượng hóa, `cytoscape.js` và `pagefind`.
