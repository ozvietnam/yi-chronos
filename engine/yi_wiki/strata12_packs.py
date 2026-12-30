# -*- coding: utf-8 -*-
"""Bộ nạp hợp nhất gói JSON 12 tầng (`engine/yi_wiki/packs/*.json`) với hạt giống nền `strata12_seeds.py`.

Long mạch "không đụng tệp":
- Nằm trong `engine/` nên tự động đi vào ảnh Docker qua `COPY engine/ ./engine/`, không bị ổ gắn
  ngoài `/app/data` che khuất và không bị `.gitignore` / `.dockerignore` cắt.
- Mỗi dev/trạm giữ độc quyền 1 tệp `pack_<mon>.json` riêng biệt; loader tự quét và hợp nhất tất định.
"""
from __future__ import annotations

import copy
import json
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any

from engine.yi_wiki.strata12 import (
    SCHOOL_PROJECTION_REGISTRY,
    project_root_relation,
    render_image_schema_svg,
    seed_cosmology_roots,
    upsert_compiled_rule_card,
    upsert_monograph,
)
from engine.yi_wiki.strata12_seeds import GOLDEN_MONOGRAPHS, GOLDEN_RULE_CARDS

DEFAULT_PACKS_DIR = Path(__file__).resolve().parent / "packs"
_MERGED_CACHE_LOCK = threading.Lock()
_MERGED_CACHE: dict[
    tuple[str, tuple[tuple[str, int, int], ...]],
    tuple[list[dict[str, Any]], list[dict[str, Any]]],
] = {}
_MAX_MERGED_CACHE_ENTRIES = 8


def _packs_dir_sig(target: Path) -> tuple[tuple[str, int, int], ...]:
    if not target.exists():
        return ()
    rows: list[tuple[str, int, int]] = []
    for path in sorted(target.glob("*.json")):
        try:
            st = path.stat()
        except OSError:
            continue
        rows.append((path.name, st.st_mtime_ns, st.st_size))
    return tuple(rows)


