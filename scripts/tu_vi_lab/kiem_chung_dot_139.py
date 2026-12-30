"""Đợt 139 — Chuyên khảo 61: Kiểm toán độ phủ 2 bộ lọc an toàn tâm lý (`cau_sach._NANG` & `cross_school.co_benh_nang`)
trên toàn bộ 7 tệp cổ thư `data/tu_vi/` (`4.029` mục luật).

Không sửa dữ liệu nguyên bản cổ thư (giữ trọn trích dẫn gốc tôn trọng tác giả); chỉ đo chính xác
bao nhiêu câu được gắn nhãn `"nang": "benh_nang"`, bao nhiêu câu bị `_NANG` / `co_benh_nang` bắt,
và bao nhiêu câu cực đoan/tự hại/tù tội/phá gia lọt qua `co_benh_nang()` nếu gọi rời.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from engine.tu_vi.cau_sach import _NANG
from engine.tu_vi.cross_school import co_benh_nang

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "tu_vi"
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-139.json"

BOOKS = [
    ("tan_bien_cung.json", ("y",)),
    ("toan_thu_q1.json", ("y",)),
    ("toan_thu_q2.json", ("y",)),
    ("toan_thu_q3.json", ("y",)),
    ("toan_thu_q3_sau.json", ("the", "nam")),
    ("trung_chau_q1.json", ("y",)),
    ("ham_so_han.json", ("y",)),
]

SEVERE_SELF_HARM_OR_LEGAL = re.compile(
    r"(?<!\w)(?:tự sát|tự tử|tự hại|tự vẫn|tự ải|trầm hà|ác bệnh|ác tật|tù tội|tù đày|hình ngục|phá gia|tán gia|"
    r"đoản mệnh|bất đắc kỳ tử|chết non|yểu tử|chết yểu|bạo tử|bạo vong)(?!\w)",
    re.I,
)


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
        "tagged_benh_nang": 0,
        "tagged_caught_by_bn": 0,
        "tagged_caught_by_nang": 0,
        "nang_hits": 0,
        "bn_hits": 0,
        "nang_only_not_bn": 0,
        "extra_severe_missed_by_bn": 0,
        "self_harm_keyword_hits": 0,
    }
    self_harm_re = re.compile(r"(?<!\w)(?:tự sát|tự tử|tự hại|tự vẫn|tự ải|trầm hà)(?!\w)", re.I)

    for fn, keys in BOOKS:
        raw = json.loads((DATA_DIR / fn).read_text(encoding="utf-8"))
        rows: list[dict] = []
        for k in keys:
            rows.extend(raw.get(k) or [])

        b_rows = len(rows)
        b_tagged = b_tagged_bn = b_tagged_nang = 0
        b_nang = b_bn = b_nang_only = b_extra_miss = b_sh = 0
        for r in rows:
            txt = _extract_text(r)
            in_nang = bool(_NANG.search(txt))
            in_bn = co_benh_nang(txt)
            in_extra = bool(SEVERE_SELF_HARM_OR_LEGAL.search(txt))
            in_sh = bool(self_harm_re.search(txt))
            if in_nang:
                b_nang += 1
            if in_bn:
                b_bn += 1
            if in_nang and not in_bn:
                b_nang_only += 1
            if in_extra and not in_bn:
                b_extra_miss += 1
            if in_sh:
                b_sh += 1
            if r.get("nang") == "benh_nang":
                b_tagged += 1
                if in_bn:
                    b_tagged_bn += 1
                if in_nang:
                    b_tagged_nang += 1

        per_book.append({
            "file": fn,
            "rows": b_rows,
            "tagged_benh_nang": b_tagged,
            "tagged_caught_by_bn": b_tagged_bn,
            "tagged_caught_by_nang": b_tagged_nang,
            "nang_hits": b_nang,
            "nang_pct": round(100.0 * b_nang / max(1, b_rows), 2),
            "bn_hits": b_bn,
            "bn_pct": round(100.0 * b_bn / max(1, b_rows), 2),
            "nang_only_not_bn": b_nang_only,
            "extra_severe_missed_by_bn": b_extra_miss,
            "self_harm_keyword_hits": b_sh,
        })
        totals["rows"] += b_rows
        totals["tagged_benh_nang"] += b_tagged
        totals["tagged_caught_by_bn"] += b_tagged_bn
        totals["tagged_caught_by_nang"] += b_tagged_nang
        totals["nang_hits"] += b_nang
        totals["bn_hits"] += b_bn
        totals["nang_only_not_bn"] += b_nang_only
        totals["extra_severe_missed_by_bn"] += b_extra_miss
        totals["self_harm_keyword_hits"] += b_sh

    report = {
        "batch": "dot_139",
        "monograph": "61-KIEM-TOAN-BO-LOC-AN-TOAN-CAU-SACH-VA-CROSS-SCHOOL-7-CO-THU.md",
        "totals": totals,
        "per_book": per_book,
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
