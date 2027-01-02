# -*- coding: utf-8 -*-
"""Cổng Giữ Đích & Bảng Phân Công 5 Gói `W-STRATA-01..05` cho Tháp 12 Tầng (`yi-chronos`).

Chạy CLI kiểm tra 8 cửa ải nghiệm thu trước khi gộp bất kỳ PR mở rộng gói JSON nào:
    .venv/bin/python3 -m engine.yi_wiki.strata12_ratchet --strict
    .venv/bin/python3 -m engine.yi_wiki.strata12_ratchet --json
"""
from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from engine.yi_wiki.strata12 import (
    COSMOLOGY_ROOT_SEEDS,
    EPISTEMIC_TIERS,
    KHI_VECTORS,
    ROOT_RELATIONS,
    SCHOOL_PROJECTION_REGISTRY,
    _eval_ast,
    is_commercial_clean_license,
    render_image_schema_svg,
    route_progressive_reading,
    verify_monotonic_ratchet,
)
from engine.yi_wiki.strata12_packs import (
    DEFAULT_PACKS_DIR,
    get_merged_monographs,
    load_all_published_cards,
    load_diamond_packs,
)

_FORBIDDEN_PURPLE = ("#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd")
_VALID_ROOT_IDS: frozenset[str] = frozenset(str(r["root_id"]) for r in COSMOLOGY_ROOT_SEEDS)
_VALID_CARD_STATUSES: frozenset[str] = frozenset({"draft", "reviewed", "published"})
EXTRA_PACK_MONOGRAPH_SCHOOLS: frozenset[str] = frozenset({"dai_luc_nham", "thai_at", "than_so", "trach_nhat"})

BASELINE_METRICS: dict[str, float] = {
    "pinned_coverage_pct": 10.66,
    "unpinned_leak_pct": 12.0,
    "cross_school_leak_pct": 2.0,
    "grounded_schools_count": 4.0,
}

WORK_PACKAGES_W_STRATA: tuple[dict[str, Any], ...] = (
    {
        "id": "W-STRATA-01",
        "title_vi": "Gói Bát Tự (Trung Hòa, Dụng thần & ngưỡng cực biên >= 80%)",
        "target_file": "engine/yi_wiki/packs/pack_bat_tu.json",
        "schools": ("bat_tu",),
        "owner_hint": "Nhánh thực chứng Bát Tự / yi-bat-tu",
    },
    {
        "id": "W-STRATA-02",
        "title_vi": "Gói Tử Vi (144 khuôn, Tứ Hóa, giáp cung & chế hóa sát tinh)",
        "target_file": "engine/yi_wiki/packs/pack_tu_vi.json",
        "schools": ("tu_vi",),
        "owner_hint": "Nhánh thực chứng Tử Vi / yi-tu-vi",
    },
    {
        "id": "W-STRATA-03",
        "title_vi": "Gói Chiêm sự — thời điểm hỏi (Chu Dịch, Mai Hoa, Lục Hào, Kỳ Môn)",
        "target_file": "engine/yi_wiki/packs/pack_chiem_su_tq.json",
        "schools": ("chu_dich", "mai_hoa", "luc_hao", "ky_mon"),
        "owner_hint": "Đội nội dung Dịch học + Đội Thợ 0-Token",
    },
    {
        "id": "W-STRATA-04",
        "title_vi": "Gói Mệnh số & Chu kỳ (Hà Lạc, Hoàng Cực, Thiết Bản)",
        "target_file": "engine/yi_wiki/packs/pack_menh_so_chu_ky.json",
        "schools": ("ha_lac", "hoang_cuc", "thiet_ban"),
        "owner_hint": "Đội nội dung Cổ số",
    },
    {
        "id": "W-STRATA-05",
        "title_vi": "Gói Hiện trường — thời điểm thực tế (Phong Thủy, Đông Y W05 Nội Kinh, Nhân Tướng)",
        "target_file": "engine/yi_wiki/packs/pack_hien_truong_tnow.json",
        "schools": ("phong_thuy", "dong_y_van_khi", "nhan_tuong_hoc"),
        "owner_hint": "Đội nội dung Hiện trường & W05",
    },
)


