"""Kiểm chứng Đợt 184 (Chuyên khảo 79 — trọn bộ `engine/tu_vi/phu_the/`):
1. Quét an toàn & vệ sinh mã trên cả `7` tệp (`6` mô-đun nghiệp vụ + `__init__.py`):
   - Xác nhận `trong_cung.py:19` dùng chung định nghĩa `nen._PAIR_COMBO_MAP` (`is` = `True`, chỉ `1`
     định nghĩa duy nhất, không khai báo lặp).
   - Phát hiện chuỗi `"dễ ngoại tình"` còn sống tại `trong_cung.py:172`.
   - Phân tách rõ cụm docstring `"Iron Rule"` (`nen.py:10`) khỏi khóa API tương thích ngược
     (`iron_rule` ở `trong_cung.py:380`, `iron_rule_disclaimer` ở `nen.py`).
2. Đo tần suất kích hoạt thực tế của `quy_luat_phu_the()`:
   - Trên **`1.728` lá mẫu cố định** (`12` Hoa Giáp đầu × `12` tháng × `12` giờ, `day=15`, `nam`):
     ghi rõ `tu_tham_count = 0` nên `"dễ ngoại tình"` không xuất hiện ở lát cắt `day=15`.
   - Trên **`3.360` lá quét đa ngày** (`10` cặp can–chi × `7` ngày `1,5,10,15,20,25,30` × `4` tháng
     `1,4,7,10` × `12` giờ, `nam`): xác nhận `tu_tham_bias` **có bắn sống** chuỗi `"dễ ngoại tình"`.
3. Kiểm cấu trúc `dieu_kien.py` (`ALWAYS_APPLY=63`, `GENDER_MALE_KEYS=9`, `GENDER_FEMALE_KEYS=7`,
   `_LABEL_MAP=82`).
"""
from __future__ import annotations

import ast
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
_HOA_GIAP_10 = [(CAN[i % 10], CHI[i % 12]) for i in range(10)]
_DAYS_7 = (1, 5, 10, 15, 20, 25, 30)
_MONTHS_4 = (1, 4, 7, 10)


def _count_pair_map_defs(path: Path) -> int:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    count = 0
    for node in tree.body:
        if isinstance(node, ast.Assign):
            if any(isinstance(t, ast.Name) and t.id == "_PAIR_COMBO_MAP" for t in node.targets):
                count += 1
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and node.target.id == "_PAIR_COMBO_MAP":
                count += 1
    return count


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
            "has_iron_rule_prose": bool(re.search(r"iron rule", src, re.I)),
            "has_iron_rule_key": bool(re.search(r"[\"']iron_rule(?:_disclaimer)?[\"']", src)),
        }
    return {
        "files_count": len(files),
        "total_lines": total_lines,
        "total_self_harm_hits": total_sh,
        "pair_combo_map_len": len(nen._PAIR_COMBO_MAP),
        "pair_combo_map_shared_identity": nen._PAIR_COMBO_MAP is trong_cung._PAIR_COMBO_MAP,
        "pair_combo_map_def_count_nen": _count_pair_map_defs(pdir / "nen.py"),
        "pair_combo_map_def_count_trong_cung": _count_pair_map_defs(pdir / "trong_cung.py"),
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
    tu_tham_count = 0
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
                if tc.get("tu_tham_bias") is not None:
                    tu_tham_count += 1
                if "dễ ngoại tình" in json.dumps(tc, ensure_ascii=False).lower():
                    ngoai_tinh_fired += 1

    # Quét mở rộng đa ngày để xác nhận nhánh Tử-Tham ("dễ ngoại tình") có bắn sống
    multi_total = 0
    multi_tu_tham = 0
    multi_ngoai_tinh = 0
    for st, yb in _HOA_GIAP_10:
        for m in _MONTHS_4:
            for d in _DAYS_7:
                for hb in CHI:
                    multi_total += 1
                    ls = an_sao.cast_la_so(
                        lunar_month=m, lunar_day=d, hour_branch=hb,
                        year_stem=st, year_branch=yb, gender="nam",
                    )
                    tc = toan_canh.quy_luat_phu_the(ls)
                    tb = tc.get("tu_tham_bias")
                    if tb is not None:
                        multi_tu_tham += 1
                        if "dễ ngoại tình" in str(tb.get("ket_luan", "")).lower():
                            multi_ngoai_tinh += 1

    # Kiểm chứng 1 ca cụ thể để tái lập trực tiếp
    sample_ls = an_sao.cast_la_so(
        lunar_month=1, lunar_day=1, hour_branch="Mão",
        year_stem="Giáp", year_branch="Tý", gender="nam",
    )
    sample_tb = toan_canh.quy_luat_phu_the(sample_ls).get("tu_tham_bias") or {}

    return {
        "sample_total": total,
        "sample_scope": "12_hoa_giap_dau_x_12_thang_x_12_gio_day15_nam",
        "rule_keys_counts": {"v2": v2_len, "v3": v3_len, "v4": v4_len},
        "overall_distribution": dict(sorted(overall_cnt.items())),
        "total_rules_evaluated_seen": sorted(rule_eval_counts),
        "avg_rules_detected": round(detected_sum / total, 4),
        "avg_score_cat": round(total_cat / total, 4),
        "avg_score_hung": round(total_hung / total, 4),
        "tu_tham_count": tu_tham_count,
        "de_ngoai_tinh_fired_count": ngoai_tinh_fired,
        "de_ngoai_tinh_fired_pct": round(100.0 * ngoai_tinh_fired / total, 4),
        "multi_day_probe": {
            "sample_total": multi_total,
            "sample_scope": "10_hoa_giap_dau_x_4_thang_x_7_ngay_x_12_gio_nam",
            "tu_tham_count": multi_tu_tham,
            "de_ngoai_tinh_fired_count": multi_ngoai_tinh,
            "de_ngoai_tinh_pct_of_tu_tham": round(100.0 * multi_ngoai_tinh / multi_tu_tham, 4) if multi_tu_tham else 0.0,
            "repro_case_ket_luan": sample_tb.get("ket_luan", ""),
        },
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
