"""Kiểm chứng Đợt 184 (Chuyên khảo 79 — trọn bộ `engine/tu_vi/phu_the/`):
1. Quét an toàn & vệ sinh mã trên cả `6` mô-đun (`nen.py`, `trong_cung.py`, `lien_cung.py`,
   `toan_canh.py`, `dieu_kien.py`, `cung_lien_quan.py`): phát hiện chuỗi `"dễ ngoại tình"` còn sống
   tại `trong_cung.py:172`, `"Iron Rule #6"` ở `nen.py:10`, và trùng lặp `_PAIR_COMBO_MAP` (`24` cặp).
2. Đo tần suất kích hoạt thực tế trên **`1.728` lá mẫu** (`12` Hoa Giáp đầu × `12` tháng × `12` giờ,
   `day=15`, `nam`) của `quy_luat_phu_the()`, gồm phân bố `overall`, số quy luật đánh giá, và tần
   suất bắn trúng chuỗi `"dễ ngoại tình"`.
3. Kiểm cấu trúc `dieu_kien.py` (`ALWAYS_APPLY=63`, `GENDER_MALE_KEYS=9`, `GENDER_FEMALE_KEYS=7`,
   `_LABEL_MAP=82`) và `nen._PAIR_COMBO_MAP == trong_cung._PAIR_COMBO_MAP`.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from engine.tu_vi import an_sao
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI, STEMS_TVI as CAN
from engine.tu_vi.phu_the import dieu_kien, nen, toan_canh, trong_cung

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-184-phu-the-subpackage.json"
_SELF_HARM_RE = re.compile(
    r"tự sát|tự vẫn|tự hại|tự hủy|tự huỷ|gieo mình|nhảy sông|tự tử|quyên sinh|treo cổ|trầm mình|uống thuốc độc|tự ải|trầm hà",
    re.I,
)
_HOA_GIAP_12 = [(CAN[i % 10], CHI[i % 12]) for i in range(12)]


def audit_source_hygiene() -> dict:
    pdir = ROOT / "engine" / "tu_vi" / "phu_the"
    files = {}
    total_lines = 0
    total_sh = 0
    for p in sorted(pdir.glob("*.py")):
        src = p.read_text(encoding="utf-8")
        lines = len(src.splitlines())
        total_lines += lines
        sh = len(_SELF_HARM_RE.findall(src))
        total_sh += sh
        files[p.name] = {
            "lines": lines,
            "bytes": p.stat().st_size,
            "self_harm_hits": sh,
            "has_de_ngoai_tinh": bool(re.search(r"dễ ngoại tình", src, re.I)),
            "has_iron_rule": bool(re.search(r"iron rule", src, re.I)),
        }
    return {
        "files_count": len(files),
        "total_lines": total_lines,
        "total_self_harm_hits": total_sh,
        "pair_combo_map_len": len(nen._PAIR_COMBO_MAP),
        "pair_combo_map_duplicated_exact": nen._PAIR_COMBO_MAP == trong_cung._PAIR_COMBO_MAP,
        "dieu_kien_counts": {
            "always_apply": len(dieu_kien.ALWAYS_APPLY),
            "gender_male_keys": len(dieu_kien.GENDER_MALE_KEYS),
            "gender_female_keys": len(dieu_kien.GENDER_FEMALE_KEYS),
            "label_map": len(dieu_kien._LABEL_MAP),
        },
        "files": files,
    }


def audit_toan_canh_1728() -> dict:
    overall_cnt: Counter[str] = Counter()
    rule_eval_counts: set[int] = set()
    detected_sum = 0
    ngoai_tinh_fired = 0
    total_cat = 0
    total_hung = 0
    total = 0
    v2_len = v3_len = v4_len = 0
    for st, yb in _HOA_GIAP_12:
        for m in range(1, 13):
            for hb in CHI:
                total += 1
                ls = an_sao.cast_la_so(
                    lunar_month=m, lunar_day=15, hour_branch=hb,
                    year_stem=st, year_branch=yb, gender="nam",
                )
                tc = toan_canh.quy_luat_phu_the(ls)
                pan = tc.get("panorama_hon_nhan") or {}
                if not v2_len:
                    v2_len = len(tc.get("quy_luat_v2") or {})
                    v3_len = len(tc.get("quy_luat_v3") or {})
                    v4_len = len(tc.get("quy_luat_v4") or {})
                overall_cnt[str(pan.get("overall", "?"))] += 1
                rule_eval_counts.add(int(pan.get("total_rules_evaluated", 0)))
                detected_sum += int(pan.get("total_rules_detected", 0))
                total_cat += int(pan.get("score_cat", 0))
                total_hung += int(pan.get("score_hung", 0))
                if "dễ ngoại tình" in json.dumps(tc, ensure_ascii=False).lower():
                    ngoai_tinh_fired += 1
    return {
        "sample_total": total,
        "sample_scope": "12_hoa_giap_dau_x_12_thang_x_12_gio_day15_nam",
        "rule_keys_counts": {"v2": v2_len, "v3": v3_len, "v4": v4_len},
        "overall_distribution": dict(sorted(overall_cnt.items())),
        "total_rules_evaluated_seen": sorted(rule_eval_counts),
        "avg_rules_detected": round(detected_sum / total, 4),
        "avg_score_cat": round(total_cat / total, 4),
        "avg_score_hung": round(total_hung / total, 4),
        "de_ngoai_tinh_fired_count": ngoai_tinh_fired,
        "de_ngoai_tinh_fired_pct": round(100.0 * ngoai_tinh_fired / total, 4),
    }


def main() -> None:
    out = {
        "dot": 184,
        "chuyen_khao": 79,
        "source_hygiene": audit_source_hygiene(),
        "toan_canh_1728": audit_toan_canh_1728(),
    }
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
