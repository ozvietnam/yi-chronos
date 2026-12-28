# Kiến trúc Thư viện Wiki Khoa học v2.0: Tháp Đồng Nguyên 12 Tầng (11 Trường Phái) & Đường Ống Thay Lõi Sống (`yi-chronos`)

> **Ngày:** 2026-12-28 · **Từ:** La Hán Công Nghệ (`oz-deep-research`) · **Phạm vi:** Tài liệu thiết kế `PUBLIC-SAFE` (100% cổ tịch `PUBLIC-DOMAIN`, không chứa dữ liệu cá nhân, khóa bí mật hay nguồn hạn chế thương mại).
> **Cơ sở:** Kiểm toán trực tiếp trên `origin/main @ f5017b449`, 3 DB SQLite (`wiki.sqlite3`, `lexicon.sqlite3`, `knowledge_graph.sqlite3`), `engine/ai/expert_context.py`, `engine/luc_hao/jingfang.py`, `docs/design/NGUYEN-LY-GOC-vong-1..8.md`, và bộ kiểm chứng `oz-deep-research#144` (`449/449` test pass).

---

## 1. Vì sao phải nâng từ 6 tầng lên **Tháp Đồng Nguyên 12 Tầng**?

Bản thiết kế 6 tầng đầu tiên đã giải đúng bài toán **đọc sâu 1 câu cổ văn** (khảo chứng → bối cảnh → cách nói → cách nghĩ → hình tượng hóa → Wiki khoa học), nhưng còn thiếu **2 trục sống còn**:
1. **Liên hệ gốc giữa 11 trường phái (`Nhất Bản Vạn Thù` 一本萬殊):** Các trường phái không phải 11 hòn đảo rời nhau. Nếu không có tầng Gốc Đồng Nguyên & Phép Chiếu Tọa Độ, mỗi cuốn sách vẫn là một tệp Python viết tay riêng lẻ (`toan_thu_q1.py`, `toan_thu_q2.py`, `trung_chau_q1.py`, `mai_hoa_sach.py`).
2. **Đường ống thay lõi sống ("Xây tới đâu luận giải tốt lên tới đó"):** Hiện tại trong `engine/ai/expert_context.py`, chỉ có **`4` agent** (`tu_vi`, `chieu_dom`, `hoang_cuc`, `thiet_ban`) được nối kho; **`6` môn (`bat_tu`, `mai_hoa`, `luc_hao`, `ky_mon`, `ha_lac`, `lien_hoa`) đang tắt 100%** vì FTS5 phẳng sợ trộn câu Tử Vi sang quẻ Mai Hoa.

---

## 2. Cây Phả Hệ Đồng Nguyên & Bảng Đồng Cấu 11 Trường Phái

### Phả hệ lịch sử từ Thiên văn/Toán học → 11 môn
```mermaid
flowchart TD
  R["Gốc Đo/Tính Được (TIER_A)<br/>Chu kỳ DE440s · Nhị phân Z_2^6 · Ngũ hành Z_5 · Đối xứng D_12 · BCNN(10,12)=60"] --> H["Tiên Tần: Chu Dịch<br/>(64 quẻ · Lập tượng dĩ tận ý)"]
  H --> JF["Tây Hán: Kinh Phòng<br/>(Bát Cung & Nạp Giáp hàn cứng Quẻ ↔ Can Chi ↔ Lục Thân)"]
  JF --> SY["Bắc Tống: Thiệu Ung & Trần Đoàn<br/>(Tiên Thiên 64 quẻ · Hoàng Cực · Mai Hoa · Nền Tử Vi)"]
  SY --> MT["Minh – Thanh<br/>(Toàn Thư · Tam Mệnh Thông Hội · Trích Thiên Tủy · Tăng San Bốc Dịch)"]
  MT --> ML["Mệnh lý (Functor thuận tại mốc sinh t0)<br/>Bát Tự · Tử Vi · Hà Lạc · Thiết Bản"]
  MT --> CS["Chiêm sự (Functor tại lúc động tq + Ngoại ứng)<br/>Chu Dịch · Mai Hoa · Lục Hào · Kỳ Môn"]
  MT --> KG["Không gian & Sinh học<br/>Phong Thủy · Đông Y Vận Khí · Hoàng Cực"]
```

### Bảng đồng cấu 5 Quan Hệ Gốc xuyên 11 trường phái (vẫn cô lập bảng tra từng phái theo `Iron Rule #3`)

