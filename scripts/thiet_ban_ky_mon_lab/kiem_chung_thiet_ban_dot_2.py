# -*- coding: utf-8 -*-
"""Đợt 163 — Chuyên khảo 03 Thiết Bản (TB4–TB5):
Kiểm toán toàn vẹn đại số `khoi_so_tables.json` (hậu `#940`) và đối chiếu liên môn
*Thiết Bản Thần Số* ↔ *Bát Tự*:
- TB4:
  - Phủ đủ `750` giá trị `本命数` (`181..930`) × `2` khắc = `1.500` ô (`hex_by_khac_banmenh`: `1.499/1.500`).
  - Chứng minh `749/749` (`100%`) cặp `(初刻, 正刻)` đối cực tuyệt đối, kiểm chứng bản vá `#940` ở `正刻|700`
    (`hex_simple_by_banmenh["700"] = '临'` → `_resolve_tich_quai = '遁'`).
  - Kiểm `hex_simple_by_banmenh` (`726/750`), `offsets_by_pq_khac_cong` (`256/288` đủ `4` mục, `32/288` khuyết),
    và phủ chẵn/lẻ `1..80` của `40` chữ cái `luu_nien_by_letter_age` (`800/800` lẻ + `800/800` chẵn).
- TB5:
  - Kiểm `60/60` `NAP_AM` khớp `bat_tu.lay_cung.nap_am`.
  - Kiểm phân bố `120` ô `NGU_AM_MAP` (đều đúng `24/120 = 20,00%` mỗi ngũ âm).
  - Chứng minh định lý chênh lẻ `(2m − 3) mod 12`: `先天命数` Thiết Bản và `Cung Mệnh` Bát Tự (tr. 291)
    trùng đúng **`0/144` (`0,00%`)** cặp `(tháng × giờ)`.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không cần `wiki.sqlite3`, không sửa mã sản phẩm.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
from engine.bat_tu.lay_cung import cung_menh, nap_am
from engine.thiet_ban.lap_so import (
    CAN,
    CHI,
    NAP_AM,
    VI2CAN,
    VI2CHI,
    _TABLES_PATH,
    _TICH_QUAI_DOI,
    _ngu_am,
    _resolve_tich_quai,
    _tien_thien_menh_so,
)

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-thiet-ban-ky-mon/so-lieu-thiet-ban-dot-2.json"
_CATS = ("tinh_cach", "tai_nang", "tai_van", "huynh_de")
_THANG_CHI = ("Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu")
_EL_ZH = {"kim": "金", "mộc": "木", "thủy": "水", "hỏa": "火", "thổ": "土"}


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def run_all(*, write: bool = False) -> dict[str, Any]:
    tables = json.loads(_TABLES_PATH.read_text(encoding="utf-8"))
    by_khac = tables["hex_by_khac_banmenh"]
    simple = tables["hex_simple_by_banmenh"]
    offs = tables["offsets_by_pq_khac_cong"]
    letters = tables["ln_letter_khac_parity_sound_marker"]
    ln_tab = tables["luu_nien_by_letter_age"]

    bms = sorted({
        ((am * 5 + dl + tl) - (1 if dl + tl <= 6 else 6)) * 30 + lday
        for am in range(1, 6)
        for dl in range(1, 6)
        for tl in range(1, 6)
        for lday in range(1, 31)
    })

    # TB4.1: 749/749 complement symmetry & missing keys
    missing_khac: list[str] = []
    pair_cnt = Counter()
    sym_ok = 0
    for bm in bms:
        c = by_khac.get(f"初刻|{bm}")
        z = by_khac.get(f"正刻|{bm}")
        if not c:
            missing_khac.append(f"初刻|{bm}")
        if not z:
            missing_khac.append(f"正刻|{bm}")
        if c and z:
            assert _TICH_QUAI_DOI[c] == z
            pair_cnt[f"{c}↔{z}"] += 1
            sym_ok += 1

    # TB4.2: hex_simple comparison
    eq_chu = eq_zheng = eq_neither = 0
    missing_simple = [bm for bm in bms if str(bm) not in simple]
    for bm in bms:
        s = simple.get(str(bm))
        if s is None:
            continue
        if s == by_khac.get(f"初刻|{bm}"):
            eq_chu += 1
        elif s == by_khac.get(f"正刻|{bm}"):
            eq_zheng += 1
        else:
            eq_neither += 1

    # TB4.3: offsets completeness
    complete_4 = 0
    miss_by_cat = Counter()
    for _k, v in offs.items():
        if all(v.get(cat) for cat in _CATS):
            complete_4 += 1
        else:
            for cat in _CATS:
                if not v.get(cat):
                    miss_by_cat[cat] += 1

    # TB4.4: odd/even parity coverage of 40 letters
    odd_letters = sorted({v for k, v in letters.items() if "|奇数|" in k})
    even_letters = sorted({v for k, v in letters.items() if "|偶数|" in k})
    odd_hits = sum(1 for lt in odd_letters for a in range(1, 81, 2) if f"{lt}|{a}" in ln_tab)
    even_hits = sum(1 for lt in even_letters for a in range(2, 81, 2) if f"{lt}|{a}" in ln_tab)
    ages = {int(k.split("|")[1]) for k in ln_tab}

    # TB5: cross-school checks vs Bát Tự
    nap_am_match = sum(
        1
        for i in range(60)
        if NAP_AM[VI2CAN[HEAVENLY_STEMS[i % 10]] + VI2CHI[EARTHLY_BRANCHES[i % 12]]]
        == _EL_ZH[nap_am(HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12])["hanh"]]
    )
    ngu_am_dist = Counter(_ngu_am(cong, yc)[0] for cong in range(1, 13) for yc in CAN)
    cm_agree = sum(
        1
        for m in range(1, 13)
        for h in range(12)
        if _tien_thien_menh_so(m, CHI[h])
        == EARTHLY_BRANCHES.index(cung_menh(_THANG_CHI[m - 1], EARTHLY_BRANCHES[h], "Giáp")[1]) + 1
    )

    out: dict[str, Any] = {
        "dot": 163,
        "monograph": 3,
        "experiments": ["TB4", "TB5"],
        "zero_pii": True,
        "zero_llm": True,
        "tb4_khoi_so_tables": {
            "ban_menh_distinct": len(bms),
            "ban_menh_range": [min(bms), max(bms)],
            "hex_by_khac_total_slots": 2 * len(bms),
            "hex_by_khac_present": len(by_khac),
            "hex_by_khac_missing": missing_khac,
            "complement_pairs_verified": sym_ok,
            "complement_pair_counts": dict(sorted(pair_cnt.items())),
            "fix_940_zhengke_700": {
                "raw_simple_700": simple.get("700"),
                "chuke_700": by_khac.get("初刻|700"),
                "resolved_chuke_700": _resolve_tich_quai(tables, "初刻", 700),
                "resolved_zhengke_700": _resolve_tich_quai(tables, "正刻", 700),
            },
            "hex_simple": {
                "present": len(simple),
                "missing_count": len(missing_simple),
                "eq_chuke": eq_chu,
                "eq_chuke_pct": _pct(eq_chu, len(simple)),
                "eq_zhengke": eq_zheng,
                "eq_neither": eq_neither,
            },
            "offsets_288": {
                "total": len(offs),
                "complete_4_cats": complete_4,
                "complete_pct": _pct(complete_4, len(offs)),
                "incomplete_count": len(offs) - complete_4,
                "incomplete_pct": _pct(len(offs) - complete_4, len(offs)),
                "missing_by_cat": dict(sorted(miss_by_cat.items())),
            },
            "luu_nien_letter_age": {
                "total_entries": len(ln_tab),
                "odd_letters": len(odd_letters),
                "even_letters": len(even_letters),
                "overlap_letters": len(set(odd_letters) & set(even_letters)),
                "odd_1_79_hits": odd_hits,
                "odd_1_79_total": len(odd_letters) * 40,
                "even_2_80_hits": even_hits,
                "even_2_80_total": len(even_letters) * 40,
                "age_range": [min(ages), max(ages)],
                "missing_ages_in_range": sorted(set(range(min(ages), max(ages) + 1)) - ages),
            },
        },
        "tb5_cross_school_vs_bat_tu": {
            "nap_am_match_60": nap_am_match,
            "ngu_am_120_distribution": dict(sorted(ngu_am_dist.items())),
            "cung_menh_agree_144": cm_agree,
        },
    }

    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    r = run_all(write=True)
    tb4 = r["tb4_khoi_so_tables"]
    tb5 = r["tb5_cross_school_vs_bat_tu"]
    print(f"Wrote {_OUT_JSON} | sym={tb4['complement_pairs_verified']}/749 | offsets={tb4['offsets_288']['complete_4_cats']}/288 | cm_agree={tb5['cung_menh_agree_144']}/144")
