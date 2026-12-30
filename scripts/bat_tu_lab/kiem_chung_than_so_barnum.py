# -*- coding: utf-8 -*-
"""Đợt 2 — Kiểm chứng 12 tầng & chống Barnum cho Thần Số Học Pytago / Chaldean (Balliett & Cheiro PD).

- 100% tất định, 0-LLM, Zero-PII (chỉ dùng chuỗi ngày sinh lịch 1970–1979 và 120 tên tổ hợp tổng hợp).
- Đo thật với khoảng tin cậy Wilson 95% (fail-closed n < 30):
  1. Tỷ lệ lệch giữa công thức chuẩn Decoz Method A với 2 shortcut phổ biến (`digit_string`, `unit_sum`).
  2. Tỷ lệ nền (`Base Rate`) của Master Number (`11/22/33`) & Karmic Debt (`13/14/16/19`) — vạch rõ ảo giác "hiếm gặp".
  3. Tỷ lệ bất đồng giữa hệ Pythagorean và hệ Chaldean trên 120 tên tổng hợp (không chứa dữ liệu người thật).
  4. Kiểm độ khớp `Jaccard` chống văn mẫu Barnum giữa các bản đọc `reading` khác ngày sinh.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from datetime import date, timedelta
from itertools import product
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.than_so.cast import cast_than_so
from engine.than_so.method_audit import method_audit

_WILSON_Z = 1.959963984540054
_WORD_RE = re.compile(r"[a-zA-ZÀ-ỹ0-9]+")
_SYNTHETIC_FIRST = ("AN", "BINH", "CHI", "DUC", "GIA", "HOA", "KHANH", "LINH", "MINH", "NAM")
_SYNTHETIC_MID = ("THANH", "VAN", "THI", "QUOC")
_SYNTHETIC_LAST = ("LE", "HO", "DAO")
DEFAULT_OUT = PROJECT_ROOT / "docs" / "nghien-cuu-tet-2027" / "so-lieu-than-so-barnum-dot2.json"


def _wilson(hits: int, n: int) -> dict[str, Any]:
    if n < 30 or hits < 0 or hits > n:
        return {"ok": False, "hit_count": hits, "sample_size": n, "pct": None, "low": None, "high": None}
    p = hits / n
    z2 = _WILSON_Z * _WILSON_Z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    margin = (_WILSON_Z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    r = lambda x: math.floor(max(0.0, min(1.0, x)) * 10000.0 + 0.5) / 100.0
    return {"ok": True, "hit_count": hits, "sample_size": n, "pct": r(p), "low": r(center - margin), "high": r(center + margin)}


def _token_set(text: str) -> set[str]:
    return {w.lower() for w in _WORD_RE.findall(text or "") if len(w) >= 3}


def _collect_string_values(obj: Any) -> str:
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        return " ".join(_collect_string_values(v) for v in obj.values())
    if isinstance(obj, list):
        return " ".join(_collect_string_values(v) for v in obj)
    return ""


def _pairwise_jaccard(token_sets: list[set[str]]) -> dict[str, Any]:
    vals: list[float] = []
    for i in range(len(token_sets)):
        for j in range(i + 1, len(token_sets)):
            u = len(token_sets[i] | token_sets[j])
            vals.append((len(token_sets[i] & token_sets[j]) / u) if u else 0.0)
    return {
        "pairs": len(vals),
        "mean": round(sum(vals) / len(vals), 4) if vals else 0.0,
        "max": round(max(vals), 4) if vals else 0.0,
    }


def run_audit(start_year: int = 1970, years: int = 10) -> dict[str, Any]:
    d0 = date(start_year, 1, 1)
    d1 = date(start_year + years, 1, 1)
    total_days = (d1 - d0).days
    assert total_days >= 365

    lp_counts: Counter[int] = Counter()
    master_hits = 0
    karmic_hits = 0
    diverged_hits = 0
    karmic_hidden_hits = 0
    py_counts: Counter[int] = Counter()

    cur = d0
    while cur < d1:
        ma = method_audit(cur.day, cur.month, cur.year)
        dec = ma["decoz_method_a"]
        val = int(dec["value"])
        lp_counts[val] += 1
        if val in (11, 22, 33):
            master_hits += 1
        if dec.get("karmic_debt"):
            karmic_hits += 1
        if ma["diverged"]:
            diverged_hits += 1
        if ma["karmic_hidden_by_shortcut"]:
            karmic_hidden_hits += 1
        # Personal Year cho 2027 (rút đơn giản tháng + ngày + 2027 mod 9)
        py_sum = cur.month + cur.day + 2027
        while py_sum > 9:
            py_sum = sum(int(c) for c in str(py_sum))
        py_counts[py_sum] += 1
        cur += timedelta(days=1)

    # 120 tên tổ hợp tổng hợp Zero-PII đối chiếu Pythagorean vs Chaldean
    synth_names = [f"{a} {b} {c}" for a, b, c in product(_SYNTHETIC_FIRST, _SYNTHETIC_MID, _SYNTHETIC_LAST)]
    assert len(synth_names) == 120
    py_vs_ch_div = 0
    flat_name_div = 0
    for nm in synth_names:
        r_py = cast_than_so(name=nm, birth_date="1990-06-15", system="pythagorean", include_chaldean=True, target_year=2027, as_of="2027-02-06")
        r_ch = cast_than_so(name=nm, birth_date="1990-06-15", system="chaldean", include_chaldean=False, target_year=2027, as_of="2027-02-06")
        exp_py = ((r_py.get("core") or {}).get("expression") or {}).get("value")
        exp_ch = ((r_ch.get("core") or {}).get("expression") or {}).get("value")
        if exp_py != exp_ch:
            py_vs_ch_div += 1
        ma_nm = method_audit(15, 6, 1990, name=nm, system="pythagorean")
        if (ma_nm.get("expression") or {}).get("diverged"):
            flat_name_div += 1

    # Kiểm độ trùng văn bản Barnum (Jaccard) trên đúng 9 ngày sinh đủ Đường đời 1..9 (không dính Master 11/22/33)
    sample_dates = [
        "1990-01-08",  # LP 1
        "1990-08-11",  # LP 2
        "1990-01-01",  # LP 3
        "1990-01-02",  # LP 4
        "1990-01-03",  # LP 5
        "1990-01-04",  # LP 6
        "1990-01-05",  # LP 7
        "1990-01-06",  # LP 8
        "1990-01-07",  # LP 9
    ]
    sample_lps: list[int] = []
    docs_full: list[set[str]] = []
    docs_str_only: list[set[str]] = []
    docs_varied_name_str: list[set[str]] = []
    per_key_tokens: dict[str, list[set[str]]] = {
        k: [] for k in ("attitude", "personal_year", "bridges", "core", "plain_summary", "karmic_debts")
    }
    for idx, sd in enumerate(sample_dates):
        rs = cast_than_so(name="HO SO MAU", birth_date=sd, system="pythagorean", include_chaldean=True, target_year=2027, as_of="2027-02-06")
        sample_lps.append(int(rs["core"]["life_path"]["value"]))
        reading = rs.get("reading") or {}
        docs_full.append(_token_set(json.dumps(reading, ensure_ascii=False)))
        docs_str_only.append(_token_set(_collect_string_values(reading)))
        for k in per_key_tokens:
            per_key_tokens[k].append(_token_set(_collect_string_values(reading.get(k))))
        rs_var = cast_than_so(name=synth_names[idx * 11], birth_date=sd, system="pythagorean", include_chaldean=True, target_year=2027, as_of="2027-02-06")
        docs_varied_name_str.append(_token_set(_collect_string_values(rs_var.get("reading") or {})))
    assert sample_lps == list(range(1, 10)), f"Mẫu không phủ đúng LP 1..9: {sample_lps}"

    jac_full = _pairwise_jaccard(docs_full)
    jac_str = _pairwise_jaccard(docs_str_only)
    jac_var = _pairwise_jaccard(docs_varied_name_str)
    jac_per_key = {k: _pairwise_jaccard(v) for k, v in per_key_tokens.items()}

    # Phân tích tỷ lệ lệch Master/Karmic so với ngưỡng phổ biến nền (ADR-0002)
    return {
        "campaign": "TET_2027_DOT_2_THAN_SO_BARNUM",
        "license_scope": "PUBLIC-DOMAIN (Balliett & Cheiro 1897; chỉ dùng tư liệu hết hạn bản quyền trước 2026)",
        "date_range": [d0.isoformat(), (d1 - timedelta(days=1)).isoformat()],
        "total_dates": total_days,
        "life_path_distribution": {str(k): lp_counts[k] for k in sorted(lp_counts)},
        "master_number_11_22_33": _wilson(master_hits, total_days),
        "karmic_debt_13_14_16_19": _wilson(karmic_hits, total_days),
        "decoz_vs_shortcut_value_diverged": _wilson(diverged_hits, total_days),
        "karmic_hidden_by_shortcut": _wilson(karmic_hidden_hits, total_days),
        "synthetic_names_n": len(synth_names),
        "pythagorean_vs_chaldean_expression_diverged": _wilson(py_vs_ch_div, len(synth_names)),
        "decoz_per_part_vs_flat_name_diverged": _wilson(flat_name_div, len(synth_names)),
        "personal_year_2027_uniform_check": {str(k): py_counts[k] for k in sorted(py_counts)},
        "reading_jaccard_barnum_9_dates": {
            "sample_dates": sample_dates,
            "sample_life_paths": sample_lps,
            "pairs": jac_full["pairs"],
            "mean": jac_full["mean"],
            "max": jac_full["max"],
            "string_values_only": jac_str,
            "varied_names_string_values_only": jac_var,
            "per_key_string_values": jac_per_key,
            "warning_gt_0_65": jac_str["mean"] > 0.65,
            "root_cause_note_vi": (
                "Khoá JSON không phải nguyên nhân chính (full JSON và string-values-only gần nhau). "
                "Độ trùng cao chủ yếu do: (1) tên cố định 'HO SO MAU' giữ nguyên karmic_lessons/hidden_passion/tên, "
                "(2) khối tĩnh paradigm_note/cycles_hint/karmic_debts, và (3) bag-of-words set Jaccard sụp khi "
                "các vai trò (life_path, attitude, personal_year, bridges) hoán vị cùng tập văn bản nguyên mẫu."
            ),
        },
        "epistemic_note_vi": (
            "Đo thực nghiệm thuần toán (0-LLM, Zero-PII) kiểm tra tuyên bố hiếm gặp của Thần Số Học "
            "và độ bất đồng giữa công thức Decoz/shortcut cũng như hệ Pythagorean/Chaldean (TIER_A/TIER_C)."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    report = run_audit()
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not args.output.is_file() or args.output.read_text(encoding="utf-8") != text:
            print(f"[FAIL] {args.output} lệch tái lập!", file=sys.stderr)
            return 1
        print("[OK] Tái lập tất định 100% báo cáo Thần Số Học Đợt 2.")
        return 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text, encoding="utf-8")
    print(f"[DONE] {args.output} | days={report['total_dates']} | master={report['master_number_11_22_33']['pct']}% | karmic={report['karmic_debt_13_14_16_19']['pct']}% | py_vs_ch={report['pythagorean_vs_chaldean_expression_diverged']['pct']}% | jaccard_mean={report['reading_jaccard_barnum_9_dates']['mean']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