| Trường phái | Hệ tọa độ chiếu | `DONG_DANG` | `SINH_TA` | `TA_SINH` | `KHAC_TA` | `TA_KHAC` |
|---|---|---|---|---|---|---|
| **Chu Dịch** | 64 quẻ × 6 hào | Tỷ hòa hào vị | Tương ứng thừa | Phát tiết hành | Trở lực nghịch vị | Chế ngự hiểm |
| **Mai Hoa** | 2 quái Thể–Dụng + Ngoại ứng | Tỷ hòa | Dụng sinh Thể | Thể sinh Dụng | Dụng khắc Thể | Thể khắc Dụng |
| **Lục Hào** | 6 hào Nạp Giáp quanh Thế–Ứng | Huynh Đệ | Phụ Mẫu | Tử Tôn | Quan Quỷ | Thê Tài |
| **Hoàng Cực** | Tiên Thiên 64 quẻ × Nguyên-Hội-Vận-Thế | Đồng khí | Thuận trưởng | Dẫn xuất | Tiêu giảm | Điều tiết |
| **Hà Lạc** | Quẻ Can Chi sinh & Nguyên Đường | Bình hòa hào | Được trợ khí | Phát lộ tài năng | Thử thách rèn lực | Quản trị hoàn cảnh |
| **Thiết Bản** | Khảo khắc & điều văn bản in gốc | Ứng nhịp bình | Trợ duyên | Xuất lực | Cảnh tỉnh biến | Chủ động hóa |
| **Bát Tự (Tử Bình)** | 4 trụ quanh Nhật Chủ × Âm/Dương | Tỷ Kiên / Kiếp Tài | Chính / Thiên Ấn | Thực / Thương | Chính Quan / Thất Sát | Chính / Thiên Tài |
| **Tử Vi Đẩu Số** | 2 vòng cứng 144 khuôn × 12 cung × Tứ Hóa | Đồng khí/Miếu vượng | Tam hợp sinh/Lộc-Khoa | Phát dụng/Quyền | Xung chiếu sát/Kỵ | Đế/Tướng/Ấn chế hóa |
| **Kỳ Môn** | 9 cung Lạc Thư Hậu Thiên theo khắc | Tỷ hòa cung–môn | Môn/Cung sinh | Sinh xuất hao khí | Bức khắc/Bế tắc | Chế phục nắm thế |
| **Phong Thủy** | Loan đầu + Lý khí phương vị | Vượng khí đồng cung | Sinh khí bồi đắp | Thoát khí cần tụ | Sát khí xung trực | Chế sát dẫn dòng |
| **Đông Y Vận Khí** | Ngũ vận Lục khí × 5 Tạng / 6 Phủ | Tạng phủ bình hòa | Mẫu sinh tử | Tử đạo mẫu | Tương thừa/vũ | Tương khắc giữ ngưỡng |

> **Ranh giới khoa học (`AXIOM_ISOMORPHISM`, `TIER_D`):** Mọi trường phái đều chung Tiên đề *Functor đồng dạng* — bảo toàn **cấu trúc tương ứng**, **không** chứng minh nhân quả định mệnh (*Mệnh là động từ*).

---

## 3. Hiện trạng pháp y ("Ngũ Phân Kho" & 6 bệnh hiểu nông của thợ cũ)

- **5 kho rời rạc:** Kệ sách `yi_publishing` (`47` sách, `114` `doc_gg/`), kho hỏi-đáp `wiki.sqlite3` (`72.364` ý, `3/37` tác giả có tiên đề, `52,6%` `concept_index` thiếu Hán tự), từ điển `lexicon.sqlite3` (`195` concept + `453` mục 4 cột `W00..W04`), đồ thị bỏ dở `knowledge_graph.sqlite3` (`41` nút, `0` thẻ đọc), nhật ký `NGUYEN-LY-GOC-vong-1..8.md` (nằm chết ở `.md`).
- **6 bệnh thợ cũ:** (1) Băm bìa/người khắc in thành câu hỏi (`atom_id=9573..9577`); (2) **`89,34%` trống chú giải**, **`98,78%` trống `nguyen_ly`**, nhại chữ lặp ở `atom_id=9578..9580`; (3) mù **7 thủ pháp nén chữ**; (4) phi lịch sử & thiếu tiên đề/đối tượng phản biện; (5) thiếu điều kiện đảo chiều & biên tự dừng `妄知`; (6) `0%` sơ đồ hình tượng SVG.

---

## 4. Kiến trúc **Tháp Đồng Nguyên 12 Tầng** (4 Khối × 3 Tầng)

