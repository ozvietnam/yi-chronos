# -*- coding: utf-8 -*-
"""Đồng bộ các gói thẻ AST tự soi Nhân Tướng về JSON cục bộ cho trình duyệt.

Mục đích: giữ một nguồn sự thật duy nhất tại `engine/yi_wiki/packs/pack_nhan_tuong_*.json`,
giúp Phòng Tự Soi cục bộ khớp thẻ AST 100% offline (40 thẻ trạm 2D + 36 thẻ đầu 3D = 76 thẻ).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKS = (
    ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_tu_soi_mat_tay_ast.json",
    ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_tu_soi_van_thanh_ast.json",
)
FACE3D_PACKS = (ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_dau_3d_ast.json",)
OUT_FILE = ROOT / "client" / "webapp" / "src" / "data" / "nhanTuongTuSoiCards.json"
FACE3D_OUT_FILE = ROOT / "client" / "webapp" / "src" / "data" / "nhanTuongFace3dCards.json"


def _infer_station(card_id: str) -> str:
    if "-mat3d-" in card_id:
        return "face_3d"
    if "-mat-" in card_id:
        return "face"
    if "-tay-" in card_id:
        return "palm"
    if "-van-" in card_id:
        return "fp"
    if "-thanh-" in card_id:
        return "voice"
    return "general"


def _extract_cards(pack_paths: tuple[Path, ...]) -> list[dict]:
    out: list[dict] = []
    seen: set[str] = set()
    for pack_path in pack_paths:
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


def build_client_cards() -> list[dict]:
    return _extract_cards(PACKS)


def build_face3d_cards() -> list[dict]:
    return _extract_cards(FACE3D_PACKS)


def main() -> None:
    cards = build_client_cards()
    face3d_cards = build_face3d_cards()
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(
        json.dumps({"schema_version": "1.0.0", "cards": cards}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    FACE3D_OUT_FILE.write_text(
        json.dumps(
            {"schema_version": "1.0.0", "station": "face_3d", "cards": face3d_cards},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(
        f"SYNCED {len(cards)} cards -> {OUT_FILE.relative_to(ROOT)} | "
        f"{len(face3d_cards)} cards -> {FACE3D_OUT_FILE.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    main()
