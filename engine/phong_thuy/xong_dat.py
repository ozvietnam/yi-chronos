# -*- coding: utf-8 -*-
"""Đợt 9–11 — Xông Đất / Mở Hàng Đầu Xuân Đinh Mùi 2027 & Đo Tỷ Lệ Nền 3.600 Cặp (`0-LLM`, `PUBLIC-DOMAIN`).

Phương pháp cổ truyền (*Hiệp Kỷ Biện Phương Thư* & lệ xông đất dân gian Việt Nam, `TIER_C_HERITAGE_CONSENSUS`):
- Không lưu/đòi hỏi dữ liệu cá nhân thật (`Zero-PII`): chỉ nhận năm sinh dương lịch hoặc trụ Can–Chi 60 Hoa Giáp.
- Đánh giá khách (tuổi xông đất / mở hàng) trên **2 trục song song**:
  1. **Trục Chủ Nhà (`host`):** Thiên Can Ngũ Hợp / Tương sinh Nạp Âm / Địa Chi Lục Hợp–Tam Hợp; trừ Lục Xung / Lục Hại / Nạp Âm tương khắc.
  2. **Trục Năm Mới (`year_stem_branch`, mặc định Đinh Mùi 2027):** Thiên Can Hợp / Lục Hợp–Tam Hợp Thái Tuế; trừ Thái Tuế Xung (Sửu xung Mùi) / Lục Hại (Tý hại Mùi) / Nạp Âm năm khắc.
- **Chống ảo giác `Barnum` (`ADR-0002`):** hàm `audit_xong_dat_base_rates()` quét trọn **`60 × 60 = 3.600`** cặp `(chủ nhà × khách)` cho năm Đinh Mùi 2027 kèm khoảng tin cậy Wilson 95% (`fail-closed n < 30`) để cho biết tỷ lệ tuổi "đạt điểm cao / tránh xung" thật sự phổ biến tới đâu.
"""
from __future__ import annotations

import math
from typing import Any

from engine.bat_tu.compatibility import HOP_CAN, NAP_AM_MAP, NAP_AM_NAMES
from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
from engine.bat_tu.luu_nien import LUC_HAI, LUC_HOP, LUC_XUNG, TAM_HOP

STEMS: tuple[str, ...] = tuple(HEAVENLY_STEMS)
BRANCHES: tuple[str, ...] = tuple(EARTHLY_BRANCHES)

_EL_TITLE = {"mộc": "Mộc", "hỏa": "Hỏa", "thổ": "Thổ", "kim": "Kim", "thủy": "Thủy"}
_EL_IDX = {"Mộc": 0, "Hỏa": 1, "Thổ": 2, "Kim": 3, "Thủy": 4}
_TAM_HOP_GROUPS: tuple[frozenset[str], ...] = tuple(TAM_HOP.values())
_WILSON_Z = 1.959963984540054


def _require_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} phải là số nguyên (không phải bool/chuỗi): {value!r}")
    return value


def year_to_jiazi_index(year: int) -> int:
    """1984 = Giáp Tý (index 0); 2027 = Đinh Mùi (index 43)."""
    return (_require_int(year, "year") - 1984) % 60


def jiazi_info(index: int) -> dict[str, Any]:
    idx = _require_int(index, "index") % 60
    stem = STEMS[idx % 10]
    branch = BRANCHES[idx % 12]
    key = (stem, branch)
    nap_am = NAP_AM_NAMES[key]
    element = _EL_TITLE[NAP_AM_MAP[key]]
    return {
        "index": idx,
        "stem": stem,
        "branch": branch,
        "can_chi": f"{stem} {branch}",
        "nap_am": nap_am,
        "element": element,
    }


def _pair_score(a: dict[str, Any], b: dict[str, Any], prefix: str) -> tuple[int, list[str]]:
    """Chấm điểm tương tác giữa khách `b` đối chiếu với `a` (`host` hoặc `year`)."""
    score = 0
    notes: list[str] = []
    # Thiên can ngũ hợp
    if frozenset({a["stem"], b["stem"]}) in HOP_CAN:
        score += 2
        notes.append(f"Thiên can hợp {prefix} ({b['stem']}–{a['stem']})")
    # Địa chi: lục hợp / tam hợp / lục xung / lục hại
    br_pair = frozenset({a["branch"], b["branch"]})
    if br_pair in LUC_HOP:
        score += 3
        notes.append(f"Lục hợp {prefix} ({b['branch']}–{a['branch']})")
    elif a["branch"] != b["branch"] and any(br_pair <= g for g in _TAM_HOP_GROUPS):
        score += 2
        notes.append(f"Tam hợp {prefix} ({b['branch']}–{a['branch']})")
    if br_pair in LUC_XUNG:
        score -= 4
        notes.append(f"Lục xung {prefix} ({b['branch']}–{a['branch']})")
    elif br_pair in LUC_HAI:
        score -= 2
        notes.append(f"Lục hại {prefix} ({b['branch']}–{a['branch']})")
    # Ngũ hành Nạp Âm (b sinh a hoặc đồng hành tốt; b khắc a hoặc a khắc b trừ điểm)
    ia, ib = _EL_IDX[a["element"]], _EL_IDX[b["element"]]
    if (ib + 1) % 5 == ia:
        score += 2
        notes.append(f"Nạp âm khách sinh {prefix} ({b['element']}→{a['element']})")
    elif ia == ib:
        score += 1
        notes.append(f"Nạp âm bình hòa {prefix} ({b['element']})")
    elif (ia + 1) % 5 == ib:
        score += 1
        notes.append(f"Nạp âm {prefix} sinh khách ({a['element']}→{b['element']})")
    elif (ib + 2) % 5 == ia:
        score -= 2
        notes.append(f"Nạp âm khách khắc {prefix} ({b['element']} khắc {a['element']})")
    elif (ia + 2) % 5 == ib:
        score -= 1
        notes.append(f"Nạp âm {prefix} khắc khách ({a['element']} khắc {b['element']})")
    return score, notes