| Khối | Tầng | Nhiệm vụ chính | Đầu ra kiểm chứng được |
|---|---|---|---|
| **I. Gốc Đồng Nguyên** | 1 | Thiên văn, khí hậu & toán học gốc | `DE440s`, `D_12`, `Z_2^6`, `BCNN(10,12)=60` |
| | 2 | Đại số vũ trụ luận & Functor đổi hệ tọa độ 11 môn | `NguQuanHe`, `5VectorKhi`, `IsolationRule` |
| | 3 | Phả hệ lịch sử, tiên đề tác giả & đối tượng phản biện | `era`, `authorAxioms`, `polemicalTarget` |
| **II. Giải Mã Cổ Văn** | 4 | Khảo chứng `CTS URN`, dị bản `cú đậu` & từ điển 4 cột | `urn:cts:yi:...`, `punctuation_variants`, `W00..W04` |
| | 5 | Giải nén **7 thủ pháp cổ văn** | `TINH_LUOC`, `HO_VAN`, `DOI_NGAU_BIEN_PHAP`, `TA_TUONG_NGON_LY`, `CU_DAU_DA_NGHIA`, **`CA_QUYET_KHOA_VAN`**, **`TIEN_HAU_TUONG_PHAN`** |
| | 6 | Mô hình nhân quả & ngưỡng đảo chiều phi tuyến | `causalSteps`, `reversalConditions`, `epistemicStopBoundary` (`妄知`) |
| **III. Hình Tượng & Luật** | 7 | 6 sơ đồ `Image-Schema SVG` thông số hóa `0-LLM` | `FORCE_VECTOR_FIELD`, `PHASE_WAVE_12`, `CONTAINER_BOUNDARY`, `BALANCE_FULCRUM`, `ROOT_BRANCH_FLOW`, `OBSERVER_MIRROR` |
| | 8 | Biên dịch Thẻ Vị Từ Khả Tính (`Declarative Rule AST`) | `when_ast_json`, `unless_reversal_ast_json`, `replaces_legacy_atom_ids_json` |
| | 9 | Phân tầng thực chứng 4 bậc & đối chiếu liên phái | `TIER_A_DERIVABLE`, `TIER_B_MEASURED_CORPUS`, `TIER_C_HERITAGE_CONSENSUS`, `TIER_D_AXIOM_UNPROVEN` |
| **IV. Luận Giải Sống** | 10 | **Định tuyến Thay Lõi Sống 3 Bậc** (`Strangler-Fig Router`) | `TIER_1_12STRATA` (`1 vào - 1 nghỉ`) → `TIER_2_LEGACY_PINNED` → `TIER_3_SILENCE` |
| | 11 | Tổng hợp luận giải 4 nhịp & cộng hưởng liên phái | Lời sách khớp thế → Vì sao + SVG → Cộng hưởng Vector Khí → Đòn bẩy & biên dừng |
| | 12 | **Chốt chặn chất lượng đơn điệu** (`Monotonic Ratchet`) | Cổng CI bắt buộc `After >= Before` trên 5 chỉ số & `0` rò phán vận/bản quyền |

---

## 5. Lược đồ SQLite hợp nhất 6 bảng (chạy song song bảng cũ, không phá API hiện tại)

```sql
-- 1. Chuyên khảo Wiki khoa học (hợp nhất concept_index, lexicon, nhật ký đọc sâu)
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
  source_license_spdx TEXT NOT NULL CHECK (length(trim(source_license_spdx)) > 0),
  comprehension_score INTEGER NOT NULL DEFAULT 0,
  writer_model TEXT,
  reviewer_model TEXT,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'reviewed', 'published')),
  updated_at INTEGER NOT NULL
);

-- 2. Lớp khảo chứng văn bản & cú đậu theo CTS URN bất biến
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

-- 3. Mệnh đề diễn ngôn khoa học (Question -> Claim -> Evidence -> Reversal -> Boundary)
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

-- 6. Thẻ Vị Từ Khả Tính đa sách / đa phái (thay thế viết tay tệp Python riêng từng cuốn)
CREATE TABLE IF NOT EXISTS compiled_rule_cards (
  card_id TEXT PRIMARY KEY,
  monograph_id INTEGER NOT NULL REFERENCES wiki_monographs(monograph_id),
  school TEXT NOT NULL,
  cts_urn TEXT NOT NULL,
  root_principle_id TEXT NOT NULL,
  root_relation TEXT CHECK (root_relation IN ('DONG_DANG', 'SINH_TA', 'TA_SINH', 'KHAC_TA', 'TA_KHAC')),
  khi_vector TEXT CHECK (khi_vector IN ('HOI_TU', 'PHAT_TAN', 'XUNG_KICH', 'KIM_GIU', 'CHUYEN_HOA')),
  epistemic_tier TEXT NOT NULL CHECK (epistemic_tier IN (
    'TIER_A_DERIVABLE', 'TIER_B_MEASURED_CORPUS', 'TIER_C_HERITAGE_CONSENSUS', 'TIER_D_AXIOM_UNPROVEN'
  )),
  when_ast_json TEXT NOT NULL,
  unless_reversal_ast_json TEXT,
  primary_statement_vi TEXT NOT NULL,
  reversed_statement_vi TEXT,
  why_root_vi TEXT NOT NULL,
  replaces_legacy_atom_ids_json TEXT NOT NULL DEFAULT '[]',
  source_license_spdx TEXT NOT NULL CHECK (length(trim(source_license_spdx)) > 0),
  exact_span_verified INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'reviewed', 'published')),
  updated_at INTEGER NOT NULL
);
```

