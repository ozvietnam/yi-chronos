# -*- coding: utf-8 -*-
"""Đồng bộ gói cổ thư Khí Sắc & 24 Tiết Khí (decisions/0068) về JSON cục bộ cho trình duyệt."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK_FILE = ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_khi_sac_24_tiet_pd.json"
OUT_FILE = ROOT / "client" / "webapp" / "src" / "data" / "nhanTuongKhiSacHandbook.json"


def build_handbook_bundle() -> dict:
    pack = json.loads(PACK_FILE.read_text(encoding="utf-8"))
    rules = []
    for c in pack.get("rule_cards") or []:
        if (
            c.get("status") != "published"
            or c.get("source_license_spdx") != "PUBLIC-DOMAIN"
            or c.get("exact_span_verified") is not True
        ):
            continue
        rules.append(
            {
                "card_id": c["card_id"],
                "pillar_id": c["pillar_id"],
                "source_book_vi": c["source_book_vi"],
                "requires_dynamic_mode": bool(c.get("requires_dynamic_mode")),
                "monograph_slug": c["monograph_slug"],
                "cts_urn": c["cts_urn"],
                "primary_source_url": c["primary_source_url"],
                "source_quote_zh": c["source_quote_zh"],
                "when_ast": c["when_ast"],
                "unless_reversal_ast": c["unless_reversal_ast"],
                "primary_statement_vi": c["primary_statement_vi"],
                "reversed_statement_vi": c["reversed_statement_vi"],
                "why_root_vi": c["why_root_vi"],
                "bai_duong_khi_sac_60s_vi": c["bai_duong_khi_sac_60s_vi"],
            }
        )

    return {
        "schema_version": "1.0.0",
        "static_mode_cap_pct": 65,
        "dynamic_mode_cap_pct": 100,
        "pos_min_frames": 90,
        "pos_min_duration_ms": 3000,
        "pillars": pack.get("pillars") or [],
        "cam_nang_khi_sac_ngu_hanh": pack.get("cam_nang_khi_sac_ngu_hanh") or {},
        "rule_cards": rules,
    }


def main() -> None:
    bundle = build_handbook_bundle()
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"SYNCED {len(bundle['rule_cards'])} Khí Sắc rules -> {OUT_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
