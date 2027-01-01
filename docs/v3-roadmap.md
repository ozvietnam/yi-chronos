# YI-CHRONOS Engine v3 Roadmap

**Status**: Active backlog from kanban council critique queue (2026-05-12)
**Owner**: anh + AI council
**Generated**: 2026-05-12, after applying 17 critiques in v2 cycle

This document tracks engine improvements suggested by sages during kanban council consultations. v2 (2026-05-12) applied 17 critiques covering Dụng Thần climate, Đại Vận pointer, Thần Sát 30+ stars, Tiểu Vận adult, cách cục alias, chronos convention flag, Hà Lạc nguyên đường rationale.

The items below are **deferred to v3** — they require larger engineering effort (corpus building, multi-school cross-references, hourly recasting). Each has open critique queue ID for traceability.

## v3 Priority Buckets

### 🟥 HIGH (đã hoàn tất 5/5 — cập nhật 2027-01-02)

| ID | Module | Trạng thái | Bằng chứng |
|---|---|---|---|
| #5 | `engine.ha_lac.loi_hao` | ✅ Xong (`384/384` PD) | PR `#1941`, `#2018`, `#2028` — ưu tiên trọn 384/384 hào Chu Dịch cổ + Ngô Tất Tố (1893–1954), 0 Xuân Cang/NHL |
| #12 | `engine.lien_hoa.cross` | ✅ Xong | PR `#1935`, `#2007`, `#2021` — đối chiếu Đại Vận & Dụng Thần nối tới `LienHoaPanel.vue` |
| #13/#20 | `engine.mai_hoa.cast` | ✅ Xong | PR `#1934`, `#1948`, `#2023` — mở `GET /api/mai-hoa/day-hours` & bảng 12 canh giờ `MaiHoaCastPanel.vue` |
| #23 | `engine.lien_hoa.cross` | ✅ Xong | PR `#1935`, `#2007`, `#2021` — đối chiếu Xung/Hình/Hại nối tới `LienHoaPanel.vue` |
| #28 | `engine.bat_tu.{thong_can,tong_cach_route}` | ✅ Xong | `thong_can.py`, `tong_cach_route.py`, `special_pattern_plain.py` (`#1482`, `#1641`, `#1863`, `#1880`) |

### 🟨 MEDIUM

| ID | Module | Trạng thái | Description |
|---|---|---|---|
| #11 | `engine.lien_hoa.kts_chain` | Giữ ranh giới học thuật | Liên Hoa Độn Pháp dùng 2 số tâm ý `(P, T)` của người hỏi; không trộn số tính từ giờ để tránh làm mờ ranh giới với Mai Hoa. |
| #14 | `engine.mai_hoa.cast` | ✅ Xong | PR `#2024` — tái dùng `khong_vong_cua_ngay` & `primary_xiu_dict` (Không Vong + 28 Tú) cho từng canh giờ. |
| #21 | `engine.mai_hoa.cast` | ✅ Xong | PR `#2024` — thêm `the_dung_relation.rationale_vi` nêu rõ cặp hành Thể–Dụng (không dùng nhãn Hung/Cát). |
| #22 | `engine.lien_hoa.cross` | ✅ Xong | PR `#2025` — thêm `dai_van_cross.ta_vs_dung_than.rationale_vi` & `khong_vong` cho Liên Hoa × Bát Tự. |

### 🟦 LOW

| ID | Module | Trạng thái | Description |
|---|---|---|---|
| #24 | `engine.{mai_hoa.cast,lien_hoa.cross}` | ✅ Xong | PR `#2024`, `#2025` — `day_pillar_shift_note` bám `hour_branch == "Tý"` (xử lý chuẩn cả chuỗi `Z`/`+00:00`). |

## v2 Resolved Summary (2026-05-12)

Critiques applied trong session này:

- **#1, #18**: Trường Sinh climate factor — merged into Dụng Thần v2 Điều Hậu.
- **#2, #8 (renumbered)**: Dụng Thần Điều Hậu — implemented 窮通寶鑑 climate matrix (10 stems × 4 seasons).
- **#3, #7, #16, #26**: Thần Sát expansion 15 → 30+ stars. Added Khôi Cương, Văn Khúc, Quốc Ấn, Kim Dư, Lưu Hà, Thiên La, Địa Võng, Tang Môn, Bạch Hổ, Điếu Khách, Thái Cực Quý Nhân, Phục Ngâm, Phản Ngâm.
- **#4**: tu_vi `cast_la_so` type coercion — fixed via `calculate_chronos_state` proper attribute access.
- **#6**: Hà Lạc nguyên đường rationale — every call now emits explanation note.
- **#9**: Tiểu Vận span 12 → 96 years + `current_tieu_van` field.
- **#10**: Day pillar convention flag — merged with #19.
- **#15**: cach_cuc null bug — added `cach_cuc_label` alias.
- **#17, #27**: `current_dai_van` + `next_dai_van` + `second_next_dai_van` pointer fields.
- **#19**: `chronos.day_pillar_convention = "julian_noon"` field added.
- **#25**: Trường Sinh per pillar — confirmed already exposed.

**Total tests**: 730+ green after all v2 changes.

## Process Notes

- Council queries via `/api/ai/council/kanban/consult` with `birth` param now self-document engine gaps.
- Auto-harvest from `task_runs.summary` parses `### improve_system` items into SQLite `engine_critiques.sqlite3`.
- Each fix manually marked resolved via `cs.resolve_critique(id, resolution=...)`.
- Run `GET /api/ai/council/critiques?status=open&priority=high` to see open backlog.

## v3 Sprint Plan (draft)

**Week 1**: #5 Kinh Dịch text corpus (HIGH, biggest unlocks)
**Week 2**: #28 Dụng Thần v3 (HIGH, depth multiplier)
**Week 3**: #13 Mai Hoa hourly cast (HIGH, unlocks hourly fortune)
**Week 4**: #12, #23, then cleanup MEDIUM items #11, #14, #21, #22

Total: ~10-14 engineering days for v3 cycle. Deliver as 1 major version bump per HIGH item.