def _count_wave_rules_by_school() -> dict[str, int]:
    try:
        from engine.yi_lexicon.corpus_waves import load_wave_rules

        rules = load_wave_rules(nguyen_van_only=True)
    except Exception:
        return {}
    counts: dict[str, int] = {}
    for r in rules:
        for s in r.get("schoolTags") or ():
            counts[str(s)] = counts.get(str(s), 0) + 1
    return counts


def audit_strata12_packs(packs_dir: Path | None = None) -> dict[str, Any]:
    """Kiểm định 8 cửa ải nghiệm thu cho toàn bộ gói JSON Tháp 12 Tầng."""
    packs = load_diamond_packs(packs_dir)
    violations: list[str] = []

    for pack in packs:
        src = pack.get("_source_file", pack.get("pack_id", "?"))
        for mono in pack.get("monographs") or ():
            slug = mono.get("slug", "?")
            school = mono.get("school")
            # Cửa 1: trường phái hợp lệ (cho phép chuyên khảo mở rộng Tam Thức / Thần Số / Trạch Nhật)
            if school not in SCHOOL_PROJECTION_REGISTRY and school not in EXTRA_PACK_MONOGRAPH_SCHOOLS:
                violations.append(f"[{src}:{slug}] school không hợp lệ: {school!r}")
            # Cửa 2: bản quyền sạch thương mại
            if not is_commercial_clean_license(mono.get("source_license_spdx")):
                violations.append(f"[{src}:{slug}] bản quyền không sạch thương mại: {mono.get('source_license_spdx')!r}")
            # Cửa 5: đồ thị diễn ngôn không có đỉnh mồ côi
            claim_ids = {c.get("claim_id") for c in mono.get("discourse_claims") or () if c.get("claim_id")}
            for edge in mono.get("discourse_edges") or ():
                if edge.get("from_claim_id") not in claim_ids or edge.get("to_claim_id") not in claim_ids:
                    violations.append(f"[{src}:{slug}] cạnh diễn ngôn trỏ tới claim_id không tồn tại: {edge!r}")
            # Cửa 6: SVG hợp lệ XML & không tím AI
            schema = mono.get("image_schema")
            if isinstance(schema, dict) and schema.get("schema_type"):
                try:
                    svg = render_image_schema_svg(schema)
                    ET.fromstring(svg)
                    low = svg.lower()
                    for p in _FORBIDDEN_PURPLE:
                        if p in low:
                            violations.append(f"[{src}:{slug}] SVG chứa màu tím AI cấm: {p}")
                except Exception as exc:
                    violations.append(f"[{src}:{slug}] SVG không hợp lệ: {exc}")
            # Cửa 7: kỷ luật đặc thù ADR-0042 / Nhân Tướng Học
            if school == "nhan_tuong_hoc":
                joined = json.dumps(mono, ensure_ascii=False)
                if "Hình < Khí < Thần < Tâm" not in joined:
                    violations.append(f"[{src}:{slug}] thiếu thứ bậc Hình < Khí < Thần < Tâm")
                if "PII" not in joined and "sinh trắc" not in joined:
                    violations.append(f"[{src}:{slug}] thiếu cảnh báo cấm lưu sinh trắc PII")

        for card in pack.get("rule_cards") or ():
            cid = card.get("card_id", "?")
            school = card.get("school")
            if school not in SCHOOL_PROJECTION_REGISTRY:
                violations.append(f"[{src}:{cid}] card school không hợp lệ: {school!r}")
            if not is_commercial_clean_license(card.get("source_license_spdx")):
                violations.append(f"[{src}:{cid}] card bản quyền không sạch: {card.get('source_license_spdx')!r}")
            # Cửa 3: xác minh nguyên văn
            if card.get("exact_span_verified") is not True:
                violations.append(f"[{src}:{cid}] exact_span_verified phải là True")
            # Cửa 3b: khớp enum & khóa ngoại SQLite (chống lỗi sync_all_to_sqlite ở CI)
            if card.get("root_principle_id") not in _VALID_ROOT_IDS:
                violations.append(
                    f"[{src}:{cid}] root_principle_id không nằm trong COSMOLOGY_ROOT_SEEDS: "
                    f"{card.get('root_principle_id')!r}"
                )
            if card.get("root_relation") is not None and card.get("root_relation") not in ROOT_RELATIONS:
                violations.append(f"[{src}:{cid}] root_relation không hợp lệ: {card.get('root_relation')!r}")
            if card.get("khi_vector") is not None and card.get("khi_vector") not in KHI_VECTORS:
                violations.append(f"[{src}:{cid}] khi_vector không hợp lệ: {card.get('khi_vector')!r}")
            if card.get("epistemic_tier") not in EPISTEMIC_TIERS:
                violations.append(f"[{src}:{cid}] epistemic_tier không hợp lệ: {card.get('epistemic_tier')!r}")
            if card.get("status", "draft") not in _VALID_CARD_STATUSES:
                violations.append(f"[{src}:{cid}] status không hợp lệ: {card.get('status')!r}")
            # Cửa 4: AST chạy thử trên demo_scenarios không lỗi & khớp kỳ vọng
            scenarios = card.get("demo_scenarios") or ()
            if not scenarios:
                violations.append(f"[{src}:{cid}] thiếu demo_scenarios kiểm thử AST")
            for sc in scenarios:
                facts = sc.get("facts") or {}
                if _eval_ast(card.get("when_ast"), facts) is None:
                    violations.append(f"[{src}:{cid}:{sc.get('id')}] when_ast trả None (fail-closed)")
                rev_ast = card.get("unless_reversal_ast")
                if rev_ast is not None and _eval_ast(rev_ast, facts) is None:
                    violations.append(f"[{src}:{cid}:{sc.get('id')}] unless_reversal_ast trả None")
                routed = route_progressive_reading(school, facts, [card], is_paid_reading=True)
                if routed["tier"] != "TIER_1_12STRATA":
                    violations.append(f"[{src}:{cid}:{sc.get('id')}] kịch bản mẫu không kích hoạt TIER_1_12STRATA")
                else:
                    actual_rev = bool(routed["tier1_cards"][0]["is_reversed"])
                    if actual_rev != bool(sc.get("expect_reversed")):
                        violations.append(
                            f"[{src}:{cid}:{sc.get('id')}] lệch kỳ vọng đảo chiều: "
                            f"actual={actual_rev}, expect={sc.get('expect_reversed')}"
                        )
            # Cửa 7b: Bát Tự cực biên giữ nguyên hợp đồng ADR-0042
            if school == "bat_tu" and card.get("unless_reversal_ast"):
                rev_txt = str(card.get("reversed_statement_vi") or "")
                if "KHÔNG tự ý đổi dụng thần" not in rev_txt:
                    violations.append(f"[{src}:{cid}] thẻ đảo chiều Bát Tự thiếu cảnh báo KHÔNG tự ý đổi dụng thần (ADR-0042)")

    # Cửa 8: chốt chặn chất lượng đơn điệu After >= Before (ĐO THẬT cả 4 chỉ số, cấm kẹp max() hay gán cứng 0.0)
    from engine.yi_wiki.strata12_grounding import build_strata12_grounding_block

    monos = get_merged_monographs(packs_dir)
    cards = load_all_published_cards(packs_dir=packs_dir)
    wave_counts = _count_wave_rules_by_school()

    verified_cards = [
        c
        for c in cards
        if c.get("exact_span_verified") is True and is_commercial_clean_license(c.get("source_license_spdx"))
    ]
    unpinned_count = len(cards) - len(verified_cards)
    grounded_schools = sorted({c["school"] for c in verified_cards if c.get("school") in SCHOOL_PROJECTION_REGISTRY})

    tuvi_probe_q = "Cự Môn ở cung Phu Thê nói gì về hôn nhân?"
    non_tuvi_schools = [s for s in SCHOOL_PROJECTION_REGISTRY if s != "tu_vi"]
    cross_leaks = sum(1 for s in non_tuvi_schools if build_strata12_grounding_block(tuvi_probe_q, s) != "")

    current_metrics = {
        "pinned_coverage_pct": round(100.0 * len(grounded_schools) / 12.0, 2),
        "unpinned_leak_pct": round(100.0 * unpinned_count / max(len(cards), 1), 2),
        "cross_school_leak_pct": round(100.0 * cross_leaks / max(len(non_tuvi_schools), 1), 2),
        "grounded_schools_count": float(len(grounded_schools)),
    }
    ratchet = verify_monotonic_ratchet(BASELINE_METRICS, current_metrics)
    if not ratchet["ok"]:
        violations.extend(ratchet["violations"])

    packages_progress: list[dict[str, Any]] = []
    for pkg in WORK_PACKAGES_W_STRATA:
        schools = pkg["schools"]
        target_rules = sum(wave_counts.get(s, 0) for s in schools)
        diamond_monos = sum(1 for m in monos if m.get("is_diamond_complete") and m.get("school") in schools)
        published_cards = sum(1 for c in cards if c.get("school") in schools)
        packages_progress.append(
            {
                "id": pkg["id"],
                "title_vi": pkg["title_vi"],
                "target_file": pkg["target_file"],
                "schools": list(schools),
                "owner_hint": pkg["owner_hint"],
                "diamond_monographs_done": diamond_monos,
                "published_cards_done": published_cards,
                "wave_rules_available": target_rules,
                "target_file_exists": (DEFAULT_PACKS_DIR.parent.parent.parent / pkg["target_file"]).exists(),
            }
        )

    return {
        "ok": len(violations) == 0,
        "packs_count": len(packs),
        "monographs_total": len(monos),
        "diamond_monographs_count": sum(1 for m in monos if m.get("is_diamond_complete")),
        "published_cards_count": len(cards),
        "grounded_schools_count": len(grounded_schools),
        "baseline_metrics": BASELINE_METRICS,
        "current_metrics": current_metrics,
        "ratchet": ratchet,
        "violations": violations,
        "work_packages": packages_progress,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Kiểm định cổng giữ đích Tháp 12 Tầng (yi-chronos).")
    parser.add_argument("--strict", action="store_true", help="Trả mã lỗi 1 nếu có bất kỳ vi phạm nào.")
    parser.add_argument("--json", action="store_true", help="In kết quả JSON.")
    args = parser.parse_args(argv)

    report = audit_strata12_packs()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "ĐẠT" if report["ok"] else "CHƯA ĐẠT"
        print(
            f"[strata12-ratchet] {status} | packs={report['packs_count']} "
            f"| diamond={report['diamond_monographs_count']}/{report['monographs_total']} "
            f"| cards={report['published_cards_count']} | schools={report['grounded_schools_count']}/12"
        )
        for wp in report["work_packages"]:
            print(
                f"  - {wp['id']}: {wp['diamond_monographs_done']} chuyên khảo 12 tầng, "
                f"{wp['published_cards_done']} thẻ, {wp['wave_rules_available']} quy luật W01..W04 chờ biên → {wp['target_file']}"
            )
        for v in report["violations"]:
            print("  [VIOLATION]", v)

    return 1 if (args.strict and not report["ok"]) else 0


if __name__ == "__main__":
    sys.exit(main())
