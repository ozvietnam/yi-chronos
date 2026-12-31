"""Kiểm chứng Đợt 180 (Chuyên khảo 77 — hoàn tất 100% mô-đun gốc không cấm ở `engine/tu_vi/*.py`):
1. `chinh_tinh.py`: `14` chính tinh, phân bố ngũ hành / âm–dương, số sao để trống `lac_dia`,
   và import `pathlib.Path` thừa.
2. `toan_thu_q1.py`: `289` mục `y` (`12` cung, `289/289` có `trich`, `200/289` có `dong`),
   `4` mục `khong_the_co`, `0` cụm tự hại, import `Path` thừa.
3. `toan_thu_q3_sau.py`: `60` mục `the`, `100` mục `nam` (`75` có `can`, đủ `12` chi),
   `0` cụm tự hại, lặp tay logic `_data_path.resolve_tu_vi_data()`.
4. `tan_bien.py`: `767` mục `y` trên `11` cung ngoài Mệnh, `0` cụm tự hại, import `Path` thừa.
5. `_data_path.py`: bộ giải ưu tiên `embedded_data/tu_vi/` trước `data/tu_vi/`.
"""
from __future__ import annotations

import ast
import json
import re
from collections import Counter
from pathlib import Path

from engine.tu_vi import _data_path, chinh_tinh, tan_bien, toan_thu_q1, toan_thu_q3_sau

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-180-5-mo-dun-goc-cuoi.json"
_SELF_HARM_RE = re.compile(
    r"tự sát|tự vẫn|tự hại|tự hủy|tự huỷ|gieo mình|nhảy sông|tự tử|quyên sinh|treo cổ|trầm mình|uống thuốc độc",
    re.I,
)


def _ast_path_stats(mod) -> dict:
    src = Path(mod.__file__).read_text(encoding="utf-8")
    tree = ast.parse(src)
    has_path_import = any(
        isinstance(n, ast.ImportFrom) and n.module == "pathlib" and any(a.name == "Path" for a in n.names)
        for n in ast.walk(tree)
    )
    uses_path_name = sum(1 for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == "Path")
    return {
        "has_path_import": has_path_import,
        "uses_path_name": uses_path_name,
        "uses_resolve_tu_vi_data": "resolve_tu_vi_data" in src,
        "docstring_has_adr_token": bool(re.search(r"ADR-\d+", mod.__doc__ or "")),
    }


def _count_self_harm(rows: list[dict]) -> int:
    return sum(1 for r in rows if _SELF_HARM_RE.search(json.dumps(r, ensure_ascii=False)))


def audit_chinh_tinh() -> dict:
    stars = chinh_tinh.list_chinh_tinh()
    return {
        "stars_count": len(stars),
        "ngu_hanh_counts": dict(sorted(Counter(s.ngu_hanh for s in stars).items())),
        "am_duong_counts": dict(sorted(Counter(s.am_duong for s in stars).items())),
        "empty_dac_dia_count": sum(1 for s in stars if not s.dac_dia),
        "empty_lac_dia_count": sum(1 for s in stars if not s.lac_dia),
        "populated_lac_dia_stars": [s.ten_vi for s in stars if s.lac_dia],
        "code_hygiene": _ast_path_stats(chinh_tinh),
    }


def audit_toan_thu_q1() -> dict:
    d = json.loads(toan_thu_q1.TEP.read_text(encoding="utf-8"))
    y = d["y"]
    cung_cnt = Counter(r["cung"] for r in y)
    return {
        "y_count": len(y),
        "khong_the_co_count": len(d["khong_the_co"]),
        "cung_count": len(cung_cnt),
        "menh_count": cung_cnt["menh"],
        "menh_pct": round(100.0 * cung_cnt["menh"] / len(y), 4),
        "has_trich_count": sum(1 for r in y if r.get("trich")),
        "has_dong_count": sum(1 for r in y if r.get("dong")),
        "self_harm_hits_count": _count_self_harm(y),
        "cung_distribution": dict(sorted(cung_cnt.items())),
        "code_hygiene": _ast_path_stats(toan_thu_q1),
    }


def audit_toan_thu_q3_sau() -> dict:
    d = json.loads(toan_thu_q3_sau.TEP.read_text(encoding="utf-8"))
    the, nam = d["the"], d["nam"]
    return {
        "the_count": len(the),
        "nam_count": len(nam),
        "nam_with_can_count": sum(1 for r in nam if r.get("can")),
        "nam_unique_chi_count": len({r["chi"] for r in nam}),
        "self_harm_hits_the": _count_self_harm(the),
        "self_harm_hits_nam": _count_self_harm(nam),
        "code_hygiene": _ast_path_stats(toan_thu_q3_sau),
    }


def audit_tan_bien() -> dict:
    d = json.loads(tan_bien.TEP.read_text(encoding="utf-8"))
    y = d["y"]
    cung_cnt = Counter(r["cung"] for r in y)
    # Quét chỉ-đọc số mục nhắc khóa tuần/triệt (không sửa dữ liệu)
    tuan_triet_raw_count = sum(
        1 for r in y if re.search(r"tuần|triệt", json.dumps(r.get("khi", ""), ensure_ascii=False), re.I)
    )
    return {
        "y_count": len(y),
        "cung_count": len(cung_cnt),
        "has_menh": "menh" in cung_cnt,
        "tuan_or_triet_in_khi_count": tuan_triet_raw_count,
        "self_harm_hits_count": _count_self_harm(y),
        "cung_distribution": dict(sorted(cung_cnt.items())),
        "code_hygiene": _ast_path_stats(tan_bien),
    }


def audit_data_path() -> dict:
    cands = _data_path.tu_vi_data_candidates("chinh_tinh.json")
    return {
        "candidates_count": len(cands),
        "first_dir": cands[0].parts[-3],
        "fallback_dir": cands[1].parts[-3],
        "code_hygiene": _ast_path_stats(_data_path),
    }


def main() -> None:
    out = {
        "dot": 180,
        "chuyen_khao": 77,
        "chinh_tinh": audit_chinh_tinh(),
        "toan_thu_q1": audit_toan_thu_q1(),
        "toan_thu_q3_sau": audit_toan_thu_q3_sau(),
        "tan_bien": audit_tan_bien(),
        "data_path": audit_data_path(),
    }
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
