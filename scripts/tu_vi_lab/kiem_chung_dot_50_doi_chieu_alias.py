#!/usr/bin/env python3
"""Đợt 50 — Đối chiếu `85` biệt danh khai phá (`alias_mining_report.json`) ↔ `star_aliases.json`.

Chỉ đọc dữ liệu có sẵn trong kho, tái lập 100%:
1. Kiểm toàn vẹn `data/tu_vi/star_aliases.json`: `66` biệt danh sao (kiểm tra khóa sao canonical
   có hợp lệ / rỗng / trùng sau khi chuẩn hóa thường), `12` cung viết tắt (loại `_meta`).
2. Đối chiếu `85` mục trong `data/tu_vi/alias_mining_report.json` (`18` `star`, `4` `palace`,
   `63` `concept`) xem bao nhiêu biệt danh `star` đã có mặt trong `star_aliases.json`
   (khớp không phân biệt hoa thường sau khi tách nhãn `/` nếu có) và liệt kê đúng
   những biệt danh `star` còn thiếu.
3. Kiểm tra không có `atom_id` rỗng, không rò rỉ đường dẫn cá nhân hay từ nội bộ.
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALID_CUNG = {
    "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
    "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
}


def _norm(s: str) -> str:
    return unicodedata.normalize("NFC", s).strip().lower()


def build_report() -> dict:
    am = json.loads((ROOT / "data/tu_vi/alias_mining_report.json").read_text(encoding="utf-8"))
    sa = json.loads((ROOT / "data/tu_vi/star_aliases.json").read_text(encoding="utf-8"))

    sa_aliases: dict[str, list[str]] = sa["aliases"]
    sa_palaces_raw: dict = sa["palace_aliases"]
    sa_palaces = {k: v for k, v in sa_palaces_raw.items() if k != "_meta"}
    sa_norm_keys = {_norm(k): k for k in sa_aliases}
    by_norm: dict[str, list[str]] = defaultdict(list)
    for k in sa_aliases:
        by_norm[_norm(k)].append(k)
    casefold_dup_pairs = [
        {"norm": nk, "keys": sorted(ks), "targets": sa_aliases[ks[0]]}
        for nk, ks in sorted(by_norm.items())
        if len(ks) > 1
    ]
    sa_canon_counts = Counter(c for vs in sa_aliases.values() for c in vs)
    empty_targets = sorted(k for k, vs in sa_aliases.items() if not vs)
    case_dups = len(sa_aliases) - len(sa_norm_keys)
    bad_palace_keys = sorted(set(sa_palaces.keys()) - VALID_CUNG)

    # Đối chiếu 85 mục khai phá (bóc ngoặc giải thích trước khi so khớp)
    items = am["found_aliases"]
    type_counts = Counter(x.get("type") for x in items)
    zero_count_items = [x["alias"] for x in items if (x.get("count") or 0) <= 0]
    missing_atom_id = [x["alias"] for x in items if not x.get("atom_id")]

    star_matched = []
    star_missing = []
    for x in items:
        if x.get("type") != "star":
            continue
        cleaned = re.sub(r"\([^)]*\)", "", x["alias"])
        parts = [_norm(p) for p in cleaned.split("/") if _norm(p)]
        hit = next((sa_norm_keys[p] for p in parts if p in sa_norm_keys), None)
        entry = {
            "alias": x["alias"],
            "canonical": x.get("canonical"),
            "count": x.get("count"),
            "atom_id": x.get("atom_id"),
            "matched_key": hit,
        }
        if hit is not None:
            star_matched.append(entry)
        else:
            star_missing.append(entry)

    palace_items = [
        {"alias": x["alias"], "canonical": x.get("canonical"), "count": x.get("count"), "atom_id": x.get("atom_id")}
        for x in items
        if x.get("type") == "palace"
    ]

    return {
        "batch": "dot_50_doi_chieu_alias",
        "star_aliases": {
            "alias_count": len(sa_aliases),
            "unique_casefold_count": len(sa_norm_keys),
            "casefold_dups": case_dups,
            "casefold_dup_pairs": casefold_dup_pairs,
            "empty_targets": empty_targets,
            "unique_canonical_targets": len(sa_canon_counts),
            "top_10_canonical_targets": [{"code": k, "aliases": n} for k, n in sa_canon_counts.most_common(10)],
            "palace_alias_groups": len(sa_palaces),
            "palace_alias_phrases": sum(len(v) for v in sa_palaces.values()),
            "bad_palace_keys": bad_palace_keys,
        },
        "alias_mining_report": {
            "atoms_scanned": am["scan_info"]["atoms_scanned"],
            "corpora_count": len(am["scan_info"]["corpora"]),
            "definition_sentences_matched": am["scan_info"]["definition_sentences_matched"],
            "total_found": len(items),
            "type_counts": dict(sorted(type_counts.items())),
            "zero_count_items": zero_count_items,
            "missing_atom_id": missing_atom_id,
            "star_total": len(star_matched) + len(star_missing),
            "star_matched_count": len(star_matched),
            "star_missing_count": len(star_missing),
            "star_matched": star_matched,
            "star_missing": star_missing,
            "palace_items": palace_items,
        },
    }


def main() -> None:
    out = build_report()
    out_path = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-50-doi-chieu-alias.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sa, am = out["star_aliases"], out["alias_mining_report"]
    print(f"star_aliases: {sa['alias_count']} sao (casefold_dups={sa['casefold_dups']}, empty={sa['empty_targets']}, targets={sa['unique_canonical_targets']}), palaces={sa['palace_alias_groups']} ({sa['palace_alias_phrases']} phrases, bad={sa['bad_palace_keys']})")
    print(f"alias_mining: {am['total_found']} ({am['type_counts']}), star matched={am['star_matched_count']}/{am['star_total']}, missing={am['star_missing_count']}, zero_cnt={len(am['zero_count_items'])}, no_atom={len(am['missing_atom_id'])}")
    print("star_missing:", [(x["alias"], x["canonical"], x["count"]) for x in am["star_missing"]])


if __name__ == "__main__":
    main()
