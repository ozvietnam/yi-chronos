"""Đợt 143 — Chuyên khảo 62: Kiểm toán hợp nhất 4 bộ lọc an toàn ngôn từ
(`cross_school.co_benh_nang`, `cau_sach._NANG`, `bien_tap.NANG_LOI`, `toan_thu_q2._nang()` động)
trên toàn bộ 7 cổ thư `data/tu_vi/` (`4.029` mục luật).
"""

from __future__ import annotations

import collections
import json
from pathlib import Path

from engine.tu_vi.bien_tap import NANG_LOI
from engine.tu_vi.cau_sach import _NANG
from engine.tu_vi.cross_school import co_benh_nang
from engine.tu_vi.toan_thu_q2 import _nang as q2_nang

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "tu_vi"
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-143.json"
BOOKS = [
    ("tan_bien_cung.json", ("y",)),
    ("toan_thu_q1.json", ("y",)),
    ("toan_thu_q2.json", ("y",)),
    ("toan_thu_q3.json", ("y",)),
    ("toan_thu_q3_sau.json", ("the", "nam")),
    ("trung_chau_q1.json", ("y",)),
    ("ham_so_han.json", ("y",)),
]


def _extract_text(row: dict) -> str:
    parts: list[str] = []
    for k in ("loi", "viet", "trich", "nghia", "noi_dung", "text", "di_chu", "chu_giai"):
        v = row.get(k)
        if isinstance(v, str):
            parts.append(v)
        elif isinstance(v, list):
            parts.extend(x for x in v if isinstance(x, str))
    return " | ".join(parts)


def main() -> None:
    per_book: list[dict] = []
    totals = {
        "rows": 0,
        "union_of_3": 0,
        "all_3_agree": 0,
        "bn_only": 0,
        "nang_only": 0,
        "nang_loi_only": 0,
        "tagged_benh_nang": 0,
        "tagged_caught_by_union": 0,
        "tagged_missed_by_union": 0,
    }
    q2_dynamic: dict[str, int] = collections.Counter()
    q2_nang_not_dyn = 0

    for fn, keys in BOOKS:
        raw = json.loads((DATA_DIR / fn).read_text(encoding="utf-8"))
        rows = [r for k in keys for r in (raw.get(k) or [])]
        b_bn = b_ng = b_bt = b_u = b_tag = b_tu = 0
        for r in rows:
            txt = _extract_text(r)
            in_bn = co_benh_nang(txt)
            in_ng = bool(_NANG.search(txt))
            in_bt = bool(NANG_LOI.search(txt))
            u = in_bn or in_ng or in_bt
            b_bn += in_bn
            b_ng += in_ng
            b_bt += in_bt
            b_u += u
            if u:
                totals["union_of_3"] += 1
            if in_bn and in_ng and in_bt:
                totals["all_3_agree"] += 1
            if in_bn and not in_ng and not in_bt:
                totals["bn_only"] += 1
            if in_ng and not in_bn and not in_bt:
                totals["nang_only"] += 1
            if in_bt and not in_bn and not in_ng:
                totals["nang_loi_only"] += 1
            if r.get("nang") == "benh_nang":
                b_tag += 1
                b_tu += u
            if fn == "toan_thu_q2.json":
                tag = q2_nang(txt, r.get("loai", ""))
                q2_dynamic[tag or "none"] += 1
                if in_ng and not tag:
                    q2_nang_not_dyn += 1
        per_book.append({
            "file": fn,
            "rows": len(rows),
            "bn_hits": b_bn,
            "nang_hits": b_ng,
            "nang_loi_hits": b_bt,
            "union_hits": b_u,
            "tagged_benh_nang": b_tag,
            "tagged_caught_by_union": b_tu,
        })
        totals["rows"] += len(rows)
        totals["tagged_benh_nang"] += b_tag
        totals["tagged_caught_by_union"] += b_tu
    totals["tagged_missed_by_union"] = totals["tagged_benh_nang"] - totals["tagged_caught_by_union"]

    report = {
        "batch": "dot_143",
        "monograph": "62-KIEM-TOAN-HOP-NHAT-4-BO-LOC-AN-TOAN-VA-TOAN-THU-Q2-DONG.md",
        "totals": totals,
        "toan_thu_q2_dynamic": {
            "counts": dict(sorted(q2_dynamic.items())),
            "nang_regex_missed_by_dynamic": q2_nang_not_dyn,
        },
        "per_book": per_book,
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
