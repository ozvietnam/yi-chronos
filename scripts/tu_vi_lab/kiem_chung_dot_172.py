"""Kiểm chứng Đợt 172 (Chuyên khảo 74):
1. `sua_cung.py`: đếm dòng `dong` (`7`: `4` đặt lại cung, `3` bỏ hẳn) và `y` (`13`), kiểm `ma_dong()`.
2. `luat_van.py`: kiểm `54` luật `luat_van_han.json`, phân bố `tang` / `nang` / `hay_gap`,
   khớp sao `5` phái `_hoa_theo_can`, quét tự hại (`0/54`), và đo tỷ lệ khớp mẫu `144` lá
   (`12` Hoa Giáp đầu × `12` tháng, `day=15`, `giờ Mão`, `nam`, lưu niên `Giáp Tý` tại `mc=0`).
3. `concept_dict.py`: đối chiếu số mục thật (`686`) so với chú thích đầu tệp (`320`),
   xác nhận mục `'Tự tử'` là thuật ngữ cổ *con nuôi* và `0` dấu vết nội bộ.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from engine.tu_vi import an_sao, concept_dict, luat_van, sua_cung, tu_hoa_phai
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI, STEMS_TVI as CAN
from engine.tu_vi.la_so_input_builder import PHU_SAT_VI_TO_CANON, STAR_VI_TO_CANON, build_la_so_input
from engine.tu_vi.nguyet_do import La

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-172-sua-cung-luat-van-concept-dict.json"
_HOA_GIAP_12 = [(CAN[i % 10], CHI[i % 12]) for i in range(12)]
_SELF_HARM_RE = re.compile(
    r"tự sát|tự vẫn|tự hại|tự hủy|tự huỷ|gieo mình|nhảy sông|tự tử|quyên sinh|treo cổ|trầm mình|uống thuốc độc|\bthắt cổ\b(?!\s+chai\b)",
    re.I,
)


def audit_sua_cung() -> dict:
    bang = sua_cung._bang()
    reassigned = sum(1 for v in bang["dong"].values() if v.get("cung"))
    cleared = sum(1 for v in bang["dong"].values() if not v.get("cung"))
    return {
        "dong_count": len(bang["dong"]),
        "dong_reassigned": reassigned,
        "dong_cleared": cleared,
        "y_count": len(bang["y"]),
        "ma_dong_items": len(sua_cung.ma_dong().split(",")),
        "unused_path_import": "Path(" not in Path(sua_cung.__file__).read_text(encoding="utf-8")
        and "from pathlib import Path" in Path(sua_cung.__file__).read_text(encoding="utf-8"),
    }


def audit_luat_van() -> dict:
    rows = json.loads(luat_van.TEP.read_text(encoding="utf-8"))["y"]
    nang_counts = dict(sorted(Counter(d.get("nang", "") for d in rows).items()))
    hay_gap_counts = dict(sorted(Counter(str(bool(d.get("hay_gap"))) for d in rows).items()))
    tang_counts = {
        "+".join(k): v
        for k, v in sorted(Counter(tuple(d.get("tang", [])) for d in rows).items())
    }
    ma_map = {**PHU_SAT_VI_TO_CANON, **STAR_VI_TO_CANON}
    missing_tu_hoa = [
        f"{ph}:{can}:{h}:{sao}"
        for ph in sorted(tu_hoa_phai.PHAI)
        for can, row in tu_hoa_phai.bang_tu_hoa(ph).items()
        for h, sao in row.items()
        if sao not in ma_map
    ]
    self_harm_hits = [d["ma"] for d in rows if _SELF_HARM_RE.search(str(d.get("loi", "")))]

    rule_hits: Counter[int] = Counter()
    total = 0
    nonzero = 0
    for st, yb in _HOA_GIAP_12:
        for m in range(1, 13):
            total += 1
            ls = an_sao.cast_la_so(
                lunar_month=m, lunar_day=15, hour_branch="Mão",
                year_stem=st, year_branch=yb, gender="nam",
            )
            la = La(build_la_so_input(ls, "nam"))
            rs = luat_van.luat(la, 0, "luu_nien", "Giáp", "Tý")
            if rs:
                nonzero += 1
            for r in rs:
                rule_hits[r["ma"]] += 1

    src = Path(luat_van.__file__).read_text(encoding="utf-8")
    return {
        "rows_count": len(rows),
        "unique_ma_count": len({d["ma"] for d in rows}),
        "nang_counts": nang_counts,
        "hay_gap_counts": hay_gap_counts,
        "tang_counts": tang_counts,
        "missing_tu_hoa_stars": missing_tu_hoa,
        "self_harm_hits_count": len(self_harm_hits),
        "sample_total": total,
        "sample_scope": "12_hoa_giap_dau_x_12_thang_gio_Mao_day15_nam_luu_nien_Giap_Ty_mc0",
        "sample_nonzero_count": nonzero,
        "sample_nonzero_pct": round(100.0 * nonzero / total, 4),
        "sample_unique_rules_triggered": len(rule_hits),
        "sample_top5_rules": [{"ma": ma, "count": cnt} for ma, cnt in rule_hits.most_common(5)],
        "unused_path_import": "Path(" not in src and "from pathlib import Path" in src,
    }


def audit_concept_dict() -> dict:
    st = concept_dict.stats()
    data = concept_dict.load_concepts()
    tu_tu = concept_dict.lookup("Tự tử") or {}
    sh_keys = sorted(k for k, v in data.items() if _SELF_HARM_RE.search(json.dumps(v, ensure_ascii=False)))
    dev_keys = sorted(
        k
        for k, v in data.items()
        if "Iron Rule" in json.dumps(v, ensure_ascii=False)
        or "paradigm" in json.dumps(v, ensure_ascii=False).lower()
    )
    return {
        "docstring_claims_320": "320" in (concept_dict.__doc__ or ""),
        "actual_total": st["total"],
        "by_kind": dict(sorted(st.get("by_kind", {}).items())),
        "self_harm_regex_keys": sh_keys,
        "tu_tu_definition": tu_tu.get("definition", ""),
        "dev_token_keys_count": len(dev_keys),
    }


def main() -> None:
    result = {
        "dot": 172,
        "chuyen_khao": 74,
        "sua_cung": audit_sua_cung(),
        "luat_van": audit_luat_van(),
        "concept_dict": audit_concept_dict(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã ghi {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
