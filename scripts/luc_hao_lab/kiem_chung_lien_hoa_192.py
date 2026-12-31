"""Kiểm chứng đại số & tỷ lệ nền Liên Hoa Độn Pháp: 192 trạng thái gieo tay & 384 bộ toán học."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from engine.lien_hoa.cast import cast_lien_hoa
from engine.lien_hoa.constants import TRIGRAM_ELEMENT
from engine.lien_hoa.don import check_completion, compute_don_chain
from engine.lien_hoa.khong_thoi import build_khong_thoi
from engine.lien_hoa.quai_ops import hao_side, trigram_from_num

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-luc-hao-mai-hoa-lien-hoa" / "so-lieu-lien-hoa-192.json"

_LT_ORDER = ("TA", "H", "P", "C", "Q", "T")


def _sorted_lt(cnt: Counter[str]) -> dict[str, int]:
    return {k: cnt.get(k, 0) for k in _LT_ORDER}


def _sorted_counter(cnt: Counter[str]) -> dict[str, int]:
    return dict(sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0])))


def _build_payload() -> dict[str, Any]:
    seen_seeds: set[tuple[int, int, int]] = set()
    raw_pair_total = 0

    dot_counts_192: Counter[int] = Counter()
    kts_lens_192: Counter[int] = Counter()
    completed_192: Counter[str] = Counter()
    menh_192: Counter[str] = Counter()
    truoc_192: Counter[str] = Counter()
    both_ta_192 = 0
    chu_su_all_192: Counter[str] = Counter()
    chu_su_hau_de_192: Counter[str] = Counter()
    total_kts_192 = 0
    total_hau_de_192 = 0
    parity_holds_192 = 0

    verdicts_nam: dict[str, Counter[str]] = {}
    verdicts_nu: dict[str, Counter[str]] = {}

    for r in range(1, 25):
        for l in range(1, 25):
            raw_pair_total += 1
            d_nam = cast_lien_hoa(number_right_hand=r, number_left_hand=l, gender="nam")
            td = d_nam["khong_thoi"][0]
            sig = (td["upper_num"], td["lower_num"], td["hao"])
            if sig in seen_seeds:
                continue
            seen_seeds.add(sig)
            if (sig[0] + sig[1]) % 2 == sig[2] % 2:
                parity_holds_192 += 1

            dot_counts_192[d_nam["dot_count"]] += 1
            kts_lens_192[len(d_nam["khong_thoi"])] += 1
            completed_192[str(d_nam["completed"]).lower()] += 1

            idx = 2 if td["ta_side"] == "upper" else 3
            oidx = 3 if td["ta_side"] == "upper" else 2
            ml = td["tagged"][idx]["luc_than"]
            tl = td["tagged"][oidx]["luc_than"]
            menh_192[ml] += 1
            truoc_192[tl] += 1
            if ml == "TA" and tl == "TA":
                both_ta_192 += 1

            for i, kt in enumerate(d_nam["khong_thoi"]):
                total_kts_192 += 1
                chu_su_all_192[kt["chu_su"]] += 1
                if i > 0:
                    total_hau_de_192 += 1
                    chu_su_hau_de_192[kt["chu_su"]] += 1

            for g, target in (("nam", verdicts_nam), ("nữ", verdicts_nu)):
                dg = d_nam if g == "nam" else cast_lien_hoa(number_right_hand=r, number_left_hand=l, gender="nữ")
                for dom in dg["luan_su"]["domain_readings"]:
                    target.setdefault(f"ls.{dom['domain']}", Counter())[dom["verdict"]] += 1
                for dom in dg["luan_su_deeper"]["extra_domain_readings"]:
                    target.setdefault(f"lsd.{dom['domain']}", Counter())[dom["verdict"]] += 1

    # Full mathematical (upper 1..8, lower 1..8, hao 1..6) = 384 triples
    menh_384: Counter[str] = Counter()
    truoc_384: Counter[str] = Counter()
    both_ta_384 = 0
    comp_384: Counter[str] = Counter()
    for u in range(1, 9):
        for l in range(1, 9):
            for h in range(1, 7):
                ta_side = "lower" if hao_side(h) == "upper" else "upper"
                ta_tri = trigram_from_num(u if ta_side == "upper" else l)
                ta_el = TRIGRAM_ELEMENT[ta_tri]
                td = build_khong_thoi(
                    upper_num=u,
                    lower_num=l,
                    hao=h,
                    index=1,
                    is_tien_de=True,
                    ta_reference_element=ta_el,
                    ta_reference_trigram=ta_tri,
                ).to_dict()
                idx = 2 if td["ta_side"] == "upper" else 3
                oidx = 3 if td["ta_side"] == "upper" else 2
                ml = td["tagged"][idx]["luc_than"]
                tl = td["tagged"][oidx]["luc_than"]
                menh_384[ml] += 1
                truoc_384[tl] += 1
                if ml == "TA" and tl == "TA":
                    both_ta_384 += 1
                steps = compute_don_chain(u, l, h)
                ok, at_dot = check_completion(steps, ta_side)
                comp_384[f"{str(ok).lower()}_dot_{at_dot}"] += 1

    # Verify marriage distribution identical across nam / nữ
    marriage_identical = dict(verdicts_nam["ls.marriage"]) == dict(verdicts_nu["ls.marriage"])
    all_domains_gender_identical = all(
        dict(verdicts_nam[k]) == dict(verdicts_nu[k]) for k in verdicts_nam
    )

    tq_192 = menh_192["T"] + menh_192["Q"]
    pc_192 = menh_192["P"] + menh_192["C"]
    tq_384 = menh_384["T"] + menh_384["Q"]
    pc_384 = menh_384["P"] + menh_384["C"]

    return {
        "schema_version": "dot194_lien_hoa_192_v1",
        "scope": {
            "raw_input_grid_24x24": raw_pair_total,
            "reachable_seeds": len(seen_seeds),
            "math_triples_8x8x6": 384,
            "reachable_ratio_pct": round(100.0 * len(seen_seeds) / 384, 2),
            "parity_holds_all_192": parity_holds_192 == len(seen_seeds),
        },
        "completion": {
            "reachable_192": dict(completed_192),
            "math_384_by_dot": dict(sorted(comp_384.items())),
            "dot_counts_192": {str(k): v for k, v in sorted(dot_counts_192.items())},
            "kts_lens_192": {str(k): v for k, v in sorted(kts_lens_192.items())},
            "total_kts_192": total_kts_192,
            "total_hau_de_192": total_hau_de_192,
            "mean_kts_per_spread": round(total_kts_192 / len(seen_seeds), 4),
        },
        "menh_cung_ho_quai": {
            "reachable_192": _sorted_lt(menh_192),
            "truoc_menh_192": _sorted_lt(truoc_192),
            "both_ta_192": both_ta_192,
            "math_384": _sorted_lt(menh_384),
            "truoc_menh_384": _sorted_lt(truoc_384),
            "both_ta_384": both_ta_384,
            "tq_plus_192": tq_192,
            "pc_plus_192": pc_192,
            "tq_over_pc_ratio_192": round(tq_192 / pc_192, 4),
            "tq_share_pct_192": round(100.0 * tq_192 / len(seen_seeds), 2),
            "pc_share_pct_192": round(100.0 * pc_192 / len(seen_seeds), 2),
            "tq_over_pc_ratio_384": round(tq_384 / pc_384, 4),
            "tq_share_pct_384": round(100.0 * tq_384 / 384, 2),
            "pc_share_pct_384": round(100.0 * pc_384 / 384, 2),
        },
        "chu_su_192": {
            "all_kts": _sorted_lt(chu_su_all_192),
            "hau_de_only": _sorted_lt(chu_su_hau_de_192),
            "ta_per_spread_all": round(chu_su_all_192["TA"] / len(seen_seeds), 2),
            "ta_per_spread_hau_de": round(chu_su_hau_de_192["TA"] / len(seen_seeds), 2),
            "hau_de_max_over_min_ratio": round(
                max(chu_su_hau_de_192.values()) / min(chu_su_hau_de_192.values()), 4
            ),
        },
        "domain_base_rates_192": {
            "marriage_gender_identical": marriage_identical,
            "all_domains_gender_identical": all_domains_gender_identical,
            "nam": {k: _sorted_counter(v) for k, v in sorted(verdicts_nam.items())},
            "nu": {k: _sorted_counter(v) for k, v in sorted(verdicts_nu.items())},
        },
        "dead_branches": {
            "marriage_doc_than_tu_hanh_count_192": verdicts_nam["ls.marriage"].get("Độc thân / tu hành", 0)
            + verdicts_nu["ls.marriage"].get("Độc thân / tu hành", 0),
            "reason": "khong_thoi.py chỉ gán TA cho nửa Hổ cùng phía ta_side, nên truoc_menh không bao giờ mang nhãn TA (0/192 và 0/384).",
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    payload = _build_payload()
    if write:
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run_all(write=args.write), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
