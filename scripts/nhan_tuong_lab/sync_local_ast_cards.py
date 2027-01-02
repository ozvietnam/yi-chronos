# -*- coding: utf-8 -*-
"""Đồng bộ các gói thẻ AST tự soi Nhân Tướng về 1 tệp JSON cục bộ gọn cho trình duyệt.

Mục đích: giữ một nguồn sự thật duy nhất tại `engine/yi_wiki/packs/pack_nhan_tuong_tu_soi_*.json`,
giúp Phòng Tự Soi cục bộ khớp thẻ AST 100% offline (0 gọi máy chủ, 0 trùng bản sao viết tay).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKS = (
    ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_tu_soi_mat_tay_ast.json",
    ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_tu_soi_van_thanh_ast.json",
)
OUT_FILE = ROOT / "client" / "webapp" / "src" / "data" / "nhanTuongTuSoiCards.json"


def _infer_station(card_id: str) -> str:
    if "-mat-" in card_id:
        return "face"
    if "-tay-" in card_id:
        return "palm"
    if "-van-" in card_id:
        return "fp"
    if "-thanh-" in card_id:
        return "voice"
    return "general"


def build_client_cards() -> list[dict]:
    out: list[dict] = []
    seen: set[str] = set()
    for pack_path in PACKS:
        if not pack_path.exists():
            continue
        data = json.loads(pack_path.read_text(encoding="utf-8"))
        for c in data.get("rule_cards") or []:
            if (
                c.get("status") != "published"
                or c.get("source_license_spdx") != "PUBLIC-DOMAIN"
                or c.get("exact_span_verified") is not True
            ):
                continue
            cid = str(c.get("card_id") or "")
            if not cid or cid in seen:
                continue
            seen.add(cid)
            out.append(
                {
                    "card_id": cid,
                    "station": _infer_station(cid),
                    "when_ast": c.get("when_ast"),
                    "unless_reversal_ast": c.get("unless_reversal_ast"),
                    "primary_statement_vi": str(c.get("primary_statement_vi") or ""),
                    "reversed_statement_vi": str(c.get("reversed_statement_vi") or ""),
                    "why_root_vi": str(c.get("why_root_vi") or ""),
                }
            )
    return out


def main() -> None:
    cards = build_client_cards()
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(
        json.dumps({"schema_version": "1.0.0", "cards": cards}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"SYNCED {len(cards)} cards -> {OUT_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
