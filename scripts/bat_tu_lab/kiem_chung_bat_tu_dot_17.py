# -*- coding: utf-8 -*-
"""Đợt 109 — Chuyên khảo 17 (TN40–TN41):
- TN40: Đo tỷ lệ nền 3 mục đích chọn ngày Tết (`xuat_hanh`, `khai_truong`, `mo_hang`)
  trong engine/phong_thuy/tet_xuat_hanh.py trên trọn 354 ngày âm lịch Đinh Mùi 2027
  và 10 năm dương lịch 2020–2029 (3.653 ngày), kèm tỷ lệ đồng thuận `tier`.
- TN41: Kiểm định bất đối xứng 8 hướng Hỷ Thần / Tài Thần / Hạc Thần và tần suất
  đụng độ Hạc Thần trùng phương Hỷ Thần / Tài Thần trên 60 ngày Hoa Giáp và 354 ngày 2027.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from engine.phong_thuy.tet_xuat_hanh import PURPOSE_PROFILES, evaluate_tet_day

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-17.json"
_PURPOSES = tuple(PURPOSE_PROFILES.keys())


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _scan_purposes(start: date, n_days: int) -> dict[str, Any]:
    per_purpose: dict[str, dict[str, Any]] = {}
    all_tiers: list[tuple[str, ...]] = []

    by_p_tier: dict[str, list[str]] = {p: [] for p in _PURPOSES}
    for p in _PURPOSES:
        tier_cnt: Counter[str] = Counter()
        label_cnt: Counter[str] = Counter()
        scores: list[int] = []
        clean_hd_top = 0
        for i in range(n_days):
            ev = evaluate_tet_day(start + timedelta(days=i), purpose=p)
            t = str(ev["tier"])
            tier_cnt[t] += 1
            label_cnt[str(ev["label_vi"])] += 1
            scores.append(int(ev["score"]))
            by_p_tier[p].append(t)
            if ev["hoang_hac"]["is_hoang_dao"] and not ev["flags_ky"] and t == "rat_thuan":
                clean_hd_top += 1
        rat_thuan = tier_cnt.get("rat_thuan", 0)
        per_purpose[p] = {
            "label_vi": PURPOSE_PROFILES[p]["label_vi"],
            "tier_counts": dict(sorted(tier_cnt.items())),
            "tier_pcts": {k: _pct(v, n_days) for k, v in sorted(tier_cnt.items())},
            "label_counts": dict(sorted(label_cnt.items())),
            "score_min": min(scores),
            "score_max": max(scores),
            "score_mean": round(sum(scores) / n_days, 4),
            "clean_hd_rat_thuan_count": clean_hd_top,
            "clean_hd_rat_thuan_pct": _pct(clean_hd_top, n_days),
            "rat_thuan_pct": _pct(rat_thuan, n_days),
        }

    same_all3 = 0
    same_kt_mh = 0
    for i in range(n_days):
        t_tuple = tuple(by_p_tier[p][i] for p in _PURPOSES)
        all_tiers.append(t_tuple)
        if len(set(t_tuple)) == 1:
            same_all3 += 1
        if by_p_tier["khai_truong"][i] == by_p_tier["mo_hang"][i]:
            same_kt_mh += 1

    return {
        "start_date": start.isoformat(),
        "n_days": n_days,
        "purposes": per_purpose,
        "tier_agree_all3_count": same_all3,
        "tier_agree_all3_pct": _pct(same_all3, n_days),
        "tier_agree_khai_truong_mo_hang_count": same_kt_mh,
        "tier_agree_khai_truong_mo_hang_pct": _pct(same_kt_mh, n_days),
    }


def _scan_directions(start: date, n_days: int) -> dict[str, Any]:
    hy_cnt: Counter[str] = Counter()
    tai_cnt: Counter[str] = Counter()
    hac_cnt: Counter[str] = Counter()
    overlap_hy = 0
    overlap_tai = 0
    overlap_any = 0
    overlap_both_same = 0
    hac_in_heaven = 0
    overlap_note_present = 0

    for i in range(n_days):
        ev = evaluate_tet_day(start + timedelta(days=i), purpose="xuat_hanh")
        dirs = ev["directions"]
        hy = dirs["hy_than"]
        tai = dirs["tai_than"]
        hac_info = dirs["hac_than"]
        hy_cnt[hy] += 1
        tai_cnt[tai] += 1
        if hac_info.get("in_heaven"):
            hac_in_heaven += 1
            hac_dir = "Tại Thiên (lên trời)"
        else:
            hac_dir = str(hac_info.get("direction_vi"))
        hac_cnt[hac_dir] += 1

        if dirs.get("hac_than_overlap_note_vi"):
            overlap_note_present += 1
        if not hac_info.get("in_heaven"):
            hit_hy = hac_dir == hy
            hit_tai = hac_dir == tai
            if hit_hy:
                overlap_hy += 1
            if hit_tai:
                overlap_tai += 1
            if hit_hy or hit_tai:
                overlap_any += 1
            if hit_hy and hit_tai:
                overlap_both_same += 1

    return {
        "start_date": start.isoformat(),
        "n_days": n_days,
        "hy_than_counts": dict(sorted(hy_cnt.items())),
        "tai_than_counts": dict(sorted(tai_cnt.items())),
        "hac_than_counts": dict(sorted(hac_cnt.items())),
        "hac_in_heaven_days": hac_in_heaven,
        "hac_in_heaven_pct": _pct(hac_in_heaven, n_days),
        "overlap_hy_days": overlap_hy,
        "overlap_hy_pct": _pct(overlap_hy, n_days),
        "overlap_tai_days": overlap_tai,
        "overlap_tai_pct": _pct(overlap_tai, n_days),
        "overlap_any_days": overlap_any,
        "overlap_any_pct": _pct(overlap_any, n_days),
        "overlap_both_same_days": overlap_both_same,
        "overlap_note_present_days": overlap_note_present,
        "overlap_note_present_pct": _pct(overlap_note_present, n_days),
    }


def main() -> int:
    payload = {
        "dot": 17,
        "scope": "Tỷ lệ nền 3 mục đích Tết (354 ngày 2027 & 3.653 ngày 2020–2029) và bất đối xứng/đụng độ hướng Hỷ–Tài–Hạc",
        "zero_pii": True,
        "zero_llm": True,
        "tn40_purposes_2027": _scan_purposes(date(2027, 2, 6), 354),
        "tn40_purposes_10y": _scan_purposes(date(2020, 1, 1), 3653),
        "tn41_directions_60d": _scan_directions(date(2027, 2, 6), 60),
        "tn41_directions_2027": _scan_directions(date(2027, 2, 6), 354),
    }
    _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    _OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK JSON: {_OUT_JSON} ({_OUT_JSON.stat().st_size} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
