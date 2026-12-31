#!/usr/bin/env python3
"""Kiểm định định lượng tỷ lệ nền & độ lệch cấu trúc của hai bộ hội tụ liên môn:
1. `engine/cross_paradigm/couple_sync.py` (`luan_so_doi`, 400 cặp tổng hợp 20×20).
2. `engine/cross_paradigm/trang_hoi_tu.py` (`build_trang_hoi_tu`, 48 hồ sơ × 2 cấu hình).

Chỉ dùng ngày sinh tổng hợp cố định (Zero-PII), không gọi mạng, không gọi LLM.
Chạy:
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_dinh_hoi_tu_lien_mon.py
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter
from typing import Any

from engine.bat_tu.compatibility import analyze_compatibility
from engine.cross_paradigm._common import norm as _norm
from engine.cross_paradigm.couple_sync import _NEG, _POS, _pano_net, luan_so_doi
from engine.cross_paradigm.service import _chart_of
from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu
from engine.tu_vi.phu_the import quy_luat_phu_the

AS_OF_FIXED = "2026-12-31T12:00:00"
TZ_VN = "Asia/Ho_Chi_Minh"


def _synthetic_people(n_per_gender: int = 20) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    nam_list: list[dict[str, Any]] = []
    nu_list: list[dict[str, Any]] = []
    for i in range(n_per_gender):
        y_m = 1984 + i
        m_m = (i * 5) % 12 + 1
        d_m = (i * 7) % 27 + 1
        h_m = (i * 2) % 22
        nam_list.append({
            "birth_datetime_local": f"{y_m:04d}-{m_m:02d}-{d_m:02d}T{h_m:02d}:00:00",
            "timezone": TZ_VN,
            "gender": "nam",
        })
        y_f = 1985 + i
        m_f = (i * 7 + 3) % 12 + 1
        d_f = (i * 11 + 4) % 27 + 1
        h_f = (i * 2 + 1) % 22
        nu_list.append({
            "birth_datetime_local": f"{y_f:04d}-{m_f:02d}-{d_f:02d}T{h_f:02d}:00:00",
            "timezone": TZ_VN,
            "gender": "nữ",
        })
    return nam_list, nu_list


def _is_bt_neutral_tie(bt_out: dict[str, Any] | None) -> bool:
    if not bt_out:
        return False
    label = _norm(str((bt_out.get("overall") or {}).get("label", "")))
    if any(k in label for k in _NEG) or any(k in label for k in _POS):
        return False
    inter = (bt_out.get("cung_phoi") or {}).get("interactions") or []
    cang = sum(1 for x in inter if isinstance(x, dict) and "căng" in str(x.get("polarity", "")))
    lanh = sum(1 for x in inter if isinstance(x, dict) and "lành" in str(x.get("polarity", "")))
    return cang == lanh and bool(bt_out.get("overall"))


def audit_couple_sync(n_per_gender: int = 20) -> dict[str, Any]:
    nam_p, nu_p = _synthetic_people(n_per_gender)
    nam_c = [_chart_of(p) for p in nam_p]
    nu_c = [_chart_of(p) for p in nu_p]
    nam_tv = [quy_luat_phu_the(c["la_so"]) for c in nam_c]
    nu_tv = [quy_luat_phu_the(c["la_so"]) for c in nu_c]
    nam_nets = [_pano_net(t) for t in nam_tv]
    nu_nets = [_pano_net(t) for t in nu_tv]

    scores: list[int] = []
    no_dbl_scores: list[int] = []
    diffs: list[int] = []
    concord = Counter()
    bt_dirs = Counter()
    tv_dirs = Counter()
    tv_dirs_exact = Counter()
    concord_if_strict = Counter()
    bt_neutral_tie = 0
    tv_zero_sum = 0
    flip_from_bt_only = flip_from_tv_only = flip_from_both = 0
    clamp_5 = clamp_95 = 0
    errors = 0

    for i, a in enumerate(nam_c):
        for j, b in enumerate(nu_c):
            res = luan_so_doi(person_a=a, person_b=b)
            if res["engine_errors"]:
                errors += 1
            s = res["overall_score"]
            scores.append(s)
            if s == 5:
                clamp_5 += 1
            if s == 95:
                clamp_95 += 1
            concord[res["concord"]] += 1
            bd = res["bat_tu_hop_hon"]["direction"]
            td = res["tu_vi_phu_the_cheo"]["direction"]
            bt_dirs[bd] += 1
            tv_dirs[td] += 1

            bt_raw = analyze_compatibility(a["bat_tu_state"], b["bat_tu_state"])
            is_bt_tie = _is_bt_neutral_tie(bt_raw)
            if is_bt_tie:
                bt_neutral_tie += 1
            bd_strict = "trung" if is_bt_tie else bd

            nets = [x for x in (nam_nets[i], nu_nets[j]) if x is not None]
            is_tv_zero = bool(nets) and sum(nets) == 0
            if is_tv_zero:
                tv_zero_sum += 1
                td_strict = "trung"
            elif nets:
                td_strict = "cang" if sum(nets) < 0 else "thuan"
            else:
                td_strict = td
            tv_dirs_exact[td_strict] += 1

            if bd_strict == td_strict:
                concord_if_strict["dong_tham"] += 1
            else:
                concord_if_strict["khac_hoac_trung"] += 1
                if res["concord"] == "đồng_tham":
                    if is_bt_tie and is_tv_zero:
                        flip_from_both += 1
                    elif is_bt_tie:
                        flip_from_bt_only += 1
                    elif is_tv_zero:
                        flip_from_tv_only += 1

            s_raw_no_dbl = 50 + sum(
                {"lành": 8, "căng": -8}.get(f.get("tone"), 0)
                for f in res["compatibility_factors"]
            )
            no_dbl = max(5, min(95, s_raw_no_dbl))
            no_dbl_scores.append(no_dbl)
            diffs.append(s - no_dbl)

    total = len(scores)
    ss = sorted(scores)
    ns = sorted(no_dbl_scores)
    return {
        "total_pairs": total,
        "errors": errors,
        "nam_pano_nets": nam_nets,
        "nu_pano_nets": nu_nets,
        "bt_dir": dict(sorted(bt_dirs.items())),
        "bt_neutral_tie_coerced_thuan": bt_neutral_tie,
        "bt_neutral_tie_pct": round(100.0 * bt_neutral_tie / total, 2),
        "tv_dir_live": dict(sorted(tv_dirs.items())),
        "tv_dir_strict_3class": dict(sorted(tv_dirs_exact.items())),
        "tv_zero_sum_coerced_thuan": tv_zero_sum,
        "tv_zero_sum_pct": round(100.0 * tv_zero_sum / total, 2),
        "concord_live": dict(sorted(concord.items())),
        "concord_if_strict": dict(sorted(concord_if_strict.items())),
        "false_dong_tham_breakdown": {
            "total": flip_from_bt_only + flip_from_tv_only + flip_from_both,
            "bt_neutral_tie_only": flip_from_bt_only,
            "tv_zero_sum_only": flip_from_tv_only,
            "both_neutral": flip_from_both,
        },
        "score_live": {
            "min": ss[0],
            "p10": ss[int(0.1 * total)],
            "median": statistics.median(ss),
            "mean": round(statistics.mean(ss), 2),
            "p90": ss[int(0.9 * total)],
            "max": ss[-1],
            "clamp_5": clamp_5,
            "clamp_95": clamp_95,
        },
        "score_without_3x_net": {
            "min": ns[0],
            "p10": ns[int(0.1 * total)],
            "median": statistics.median(ns),
            "mean": round(statistics.mean(ns), 2),
            "p90": ns[int(0.9 * total)],
            "max": ns[-1],
        },
        "double_count_delta": {
            "min": min(diffs),
            "mean": round(statistics.mean(diffs), 2),
            "max": max(diffs),
        },
    }


def _audit_trang_hoi_tu_mode(
    people: list[dict[str, Any]], *, facing_deg: float | None
) -> dict[str, Any]:
    denoms = Counter()
    pct_hist = Counter()
    by_school: dict[str, Counter] = {}
    ties = 0
    tie_picked_first = 0
    bt_pct_none = 0
    errors = 0

    for p in people:
        out = build_trang_hoi_tu(
            birth_datetime_local=p["birth_datetime_local"],
            gender=p["gender"],
            timezone=p["timezone"],
            facing_deg=facing_deg,
            as_of_datetime_local=AS_OF_FIXED,
        )
        if out["errors_by_school"]:
            errors += 1
        ov = out["overview"]
        denoms[ov["concordance_denominator"]] += 1
        pct_hist[str(ov["concordance_pct"])] += 1

        sd = out["school_details"]
        bt = sd.get("bat_tu") or {}
        if bt.get("self_party_pct") is None:
            bt_pct_none += 1
        basis = ov["concordance_basis_schools"]
        dirs = []
        for sch in basis:
            d = (sd.get(sch) or {}).get("direction")
            if d is None and sch == "phong_thuy":
                # hướng phong thủy không lưu trực tiếp trên school_details.phong_thuy
                d = "_phong_thuy_in_overview"
            by_school.setdefault(sch, Counter())[str(d)] += 1
            if d and d != "_phong_thuy_in_overview":
                dirs.append((sch, d))

        tempo_to_dir = {
            "Nhịp cân bằng — ưu tiên giữ đà ổn định và tối ưu từng bước.": "can_bang",
            "Nhịp bồi dưỡng — ưu tiên củng cố nền tảng, nghỉ ngơi và giảm quá tải.": "can_boi_duong",
            "Nhịp tiết giảm — ưu tiên tinh gọn đầu việc và giải phóng năng lượng dư.": "can_tiet_giam",
        }
        chosen_dir = tempo_to_dir.get(ov.get("dominant_tempo_vi", ""))
        first_dir = bt.get("direction")

        if facing_deg is None and len(dirs) >= 2:
            counts = Counter(d for _, d in dirs)
            top = counts.most_common()
            if len(top) >= 2 and top[0][1] == top[1][1]:
                ties += 1
                if chosen_dir == first_dir:
                    tie_picked_first += 1
        elif facing_deg is not None and ov["concordance_denominator"] == 3 and ov["concordance_pct"] == 33.3:
            ties += 1
            if chosen_dir == first_dir:
                tie_picked_first += 1

    total = len(people)
    return {
        "total_profiles": total,
        "facing_deg": facing_deg,
        "errors": errors,
        "denominators": dict(sorted(denoms.items())),
        "concordance_pct_hist": dict(sorted(pct_hist.items(), key=lambda kv: float(kv[0]))),
        "by_school_direction": {k: dict(sorted(v.items())) for k, v in sorted(by_school.items())},
        "bt_pct_none": bt_pct_none,
        "ties": ties,
        "ties_pct": round(100.0 * ties / total, 2),
        "ties_picked_first_school": tie_picked_first,
    }


def audit_trang_hoi_tu(n_per_gender: int = 24) -> dict[str, Any]:
    nam_p, nu_p = _synthetic_people(n_per_gender)
    people = nam_p + nu_p
    return {
        "mode_2_schools_no_facing": _audit_trang_hoi_tu_mode(people, facing_deg=None),
        "mode_3_schools_facing_180": _audit_trang_hoi_tu_mode(people, facing_deg=180.0),
    }


def main() -> int:
    report = {
        "schema": "hoi_tu_lien_mon_baseline_v1",
        "couple_sync": audit_couple_sync(20),
        "trang_hoi_tu": audit_trang_hoi_tu(24),
    }
    json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