---

## 6. Cơ chế Thay Lõi Sống 3 Bậc cho 4 mặt đọc của người dùng

- **Bậc 1 (`TIER_1_12STRATA`):** Mọi mệnh đề đã đi đủ 12 tầng & kiểm AST khớp lá/quẻ (tự bẻ sang nhánh `reversed_statement_vi` khi trúng `unless_reversal_ast_json`) được ưu tiên phát lên mặt đọc và **tự động cho nghỉ (`1 vào - 1 nghỉ`) các `atom_id` cũ ghi trong `replaces_legacy_atom_ids_json`**.
- **Bậc 2 (`TIER_2_LEGACY_PINNED`):** Phần cung/chương nào chưa xây tới thì giữ nguyên câu sách cũ đã ghim `NGUYEN_VAN` đúng phái — **không bao giờ đứt trang**.
- **Bậc 3 (`TIER_3_SILENCE`):** Không có nguồn sạch hoặc dính bản quyền cấm → im lặng trung thực (`Quote-or-Silence`).
- **Mở khóa an toàn 4 mặt đọc:** (1) Màn lá số/quẻ từng môn; (2) Chân dung đa phái (`composeCrossSchoolResonance` trên Vector Khí); (3) Bài đọc sâu (`cau_sach.py`); (4) **Hội đồng Hermes** — mở khóa `6` môn đang tắt trong `expert_context.py` (`4 → 10+` môn có nguồn) nhờ khóa cứng `school + whenAst`.

---

## 7. Chuẩn công nghệ sạch bản quyền & Lộ trình cuốn chiếu 6 chặng

- **Chọn dùng (`MIT` / `Apache-2.0` / `ISC`):** `scaife-viewer` (`CTS URN`), `DiscourseGraphs/discourse-graph`, `cytoscape.js`, `pagefind`, `typst`; thử nghiệm tiếp `HippoRAG`, `dspy`, `markmap`, `d3-force`.
- **Loại / Cấm:** `MyCapytain` (`MPL-2.0`, ngưng `1.405` ngày), `elkjs` (`NOASSERTION`), cấm cào `ctext.org` & `plato.stanford.edu` (`robots.txt: DISALLOW_ROOT`).
- **6 chặng xây lại cuốn chiếu (Chốt chặn đơn điệu `After >= Before` sau mỗi chặng):**
  1. **Chặng 1 (`0-LLM`):** Dựng 6 bảng SQLite song song bảng cũ + nạp `6` gốc, `1` tiên đề, `37` tác giả đủ tiên đề.
  2. **Chặng 2:** Mở khóa `6` môn đang tắt ở `expert_context.py` (`school + whenAst`).
  3. **Chặng 3 (Lô vàng #1):** Thẻ AST ngưỡng đảo chiều `>= 80%` (*Trích Thiên Tủy*) & Thập Ứng (*Mai Hoa*).
  4. **Chặng 4 (Lô vàng #2):** Thẻ AST Tử Vi 144 khuôn & Lục Hào Nạp Giáp (*Toàn Thư, Trung Châu, Tăng San*).
  5. **Chặng 5:** Mở rộng *Hoàng Cực, Hà Lạc, Thiết Bản, Kỳ Môn*.
  6. **Chặng 6:** Mở rộng *Phong Thủy, Đông Y Vận Khí* + giao diện `WikiMonographPage.vue` (`cytoscape.js`, `pagefind`, `Typst PDF`).
