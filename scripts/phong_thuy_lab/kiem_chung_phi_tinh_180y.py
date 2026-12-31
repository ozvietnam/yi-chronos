# -*- coding: utf-8 -*-
"""Đợt 164 — Chuyên khảo 02 Phong Thủy (PT4–PT5):
Giải phẫu chính xác trọn `1` Đại Tam Nguyên Cửu Vận (`1864–2043`, `180` năm × `12` tháng = **`2.160` bàn**,
**`17.280` ô ngoại vi**) của Huyền Không Phi Tinh (`engine.phong_thuy.lac_thu_phi_tinh`):
- PT4:
  - Phân bố chính xác `7` cờ phương vị (`Thái Tuế`, `Tuế Phá`, `Tam Sát`, `Ngũ Hoàng năm`,
    `Nhị Hắc năm`, `Sao đương vận`, `Nhị Ngũ giao gia`).
  - Chứng minh `180/180` năm (`100%`) đều có `1..3` tháng *Nhị Ngũ giao gia* (`40 / 40 / 100` năm),
    tổng `420/2.160` tháng (`19,44%`); số cung ngoại vi có cờ luôn nằm trong `{3, 4, 5}` (`0` tháng sạch).
  - Chứng minh `432/1.908` (`22,64%`) ô *Sao đương vận* đồng thời dính `Ngũ Hoàng` hoặc `Nhị Hắc` (Vận `2` và `5`).
- PT5:
  - Giải mã bất đối xứng `8` cung ngoại vi (`Càn 6` Tây Bắc **`55,56%`** vs `Khảm 1` & `Đoài 7` `50,00%`
    vs `5` cung còn lại `44,44%`) thông qua **số giao thoa `mod 3`** giữa `{Ngũ Hoàng, Nhị Hắc}` và
    `{Thái Tuế, Tuế Phá, Tam Sát}`, cùng bảng chi tiết `3` sự kiện *Nhị Ngũ giao gia* năm **Đinh Mùi `2027`**.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không sửa mã sản phẩm.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from engine.phong_thuy.bat_trach import verify_z2_cubed_group
from engine.phong_thuy.lac_thu_phi_tinh import PALACE_META, phi_tinh_chart, verify_lo_shu_properties

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-phong-thuy/so-lieu-phi-tinh-180y.json"
_BAD_FLAGS = frozenset({"Thái Tuế", "Tuế Phá", "Tam Sát", "Ngũ Hoàng năm", "Nhị Hắc năm", "Nhị Ngũ giao gia"})
_OUTER_PALACES = (1, 2, 3, 4, 6, 7, 8, 9)


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def run_all(*, write: bool = False) -> dict[str, Any]:
    flag_counts = Counter()
    dirty_per_chart = Counter()
    nn_events_per_year = Counter()
    by_palace_dirty = Counter()
    by_palace_overlap_25_tt = Counter()
    by_palace_flags: dict[int, Counter[str]] = {p: Counter() for p in _OUTER_PALACES}
    combos = Counter()
    charts_with_nn = 0
    y2027_nn: list[dict[str, Any]] = []
    ngu_hoang_center_years: list[int] = []

    for y in range(1864, 2044):
        if phi_tinh_chart(y, 1)["year_center_star"] == 5:
            ngu_hoang_center_years.append(y)
        nn_yr = 0
        for m in range(1, 13):
            pt = phi_tinh_chart(y, m)
            n_dirty = 0
            has_nn = False
            for cell in pt["cells"]:
                p = cell["palace"]
                if p == 5:
                    continue
                fl = set(cell["flags"])
                if fl & _BAD_FLAGS:
                    n_dirty += 1
                    by_palace_dirty[p] += 1
                if (fl & {"Ngũ Hoàng năm", "Nhị Hắc năm"}) and (fl & {"Thái Tuế", "Tuế Phá", "Tam Sát"}):
                    by_palace_overlap_25_tt[p] += 1
                for f in fl:
                    flag_counts[f] += 1
                    by_palace_flags[p][f] += 1
                if "Nhị Ngũ giao gia" in fl:
                    has_nn = True
                    nn_yr += 1
                    if y == 2027:
                        y2027_nn.append({
                            "solar_month_index": m,
                            "palace": p,
                            "quai": cell["quai"],
                            "phuong_vi": cell["phuong_vi"],
                            "year_star": cell["year_star"],
                            "month_star": cell["month_star"],
                        })
                if "Ngũ Hoàng năm" in fl and "Thái Tuế" in fl:
                    combos["Ngũ Hoàng + Thái Tuế"] += 1
                if "Ngũ Hoàng năm" in fl and "Tuế Phá" in fl:
                    combos["Ngũ Hoàng + Tuế Phá"] += 1
                if "Ngũ Hoàng năm" in fl and "Tam Sát" in fl:
                    combos["Ngũ Hoàng + Tam Sát"] += 1
                if "Ngũ Hoàng năm" in fl and "Nhị Ngũ giao gia" in fl:
                    combos["Ngũ Hoàng + Nhị Ngũ"] += 1
                if "Nhị Hắc năm" in fl and "Nhị Ngũ giao gia" in fl:
                    combos["Nhị Hắc + Nhị Ngũ"] += 1
                if "Sao đương vận" in fl and (fl & {"Ngũ Hoàng năm", "Nhị Hắc năm"}):
                    combos["Đương vận trùng 2/5"] += 1
            dirty_per_chart[n_dirty] += 1
            if has_nn:
                charts_with_nn += 1
        nn_events_per_year[nn_yr] += 1

    out: dict[str, Any] = {
        "dot": 164,
        "monograph": 2,
        "experiments": ["PT4", "PT5"],
        "zero_pii": True,
        "zero_llm": True,
        "cycle_years": [1864, 2043],
        "total_years": 180,
        "total_charts": 2160,
        "total_outer_cells": 17280,
        "lo_shu_invariants": verify_lo_shu_properties(),
        "bat_trach_z2_cubed": verify_z2_cubed_group(),
        "pt4_flag_base_rates": {
            "by_flag": {
                k: {"count": v, "pct": _pct(v, 17280)}
                for k, v in sorted(flag_counts.items(), key=lambda kv: (-kv[1], kv[0]))
            },
            "dirty_outer_palaces_per_chart": {
                str(k): {"count": v, "pct": _pct(v, 2160)}
                for k, v in sorted(dirty_per_chart.items())
            },
            "charts_with_nhi_ngu": {"count": charts_with_nn, "pct": _pct(charts_with_nn, 2160)},
            "nhi_ngu_events_per_year": {
                str(k): {"years": v, "pct": _pct(v, 180)}
                for k, v in sorted(nn_events_per_year.items())
            },
            "ngu_hoang_center_year_count": len(ngu_hoang_center_years),
            "combos": dict(sorted(combos.items())),
            "duong_van_overlap_2_5_pct": _pct(combos["Đương vận trùng 2/5"], flag_counts["Sao đương vận"]),
        },
        "pt5_palace_asymmetry_and_2027": {
            "by_palace": {
                str(p): {
                    "quai": PALACE_META[p]["quai"],
                    "phuong_vi": PALACE_META[p]["phuong_vi"],
                    "dirty_charts": by_palace_dirty[p],
                    "dirty_pct": _pct(by_palace_dirty[p], 2160),
                    "overlap_25_vs_tt_tp_ts": by_palace_overlap_25_tt[p],
                    "flags": dict(sorted(by_palace_flags[p].items())),
                }
                for p in _OUTER_PALACES
            },
            "year_2027_nhi_ngu_events": y2027_nn,
        },
    }

    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all(write=True)
    nn = res["pt4_flag_base_rates"]["charts_with_nhi_ngu"]
    can6 = res["pt5_palace_asymmetry_and_2027"]["by_palace"]["6"]
    print(f"Wrote {_OUT_JSON} | nhi_ngu={nn['count']}/2160 ({nn['pct']}%) | Can6={can6['dirty_pct']}%")
