# -*- coding: utf-8 -*-
"""Đợt 160 — Chuyên khảo 40 (TN87–TN88):
Kiểm toán thực chứng `2` mô-đun đối chiếu sống còn lại (`benh_thuoc_detector.py` & `compatibility.py`):
- TN87 (*Bệnh–Thuốc* — *Trích Thiên Tủy* chương 18 «Hữu bệnh phương vi quý»):
  - Phân bố chính xác trên toàn bộ **`518.400` bộ Bát Tự hợp lệ** (chuẩn *Ngũ Hổ Độn* & *Ngũ Thử Độn*)
    cho `4` mức đánh giá (`quý`, `trung_bình`, `khó_đoán`, `rất_hung`) và `5` loại bệnh (`Tài nhiều khắc Ấn`,
    `Quan Sát vượng + Ấn vô lực`, `Tỷ Kiếp đoạt Tài`, `Hư Phù`, `Nguyên Lưu tắc mạch`), tách rõ `có thuốc` vs `chưa thuốc`.
  - Kiểm định trên trọn **`386` dòng (`219` câu đầu)** *Trích Thiên Tủy* xem mức `quý` có thực sự tốt hơn
    `khó_đoán` và `rất_hung` hay không (`χ²`, `Fisher exact`).
- TN88 (Giải tích nền *Hợp Hôn* — `compatibility.py`):
  - Kiểm đếm chính xác **`3.600` (`60 × 60`) cặp Nạp Âm năm**, **`100` (`10 × 10`) cặp Can ngày** và
    **`144` (`12 × 12`) cặp Chi ngày (*Cung Phối*)**, tính kỳ vọng điểm chính xác của từng thành phần
    để lý giải toán học vì sao hơn `50%` cặp ngẫu nhiên đạt nhãn *«thuận / rất thuận»*.
  - Đối chiếu chéo **kỳ vọng tổng** (`+0,40` Nạp Âm + `+0,40` Nhật chủ + `0,00` Cung Phối = `+0,80` chỉ từ `3` tầng tĩnh,
    chưa cộng `3` tầng luôn không âm `ngu_hanh_dynamics` / `common_dung_than` / `spouse_check`).

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không sửa mã sản phẩm.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from scipy import stats

from engine.bat_tu.benh_thuoc_detector import detect_benh_thuoc
from engine.bat_tu.compatibility import HOP_CAN, NAP_AM_MAP, _branch_relation, _element_relation
from engine.bat_tu.constants import (
    BRANCH_ELEMENT,
    BRANCH_HIDDEN_STEMS,
    EARTHLY_BRANCHES,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
)
from engine.bat_tu.do_vuong import CAC_TRU
from engine.bat_tu.luu_nien import NGU_HO_DON
from engine.bat_tu.nguyen_ly_do import doc_bo_do

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-40.json"
_TOTAL = 518_400
_HOUR_START = (0, 2, 4, 6, 8)
_GRADES = ("quý", "trung_bình", "khó_đoán", "rất_hung")


def _pct(num: int | float, den: int | float) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pillars_full(ys: str, yb: str, ms: str, mb: str, ds: str, db: str, hs: str, hb: str) -> dict[str, dict[str, Any]]:
    pairs = ((ys, yb), (ms, mb), (ds, db), (hs, hb))
    return {
        pos: {
            "stem": s,
            "branch": b,
            "stem_element": STEM_ELEMENT[s],
            "branch_element": BRANCH_ELEMENT[b].lower(),
            "hidden_stems": list(BRANCH_HIDDEN_STEMS[b]),
        }
        for pos, (s, b) in zip(CAC_TRU, pairs)
    }


def _eval_ttt(sub: list[dict[str, Any]]) -> dict[str, Any]:
    by_grade: dict[str, dict[str, Any]] = {}
    chi2_tbl: list[list[int]] = []
    for g in _GRADES:
        xs = [r["tot"] for r in sub if r["grade"] == g]
        by_grade[g] = {"fav": sum(xs), "n": len(xs), "pct": _pct(sum(xs), len(xs))}
        if xs:
            chi2_tbl.append([sum(xs), len(xs) - sum(xs)])
    chi2_p = round(float(stats.chi2_contingency(chi2_tbl)[1]), 6)
    a = [r["tot"] for r in sub if r["grade"] == "quý"]
    b = [r["tot"] for r in sub if r["grade"] != "quý"]
    quy_p = round(float(stats.fisher_exact([[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]])[1]), 6)

    all_names = sorted({n for r in sub for n in r["names"]})
    by_benh: dict[str, dict[str, Any]] = {}
    for name in all_names:
        xs = [r["tot"] for r in sub if name in r["names"]]
        ys = [r["tot"] for r in sub if name not in r["names"]]
        fp = round(float(stats.fisher_exact([[sum(xs), len(xs) - sum(xs)], [sum(ys), len(ys) - sum(ys)]])[1]), 6)
        by_benh[name] = {
            "fav_1": sum(xs),
            "n_1": len(xs),
            "pct_1": _pct(sum(xs), len(xs)),
            "fav_0": sum(ys),
            "n_0": len(ys),
            "pct_0": _pct(sum(ys), len(ys)),
            "fisher_p": fp,
        }
    return {
        "n_rows": len(sub),
        "by_grade": by_grade,
        "grade_chi2_p": chi2_p,
        "quy_vs_rest": {
            "fav_quy": sum(a),
            "n_quy": len(a),
            "pct_quy": _pct(sum(a), len(a)),
            "fav_rest": sum(b),
            "n_rest": len(b),
            "pct_rest": _pct(sum(b), len(b)),
            "diff_pp": round(100.0 * (sum(a) / len(a) - sum(b) / len(b)), 2),
            "fisher_p": quy_p,
        },
        "by_benh": by_benh,
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    years = [(HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12]) for i in range(60)]
    days = [(HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12]) for i in range(60)]
    m_by_y = {
        yc: [
            (HEAVENLY_STEMS[(HEAVENLY_STEMS.index(NGU_HO_DON[yc]) + i) % 10], EARTHLY_BRANCHES[(2 + i) % 12])
            for i in range(12)
        ]
        for yc in HEAVENLY_STEMS
    }
    h_by_d = {
        dc: [
            (HEAVENLY_STEMS[(_HOUR_START[HEAVENLY_STEMS.index(dc) % 5] + i) % 10], EARTHLY_BRANCHES[i])
            for i in range(12)
        ]
        for dc in HEAVENLY_STEMS
    }

    # 1. Exact 518.400 sweep on live detect_benh_thuoc
    grade_cnt = Counter()
    benh_cnt = Counter()
    benh_co_thuoc = Counter()
    benh_n_dist = Counter()
    for ys, yb in years:
        for ms, mb in m_by_y[ys]:
            for ds, db in days:
                for hs, hb in h_by_d[ds]:
                    res = detect_benh_thuoc({"pillars": _pillars_full(ys, yb, ms, mb, ds, db, hs, hb)})
                    grade_cnt[res.overall_grade] += 1
                    benh_n_dist[res.benh_count] += 1
                    for b in res.benh_list:
                        benh_cnt[b.benh_name] += 1
                        if b.thuoc_present:
                            benh_co_thuoc[b.benh_name] += 1

    # 2. TTT 386 / 219
    ttt_rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for bt, _van, tot, _trich in doc_bo_do():
        parts = [x.strip().split() for x in bt.split("|")]
        (ys, yb), (ms, mb), (ds, db), (hs, hb) = parts
        res = detect_benh_thuoc({"pillars": _pillars_full(ys, yb, ms, mb, ds, db, hs, hb)})
        ttt_rows.append({
            "tot": int(tot),
            "first": bt not in seen,
            "grade": res.overall_grade,
            "names": {b.benh_name for b in res.benh_list},
        })
        seen.add(bt)

    # 3. Exact compatibility static component distributions
    na_cnt = Counter()
    na_score = 0
    for ya in years:
        ea = NAP_AM_MAP[ya]
        for yb in years:
            pol = _element_relation(ea, NAP_AM_MAP[yb])["polarity"]
            na_cnt[pol] += 1
            na_score += 2 if pol == "lành" else (-1 if pol == "căng" else 0)

    dm_cnt = Counter()
    dm_score = 0
    for sa in HEAVENLY_STEMS:
        for sb in HEAVENLY_STEMS:
            if frozenset((sa, sb)) in HOP_CAN:
                dm_cnt["hop_can"] += 1
                dm_score += 3
            else:
                pol = _element_relation(STEM_ELEMENT[sa], STEM_ELEMENT[sb])["polarity"]
                dm_cnt[pol] += 1
                dm_score += 1 if pol == "lành" else (-1 if pol == "căng" else 0)

    cp_cnt = Counter()
    cp_score = 0
    for ba in EARTHLY_BRANCHES:
        for bb in EARTHLY_BRANCHES:
            s = sum(2 if x["polarity"] == "lành" else (-2 if x["polarity"] == "căng" else 0)
                    for x in _branch_relation(ba, bb))
            cp_cnt[s] += 1
            cp_score += s

    na_mean = round(na_score / 3600, 4)
    dm_mean = round(dm_score / 100, 4)
    cp_mean = round(cp_score / 144, 4)

    out: dict[str, Any] = {
        "dot": 40,
        "wave": "Đợt 160",
        "experiments": ["TN87", "TN88"],
        "zero_pii": True,
        "zero_llm": True,
        "total_charts": _TOTAL,
        "tn87_benh_thuoc_518400": {
            "grades": {
                g: {"count": grade_cnt[g], "pct": _pct(grade_cnt[g], _TOTAL)}
                for g in _GRADES
            },
            "benh_count_per_chart": {
                str(k): {"count": v, "pct": _pct(v, _TOTAL)}
                for k, v in sorted(benh_n_dist.items())
            },
            "by_benh": {
                name: {
                    "count": cnt,
                    "pct": _pct(cnt, _TOTAL),
                    "co_thuoc": benh_co_thuoc[name],
                    "co_thuoc_pct_of_benh": _pct(benh_co_thuoc[name], cnt),
                }
                for name, cnt in sorted(benh_cnt.items(), key=lambda kv: (-kv[1], kv[0]))
            },
            "ttt_all_386": _eval_ttt(ttt_rows),
            "ttt_first_219": _eval_ttt([r for r in ttt_rows if r["first"]]),
        },
        "tn88_compatibility_exact_static": {
            "nap_am_3600": {
                "total": 3600,
                "counts": {k: {"count": na_cnt[k], "pct": _pct(na_cnt[k], 3600)} for k in ("lành", "trung-lành", "căng")},
                "mean_score_delta": na_mean,
            },
            "day_master_100": {
                "total": 100,
                "counts": {k: {"count": dm_cnt[k], "pct": _pct(dm_cnt[k], 100)} for k in ("hop_can", "lành", "trung-lành", "căng")},
                "mean_score_delta": dm_mean,
            },
            "cung_phoi_144": {
                "total": 144,
                "score_delta_counts": {str(k): {"count": v, "pct": _pct(v, 144)} for k, v in sorted(cp_cnt.items())},
                "mean_score_delta": cp_mean,
            },
            "static_3_layer_expected_score": round(na_mean + dm_mean + cp_mean, 4),
            "non_negative_extra_layers_range": [0, 4],
        },
    }

    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    result = run_all(write=True)
    g = result["tn87_benh_thuoc_518400"]["grades"]
    st = result["tn88_compatibility_exact_static"]["static_3_layer_expected_score"]
    print(f"Wrote {_OUT_JSON} | quy={g['quý']['pct']}% kho_doan={g['khó_đoán']['pct']}% rat_hung={g['rất_hung']['pct']}% | compat_static_mean={st}")