def _get_merged_cached(
    packs_dir: Path | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    target = (Path(packs_dir) if packs_dir is not None else DEFAULT_PACKS_DIR).resolve()
    key = (str(target), _packs_dir_sig(target))
    with _MERGED_CACHE_LOCK:
        hit = _MERGED_CACHE.get(key)
        if hit is not None:
            return hit
    built = _merge_monograph_and_cards(target)
    with _MERGED_CACHE_LOCK:
        if len(_MERGED_CACHE) >= _MAX_MERGED_CACHE_ENTRIES:
            _MERGED_CACHE.clear()
        _MERGED_CACHE[key] = built
    return built


def load_diamond_packs(packs_dir: Path | None = None) -> list[dict[str, Any]]:
    """Đọc toàn bộ tệp `*.json` trong thư mục packs theo thứ tự tên tệp tất định."""
    target = Path(packs_dir) if packs_dir is not None else DEFAULT_PACKS_DIR
    if not target.exists():
        return []
    packs: list[dict[str, Any]] = []
    for path in sorted(target.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data = copy.deepcopy(data)
            data["_source_file"] = path.name
            packs.append(data)
    return packs


def _merge_monograph_and_cards(
    packs_dir: Path | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    mono_by_slug: dict[str, dict[str, Any]] = {}
    for base in GOLDEN_MONOGRAPHS:
        item = copy.deepcopy(base)
        item["is_diamond_complete"] = False
        item.setdefault("author_context", None)
        item.setdefault("lexicon_4col", [])
        item.setdefault("rhetoric_unpacking", [])
        item.setdefault("discourse_claims", [])
        item.setdefault("discourse_edges", [])
        item.setdefault("image_schema", None)
        item.setdefault("epistemic_stop_boundary_vi", "")
        item.setdefault("source_note_vi", "")
        item.setdefault("primary_source_url", "")
        item.setdefault("root_relation", "DONG_DANG")
        item.setdefault("root_principle_id", "ROOT_FIVE_PHASES")
        mono_by_slug[item["slug"]] = item

    cards_by_id: dict[str, dict[str, Any]] = {
        c["card_id"]: copy.deepcopy(c) for c in GOLDEN_RULE_CARDS
    }

    for pack in load_diamond_packs(packs_dir):
        pack_id = pack.get("pack_id") or pack.get("_source_file")
        for m in pack.get("monographs") or ():
            if not isinstance(m, dict) or not m.get("slug"):
                continue
            item = copy.deepcopy(m)
            item["pack_id"] = pack_id
            item["work_package_id"] = pack.get("work_package_id")
            item["is_diamond_complete"] = bool(
                item.get("author_context")
                and item.get("lexicon_4col")
                and item.get("rhetoric_unpacking")
                and item.get("discourse_claims")
                and item.get("discourse_edges")
                and item.get("image_schema")
            )
            mono_by_slug[item["slug"]] = item
        for c in pack.get("rule_cards") or ():
            if not isinstance(c, dict) or not c.get("card_id"):
                continue
            card = copy.deepcopy(c)
            card["pack_id"] = pack_id
            cards_by_id[card["card_id"]] = card

    cards_list = list(cards_by_id.values())
    # Gắn thông tin root_relation/rendered_svg/rule_cards tóm tắt vào từng chuyên khảo
    cards_by_slug: dict[str, list[dict[str, Any]]] = {}
    for card in cards_list:
        slug = card.get("monograph_slug")
        if slug:
            cards_by_slug.setdefault(slug, []).append(card)

    monos_list: list[dict[str, Any]] = []
    for mono in mono_by_slug.values():
        linked_cards = cards_by_slug.get(mono["slug"], [])
        if linked_cards:
            mono.setdefault("root_relation", linked_cards[0].get("root_relation") or "DONG_DANG")
            mono.setdefault("root_principle_id", linked_cards[0].get("root_principle_id") or "ROOT_FIVE_PHASES")
        schema = mono.get("image_schema")
        if isinstance(schema, dict) and schema.get("schema_type"):
            try:
                mono["rendered_svg"] = render_image_schema_svg(schema)
            except ValueError:
                mono["rendered_svg"] = None
        else:
            mono["rendered_svg"] = None
        school_key = mono.get("school", "")
        school_meta = SCHOOL_PROJECTION_REGISTRY.get(school_key, {})
        mono["axis_id"] = school_meta.get("axis_id", "")
        mono["school_label_vi"] = school_meta.get("label_vi") or _EXTRA_SCHOOL_LABELS_VI.get(school_key, school_key)
        mono["rule_cards_count"] = len(linked_cards)
        mono["demo_scenarios"] = [
            sc
            for card in linked_cards
            for sc in (card.get("demo_scenarios") or ())
        ]
        mono["rule_cards"] = linked_cards
        monos_list.append(mono)

    monos_list.sort(key=lambda m: (not m["is_diamond_complete"], m["axis_id"], m["slug"]))
    return monos_list, cards_list


_EXTRA_SCHOOL_LABELS_VI: dict[str, str] = {
    "dai_luc_nham": "Đại Lục Nhâm",
    "thai_at": "Thái Ất",
    "than_so": "Thần Số Học",
    "trach_nhat": "Trạch Nhật",
}


def get_merged_monographs(packs_dir: Path | None = None) -> list[dict[str, Any]]:
    """Trả danh sách hợp nhất đủ 12+ chuyên khảo (bản Kim Cương xếp đầu)."""
    monos, _ = _get_merged_cached(packs_dir)
    return copy.deepcopy(monos)


def get_monograph_detail(slug: str, packs_dir: Path | None = None) -> dict[str, Any] | None:
    """Trả chi tiết đầy đủ 12 tầng của 1 chuyên khảo kèm bảng chiếu đồng nguyên 12 phái."""
    monos, _ = _get_merged_cached(packs_dir)
    for mono in monos:
        if mono.get("slug") == slug:
            out = copy.deepcopy(mono)
            root_rel = out.get("root_relation") or "DONG_DANG"
            out["cross_school_projections"] = project_root_relation(root_rel)
            return out
    return None


def load_all_published_cards(
    *,
    school: str | None = None,
    packs_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Trả toàn bộ thẻ vị từ ở trạng thái `published` (đã hợp nhất hạt giống + gói JSON mới)."""
    _, cards = _get_merged_cached(packs_dir)
    out = [copy.deepcopy(c) for c in cards if c.get("status") == "published"]
    if school is not None:
        out = [c for c in out if c.get("school") == school]
    return out


def sync_all_to_sqlite(
    conn: sqlite3.Connection,
    packs_dir: Path | None = None,
    *,
    now: int | None = None,
) -> dict[str, int]:
    """Đồng bộ toàn bộ hạt giống + gói JSON Kim Cương vào đủ 6 bảng SQLite của Tháp 12 Tầng."""
    ts = int(time.time() if now is None else now)
    conn.execute("PRAGMA foreign_keys = ON")
    n_roots = seed_cosmology_roots(conn, now=ts)
    monos, cards = _merge_monograph_and_cards(packs_dir)
    slug_to_id: dict[str, int] = {}
    n_claims = 0
    n_edges = 0
    n_schemas = 0

    for mono in monos:
        mid = upsert_monograph(conn, mono, now=ts)
        slug_to_id[mono["slug"]] = mid

        for clm in mono.get("discourse_claims") or ():
            conn.execute(
                """
                INSERT INTO discourse_claims (
                  claim_id, monograph_id, claim_type, school, statement_vi,
                  source_urn, source_quote_zh, epistemic_tier, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(claim_id) DO UPDATE SET
                  monograph_id = excluded.monograph_id,
                  claim_type = excluded.claim_type,
                  school = excluded.school,
                  statement_vi = excluded.statement_vi,
                  source_urn = excluded.source_urn,
                  source_quote_zh = excluded.source_quote_zh,
                  epistemic_tier = excluded.epistemic_tier,
                  updated_at = excluded.updated_at
                """,
                (
                    clm["claim_id"],
                    mid,
                    clm["claim_type"],
                    clm.get("school", mono["school"]),
                    clm["statement_vi"],
                    clm.get("source_urn"),
                    clm.get("source_quote_zh"),
                    clm.get("epistemic_tier", mono["epistemic_tier"]),
                    ts,
                ),
            )
            n_claims += 1

        for edge in mono.get("discourse_edges") or ():
            conn.execute(
                """
                INSERT INTO discourse_edges (
                  from_claim_id, to_claim_id, relation, rationale_vi
                )
                VALUES (?, ?, ?, ?)
                ON CONFLICT(from_claim_id, to_claim_id, relation) DO UPDATE SET
                  rationale_vi = excluded.rationale_vi
                """,
                (
                    edge["from_claim_id"],
                    edge["to_claim_id"],
                    edge["relation"],
                    edge.get("rationale_vi"),
                ),
            )
            n_edges += 1

        schema = mono.get("image_schema")
        if isinstance(schema, dict) and schema.get("schema_type"):
            conn.execute("DELETE FROM image_schemas WHERE monograph_id = ?", (mid,))
            conn.execute(
                """
                INSERT INTO image_schemas (
                  monograph_id, schema_type, title_vi, source_image_vi,
                  nodes_json, vectors_json, structural_mappings_json,
                  rendered_svg, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    mid,
                    schema["schema_type"],
                    schema.get("title_vi", mono["title_vi"]),
                    schema.get("source_image_vi", ""),
                    json.dumps(schema.get("nodes") or [], ensure_ascii=False),
                    json.dumps(schema.get("vectors") or [], ensure_ascii=False),
                    json.dumps(schema.get("structural_mappings") or [], ensure_ascii=False),
                    mono.get("rendered_svg"),
                    ts,
                ),
            )
            n_schemas += 1

    conn.commit()
    n_cards = 0
    for card in cards:
        mid = slug_to_id.get(card.get("monograph_slug", ""))
        if mid is not None:
            upsert_compiled_rule_card(conn, card, mid, now=ts)
            n_cards += 1

    return {
        "roots": n_roots,
        "monographs": len(monos),
        "discourse_claims": n_claims,
        "discourse_edges": n_edges,
        "image_schemas": n_schemas,
        "rule_cards": n_cards,
    }
