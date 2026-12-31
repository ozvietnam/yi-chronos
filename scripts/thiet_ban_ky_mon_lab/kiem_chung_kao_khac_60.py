"""Kiểm toán toàn phần 60 Hoa Giáp (và 120 cặp Can-Chi mở rộng) của phép Khảo Khắc Thiết Bản (`TB6–TB7`).

Hoàn toàn Zero-PII, 0 LLM, chỉ dùng bảng số học Hà Lạc / Lục Hào Nạp Giáp / 64 quẻ Chu Dịch.
Chạy kiểm không ghi đĩa qua `run_all(write=False)`.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

from core.hexagram import get_hexagram_by_binary
from engine.luc_hao import jingfang as jf
from engine.thiet_ban.bat_quai_lan import HAU_THIEN_TO_BITS
from engine.thiet_ban.kao_khac import (
    CHI12,
    LUU_DO_CAN,
    LUU_DO_KHON,
    cast_que_kao_khac,
    phu_mau_hao_with_source,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = ROOT / "docs" / "nghien-cuu-thiet-ban-ky-mon" / "so-lieu-kao-khac-60.json"
CAN10 = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
TRIGRAM_NAME_VI = {
    "000": "Khôn",
    "001": "Chấn",
    "010": "Khảm",
    "011": "Đoài",
    "100": "Cấn",
    "101": "Ly",
    "110": "Tốn",
    "111": "Càn",
}


def _chi2_upper_tail(chi2_stat: float, df: int) -> float:
    from scipy.stats import chi2

    return float(chi2.sf(chi2_stat, df))


def _audit_pairs(pairs: list[tuple[str, str]]) -> dict[str, Any]:
    n = len(pairs)
    odd_mod10: Counter[int] = Counter()
    even_mod10: Counter[int] = Counter()
    mod_pairs: Counter[tuple[int, int]] = Counter()
    upper_bits: Counter[str] = Counter()
    lower_bits: Counter[str] = Counter()
    hex_counts: Counter[str] = Counter()
    palace_counts: Counter[int] = Counter()
    palace_elems: Counter[str] = Counter()
    src_counts: Counter[str] = Counter()
    hien_zodiac: Counter[str] = Counter()
    phuc_zodiac: Counter[str] = Counter()
    total_zodiac: Counter[str] = Counter()
    multi_hien = 0
    multi_hien_distinct_chi = 0
    multi_phuc = 0
    phuc_pillars: list[dict[str, str]] = []

    for can, chi in pairs:
        binary, odd, even = cast_que_kao_khac(can, chi)
        odd_mod10[odd % 10] += 1
        even_mod10[even % 10] += 1
        mod_pairs[(odd % 10, even % 10)] += 1
        upper_bits[binary[:3]] += 1
        lower_bits[binary[3:]] += 1
        hex_counts[binary] += 1
        pidx, _pname, pelem = jf.palace_of(binary)
        palace_counts[pidx] += 1
        palace_elems[pelem] += 1

        pm, src = phu_mau_hao_with_source(binary)
        assert pm is not None and src is not None
        src_counts[src] += 1
        total_zodiac[pm] += 1
        if src == "hien":
            hien_zodiac[pm] += 1
            pms = [
                c
                for _pos, (_s, c) in enumerate(jf.najia_of(binary), 1)
                if jf.luc_than_of(jf.BRANCH_ELEMENT[c], pelem) == "Phụ Mẫu"
            ]
            if len(pms) >= 2:
                multi_hien += 1
                if len(set(pms)) >= 2:
                    multi_hien_distinct_chi += 1
        else:
            phuc_zodiac[pm] += 1
            phucs = [h for h in jf.hidden_lines(binary) if h.luc_than == "Phụ Mẫu"]
            if len(phucs) >= 2:
                multi_phuc += 1
            phuc_pillars.append(
                {
                    "pillar": f"{can} {chi}",
                    "hex_name_vi": get_hexagram_by_binary(binary).name_vi,
                    "binary": binary,
                    "phu_mau_chi": pm,
                }
            )

    expected = n / 12.0
    chi2_stat = sum((total_zodiac[c] - expected) ** 2 / expected for c in CHI12)
    chi2_p = _chi2_upper_tail(chi2_stat, 11)
    missing_lower = sorted(set(HAU_THIEN_TO_BITS.values()) - set(lower_bits))
    allowed_32 = {
        u + lo for u in TRIGRAM_NAME_VI for lo in sorted(lower_bits)
    }
    unreachable_in_allowed = sorted(allowed_32 - set(hex_counts))

    hien_zero = [c for c in CHI12 if hien_zodiac[c] == 0]
    total_zero = [c for c in CHI12 if total_zodiac[c] == 0]
    top3_sum = sum(total_zodiac[c] for c in ("Tỵ", "Ngọ", "Hợi"))
    zero_family_pairs = len(total_zero) ** 2

    return {
        "total_pairs": n,
        "odd_mod10": {str(k): odd_mod10[k] for k in sorted(odd_mod10)},
        "even_mod10": {str(k): even_mod10[k] for k in sorted(even_mod10)},
        "distinct_mod_pairs": len(mod_pairs),
        "upper_trigrams": {
            TRIGRAM_NAME_VI[b]: upper_bits[b] for b in sorted(TRIGRAM_NAME_VI)
        },
        "lower_trigrams": {
            TRIGRAM_NAME_VI[b]: lower_bits[b] for b in sorted(lower_bits)
        },
        "reachable_upper_count": len(upper_bits),
        "reachable_lower_count": len(lower_bits),
        "missing_lower_trigrams": [TRIGRAM_NAME_VI[b] for b in missing_lower],
        "distinct_hexagrams": len(hex_counts),
        "hexagram_coverage_pct": round(len(hex_counts) / 64.0 * 100.0, 2),
        "parity_allowed_hexagrams": len(allowed_32),
        "unreachable_within_parity_allowed": [
            {
                "binary": b,
                "name_vi": get_hexagram_by_binary(b).name_vi,
            }
            for b in unreachable_in_allowed
        ],
        "palace_elements": {
            k: palace_elems[k]
            for k in ("kim", "thổ", "mộc", "hỏa", "thủy")
            if palace_elems[k]
        },
        "missing_palace_elements": [
            k for k in ("kim", "thổ", "mộc", "hỏa", "thủy") if palace_elems[k] == 0
        ],
        "sources": {"hien": src_counts["hien"], "phuc_than": src_counts["phuc_than"]},
        "hien_zodiac": {c: hien_zodiac[c] for c in CHI12},
        "phuc_than_zodiac": {c: phuc_zodiac[c] for c in CHI12},
        "total_zodiac": {c: total_zodiac[c] for c in CHI12},
        "hien_zero_zodiac": hien_zero,
        "total_zero_zodiac": total_zero,
        "top3_ty_ngo_hoi_count": top3_sum,
        "top3_ty_ngo_hoi_pct": round(top3_sum / n * 100.0, 2),
        "uniform_expected_per_zodiac": round(expected, 2),
        "chi2_vs_uniform_df11": round(chi2_stat, 4),
        "chi2_p_value": round(chi2_p, 6),
        "random_single_parent_match_pct": round(1.0 / 12.0 * 100.0, 2),
        "random_either_parent_match_pct": round((1.0 - (11.0 / 12.0) ** 2) * 100.0, 2),
        "zero_match_parent_pairs_out_of_144": zero_family_pairs,
        "zero_match_parent_pairs_pct": round(zero_family_pairs / 144.0 * 100.0, 2),
        "multi_hien_cases": multi_hien,
        "multi_hien_distinct_chi_cases": multi_hien_distinct_chi,
        "multi_phuc_cases": multi_phuc,
        "phuc_than_pillars": phuc_pillars,
    }


def _audit_all_64_hexagrams() -> dict[str, Any]:
    src_counts: Counter[str] = Counter()
    selected_zodiac: Counter[str] = Counter()
    any_visible_zodiac: Counter[str] = Counter()

    for idx in range(64):
        binary = format(idx, "06b")
        pm, src = phu_mau_hao_with_source(binary)
        assert pm is not None and src is not None
        src_counts[src] += 1
        selected_zodiac[pm] += 1
        _pidx, _pname, pelem = jf.palace_of(binary)
        for _s, c in jf.najia_of(binary):
            if jf.luc_than_of(jf.BRANCH_ELEMENT[c], pelem) == "Phụ Mẫu":
                any_visible_zodiac[c] += 1

    return {
        "total_hexagrams": 64,
        "sources": {"hien": src_counts["hien"], "phuc_than": src_counts["phuc_than"]},
        "selected_zodiac": {c: selected_zodiac[c] for c in CHI12},
        "selected_zero_zodiac": [c for c in CHI12 if selected_zodiac[c] == 0],
        "any_visible_zodiac": {c: any_visible_zodiac[c] for c in CHI12},
        "any_visible_zero_zodiac": [c for c in CHI12 if any_visible_zodiac[c] == 0],
    }


def _audit_luu_do_tables() -> dict[str, Any]:
    can_vals = [LUU_DO_CAN[c] for c in CHI12]
    khon_vals = [LUU_DO_KHON[c] for c in CHI12]
    return {
        "can_formula": "9003 + 50 * chi_idx",
        "khon_formula": "9605 + 50 * chi_idx",
        "can_min": min(can_vals),
        "can_max": max(can_vals),
        "khon_min": min(khon_vals),
        "khon_max": max(khon_vals),
        "constant_offset_khon_minus_can": khon_vals[0] - can_vals[0],
        "all_12_offset_constant": len({k - c for c, k in zip(can_vals, khon_vals)}) == 1,
        "overlap_between_can_and_khon": bool(set(can_vals) & set(khon_vals)),
        "parity_step_all_50": (
            all(can_vals[i + 1] - can_vals[i] == 50 for i in range(11))
            and all(khon_vals[i + 1] - khon_vals[i] == 50 for i in range(11))
        ),
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    hoa_giap_60 = [(CAN10[i % 10], CHI12[i % 12]) for i in range(60)]
    all_120 = [(can, chi) for can in CAN10 for chi in CHI12]

    res60 = _audit_pairs(hoa_giap_60)
    res120 = _audit_pairs(all_120)
    res64 = _audit_all_64_hexagrams()
    luu_do = _audit_luu_do_tables()

    exact_2x_ratio = all(
        res120["total_zodiac"][c] == 2 * res60["total_zodiac"][c] for c in CHI12
    ) and res120["distinct_hexagrams"] == res60["distinct_hexagrams"]

    # Entropy (bits) của phân bố 12 con giáp trên 60 Hoa Giáp vs cực đại log2(12)
    h_obs = -sum(
        (cnt / 60.0) * math.log2(cnt / 60.0)
        for cnt in res60["total_zodiac"].values()
        if cnt > 0
    )
    h_max = math.log2(12.0)

    payload = {
        "dot": 166,
        "monograph": 4,
        "experiments": ["TB6", "TB7"],
        "zero_pii": True,
        "zero_llm": True,
        "tb6_hoa_giap_60": res60,
        "tb6_unrestricted_120_summary": {
            "total_pairs": res120["total_pairs"],
            "sources": res120["sources"],
            "distinct_hexagrams": res120["distinct_hexagrams"],
            "total_zodiac": res120["total_zodiac"],
            "total_zero_zodiac": res120["total_zero_zodiac"],
            "exact_2x_hoa_giap_60": exact_2x_ratio,
        },
        "tb6_all_64_hexagrams": res64,
        "tb6_entropy_bits": {
            "observed_60": round(h_obs, 4),
            "uniform_12_max": round(h_max, 4),
            "efficiency_pct": round(h_obs / h_max * 100.0, 2),
        },
        "tb7_luu_do_tables": luu_do,
    }
    if write:
        OUT_PATH.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return payload


if __name__ == "__main__":
    data = run_all(write=True)
    r60 = data["tb6_hoa_giap_60"]
    print(
        f"60 Hoa Giap: {r60['distinct_hexagrams']}/64 hex, "
        f"hien={r60['sources']['hien']} phuc={r60['sources']['phuc_than']}, "
        f"zero={r60['total_zero_zodiac']}, chi2={r60['chi2_vs_uniform_df11']} (p={r60['chi2_p_value']})"
    )