def evaluate_xong_dat_pair(host_year: int, guest_year: int, target_year: int = 2027) -> dict[str, Any]:
    """Đánh giá 1 tuổi khách xông đất / mở hàng cho chủ nhà trong năm `target_year` (chuẩn năm âm lịch)."""
    host = jiazi_info(year_to_jiazi_index(host_year))
    guest = jiazi_info(year_to_jiazi_index(guest_year))
    year_info = jiazi_info(year_to_jiazi_index(target_year))
    s_host, n_host = _pair_score(host, guest, "chủ nhà")
    s_year, n_year = _pair_score(year_info, guest, f"năm {year_info['can_chi']}")
    total = s_host + s_year
    has_clash = any("Lục xung" in n for n in (*n_host, *n_year))
    if has_clash:
        band = "nen_tranh_xung"
    elif total >= 5:
        band = "uu_tien_cao"
    elif total >= 1:
        band = "kha_hoa"
    else:
        band = "trung_binh_hoac_luu_y"
    return {
        "target_year": target_year,
        "target_can_chi": year_info["can_chi"],
        "host_year": host_year,
        "host": host,
        "guest_year": guest_year,
        "guest": guest,
        "score_host": s_host,
        "score_year": s_year,
        "total_score": total,
        "has_clash": has_clash,
        "band": band,
        "reasons": n_host + n_year,
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "license_scope": "PUBLIC-DOMAIN",
    }


def recommend_xong_dat_for_host(
    host_year: int,
    *,
    target_year: int = 2027,
    min_guest_year: int = 1955,
    max_guest_year: int = 2010,
    top_k: int = 8,
) -> dict[str, Any]:
    """Gợi ý top tuổi khách xông đất / mở hàng không dính Lục Xung, kèm cảnh báo tỷ lệ nền."""
    if min_guest_year > max_guest_year:
        raise ValueError("min_guest_year phải <= max_guest_year")
    if top_k < 0:
        raise ValueError("top_k phải >= 0")
    candidates = [
        evaluate_xong_dat_pair(host_year, gy, target_year=target_year)
        for gy in range(min_guest_year, max_guest_year + 1)
    ]
    clean = [c for c in candidates if not c["has_clash"]]
    clean.sort(key=lambda c: (-c["total_score"], -c["score_host"], -c["score_year"], c["guest_year"]))
    br = audit_xong_dat_base_rates(target_year)
    nc_pct = f"{br['no_clash']['pct']:.2f}".replace(".", ",")
    hi_pct = f"{br['bands']['uu_tien_cao']['pct']:.2f}".replace(".", ",")
    target_cc = jiazi_info(year_to_jiazi_index(target_year))["can_chi"]
    return {
        "target_year": target_year,
        "target_can_chi": target_cc,
        "host_year": host_year,
        "host": jiazi_info(year_to_jiazi_index(host_year)),
        "total_evaluated": len(candidates),
        "clean_no_clash_count": len(clean),
        "top_guests": clean[:top_k],
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "disclaimer_vi": (
            "Gợi ý theo quy ước văn hóa dân gian & Hiệp Kỷ để tham khảo chọn người vui vẻ, "
            "hòa hợp đầu năm — KHÔNG phải phán định tốt/xấu tuyệt đối. "
            f"Tỷ lệ nền 3.600 cặp (60×60) năm {target_cc} {target_year}: "
            f"{nc_pct}% không Lục Xung, {hi_pct}% đạt ưu tiên cao."
        ),
        "license_scope": "PUBLIC-DOMAIN",
    }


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


def audit_xong_dat_base_rates(target_year: int = 2027) -> dict[str, Any]:
    """Quét trọn `60 × 60 = 3.600` cặp Hoa Giáp (chủ nhà × khách) để đo tỷ lệ nền chống ảo giác Barnum."""
    # Neo 60 năm liên tiếp 1964..2023 để phủ đủ 60/60 Hoa Giáp (không trùng)
    base_years = list(range(1964, 2024))
    assert len(base_years) == 60
    total = 0
    counts: dict[str, int] = {"uu_tien_cao": 0, "kha_hoa": 0, "trung_binh_hoac_luu_y": 0, "nen_tranh_xung": 0}
    no_clash = 0
    for hy in base_years:
        for gy in base_years:
            res = evaluate_xong_dat_pair(hy, gy, target_year=target_year)
            total += 1
            counts[res["band"]] += 1
            if not res["has_clash"]:
                no_clash += 1
    assert total == 3600
    return {
        "target_year": target_year,
        "target_can_chi": jiazi_info(year_to_jiazi_index(target_year))["can_chi"],
        "total_pairs": total,
        "no_clash": _wilson(no_clash, total),
        "bands": {k: _wilson(v, total) for k, v in counts.items()},
        "license_scope": "PUBLIC-DOMAIN",
    }
