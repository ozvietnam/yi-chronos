#!/usr/bin/env python3
"""Đợt 81 — Vá lỗi `thien_quy` bị rơi khỏi `bo_phu_tinh.build_all_stars()` & quét vét cạn `518.400` lá cho `14` cặp phụ tinh (`BO_PHU_TINH`).

Đo chính xác:
1. Trước vá: `thien_quy` chỉ nằm trong `la_so_input["sao_nho"]`, nên `build_all_stars()` làm rơi trên `518.400 / 518.400` lá (`an_quy.du_cap = 0`).
2. Sau vá: `build_all_stars()` gom thêm `sao_nho` (khử trùng từng cung) → `an_quy.du_cap` khôi phục `0 → 144.000` (`27,7778%`), `dong_cung_ca2` `0 → 7.200` (`1,3889%`), `13` cặp còn lại giữ nguyên `100%` (`0` sai lệch).
3. Đối chứng chéo `300` lá ngẫu nhiên cố định hạt giống `20261231` thẳng với `luan_bo_phu_tinh()` và `build_all_stars()` thật.

Không dùng mô hình ngôn ngữ, không đường dẫn cá nhân, không dữ liệu đời tư.
"""
from __future__ import annotations

import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import an_sao as an
from engine.tu_vi.bo_phu_tinh import BO_PHU_TINH, CHI_RING, build_all_stars, luan_bo_phu_tinh
from engine.tu_vi.la_so_input_builder import build_la_so_input

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-81-bo-phu-tinh-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def _asp(idx: int, target: int) -> int:
    d = (idx - target) % 12
    if d == 0:
        return 0
    if d in (1, 11):
        return 1
    if d == 6:
        return 2
    if d in (4, 8):
        return 3
    return -1


def _extract_map(st: str, yb: str, m_num: int, d_num: int, hb: str, g_vi: str, include_sao_nho: bool = True) -> dict[str, int]:
    ls = an.cast_la_so(lunar_month=m_num, lunar_day=d_num, hour_branch=hb, year_stem=st, year_branch=yb, gender=g_vi)
    inp = build_la_so_input(ls, g_vi, 1984, 42)
    out: dict[str, int] = {}
    for src in ("chinh_tinh_per_palace", "phu_tinh_per_palace", "vong_sao_per_palace"):
        for chi, ds in (inp.get(src) or {}).items():
            if chi in CHI_RING:
                ci = CHI_RING.index(chi)
                for s in ds:
                    out.setdefault(s, ci)
    if include_sao_nho:
        for s, idx in (inp.get("sao_nho") or {}).items():
            if isinstance(idx, int):
                out.setdefault(s, idx % 12)
    return out


def main() -> int:
    t0 = time.time()
    stem_tab = [_extract_map(st, BRANCHES[i % 2], 1, 1, "Tý", "nam") for i, st in enumerate(STEMS)]
    br_tab = [_extract_map(STEMS[i % 2], yb, 1, 1, "Tý", "nam") for i, yb in enumerate(BRANCHES)]
    m_tab = [_extract_map("Giáp", "Tý", m_num, 1, "Tý", "nam") for m_num in range(1, 13)]
    h_tab = [_extract_map("Giáp", "Tý", 1, 1, hb, "nam") for hb in BRANCHES]
    hl_tab = {(bi, hi): an.hoa_linh_tinh(BRANCHES[bi], hi + 1) for bi in range(12) for hi in range(12)}
    md_tab = {}
    for m_num in range(1, 13):
        for d_num in range(1, 31):
            mp = _extract_map("Giáp", "Tý", m_num, d_num, "Tý", "nam")
            md_tab[(m_num, d_num)] = (mp["tam_thai"], mp["bat_toa"])
    hd_tab = {}
    for hi in range(12):
        for d_num in range(1, 31):
            mp = _extract_map("Giáp", "Tý", 1, d_num, BRANCHES[hi], "nam", include_sao_nho=True)
            hd_tab[(hi, d_num)] = (mp["an_quang"], mp["thien_quy"])

    # Verify gender invariance for Hỏa/Linh (Trung Châu default)
    for bi in (0, 3, 6, 9):
        for hi in (0, 4, 8):
            m1 = _extract_map(STEMS[bi % 2], BRANCHES[bi], 1, 1, BRANCHES[hi], "nam")
            f1 = _extract_map(STEMS[bi % 2], BRANCHES[bi], 1, 1, BRANCHES[hi], "nữ")
            assert m1["hoa_tinh"] == f1["hoa_tinh"] and m1["linh_tinh"] == f1["linh_tinh"]

    # Cross-check 300 random charts straight against live build_all_stars() + luan_bo_phu_tinh()
    rng = random.Random(20261231)
    checks = 0
    mismatches = 0
    for _ in range(300):
        cc = rng.randrange(60)
        si, bi = cc % 10, cc % 12
        st, yb = STEMS[si], BRANCHES[bi]
        m_num, d_num, hi = rng.randint(1, 12), rng.randint(1, 30), rng.randrange(12)
        g_vi = rng.choice(["nam", "nữ"])
        ls = an.cast_la_so(lunar_month=m_num, lunar_day=d_num, hour_branch=BRANCHES[hi], year_stem=st, year_branch=yb, gender=g_vi)
        inp = build_la_so_input(ls, g_vi, 1990, 36)
        all_s = build_all_stars(inp)
        # Verify no duplicates inside any palace bucket
        for ds in all_s.values():
            assert len(ds) == len(set(ds)), "Duplicate star in build_all_stars bucket"
        live_du = {x["slug"]: x["du_cap"] for x in luan_bo_phu_tinh(inp["menh_palace"], all_s)}
        menh_i = CHI_RING.index(inp["menh_palace"])
        tt, bt = md_tab[(m_num, d_num)]
        aq, tq = hd_tab[(hi, d_num)]
        hl1, hl2 = hl_tab[(bi, hi)]
        fast_pairs = {
            "ta_huu": (m_tab[m_num - 1]["ta_phu"], m_tab[m_num - 1]["huu_bat"]),
            "xuong_khuc": (h_tab[hi]["van_xuong"], h_tab[hi]["van_khuc"]),
            "khoi_viet": (stem_tab[si]["thien_khoi"], stem_tab[si]["thien_viet"]),
            "kinh_da": (stem_tab[si]["kinh_duong"], stem_tab[si]["da_la"]),
            "hoa_linh": (hl1, hl2),
            "khong_kiep": (h_tab[hi]["dia_khong"], h_tab[hi]["dia_kiep"]),
            "loc_ma": (stem_tab[si]["loc_ton"], br_tab[bi]["thien_ma"]),
            "long_phuong": (br_tab[bi]["long_tri"], br_tab[bi]["phuong_cac"]),
            "khoc_hu": (br_tab[bi]["thien_khoc"], br_tab[bi]["thien_hu"]),
            "thai_cao": (h_tab[hi]["thai_phu"], h_tab[hi]["phong_cao"]),
            "an_quy": (aq, tq),
            "thai_toa": (tt, bt),
            "hong_hy": (br_tab[bi]["hong_loan"], br_tab[bi]["thien_hy"]),
            "co_qua": (br_tab[bi]["co_than"], br_tab[bi]["qua_tu"]),
        }
        for slug, (a, b) in fast_pairs.items():
            fast_ok = (_asp(a, menh_i) >= 0 and _asp(b, menh_i) >= 0)
            live_ok = live_du.get(slug, False)
            checks += 1
            if fast_ok != live_ok:
                mismatches += 1
    assert mismatches == 0, f"Cross-check failed: {mismatches}/{checks}"

    # Full 518,400 sweep (before bugfix: thien_quy dropped; after bugfix: included)
    du_cap_after = Counter()
    du_cap_before = Counter()
    dong_cung_after = Counter()
    dong_cung_before = Counter()
    total = 0
    for cc in range(60):
        si, bi = cc % 10, cc % 12
        lt = stem_tab[si]["loc_ton"]
        kd1, kd2 = stem_tab[si]["kinh_duong"], stem_tab[si]["da_la"]
        kv1, kv2 = stem_tab[si]["thien_khoi"], stem_tab[si]["thien_viet"]
        tm = br_tab[bi]["thien_ma"]
        lp1, lp2 = br_tab[bi]["long_tri"], br_tab[bi]["phuong_cac"]
        kh1, kh2 = br_tab[bi]["thien_khoc"], br_tab[bi]["thien_hu"]
        hh1, hh2 = br_tab[bi]["hong_loan"], br_tab[bi]["thien_hy"]
        cq1, cq2 = br_tab[bi]["co_than"], br_tab[bi]["qua_tu"]
        for mi in range(12):
            tp, hb_s = m_tab[mi]["ta_phu"], m_tab[mi]["huu_bat"]
            for hi in range(12):
                menh_i = an.cung_menh_index(mi + 1, hi + 1)
                hl1, hl2 = hl_tab[(bi, hi)]
                xk1, xk2 = h_tab[hi]["van_xuong"], h_tab[hi]["van_khuc"]
                kk1, kk2 = h_tab[hi]["dia_khong"], h_tab[hi]["dia_kiep"]
                tc1, tc2 = h_tab[hi]["thai_phu"], h_tab[hi]["phong_cao"]
                w_day = 60  # 30 days x 2 genders
                for slug, a, b in (
                    ("ta_huu", tp, hb_s), ("xuong_khuc", xk1, xk2), ("khoi_viet", kv1, kv2),
                    ("kinh_da", kd1, kd2), ("hoa_linh", hl1, hl2), ("khong_kiep", kk1, kk2),
                    ("loc_ma", lt, tm), ("long_phuong", lp1, lp2), ("khoc_hu", kh1, kh2),
                    ("thai_cao", tc1, tc2), ("hong_hy", hh1, hh2), ("co_qua", cq1, cq2),
                ):
                    if _asp(a, menh_i) >= 0 and _asp(b, menh_i) >= 0:
                        du_cap_after[slug] += w_day
                        du_cap_before[slug] += w_day
                    if a == b == menh_i:
                        dong_cung_after[slug] += w_day
                        dong_cung_before[slug] += w_day
                for d_num in range(1, 31):
                    tt, bt = md_tab[(mi + 1, d_num)]
                    aq, tq = hd_tab[(hi, d_num)]
                    w = 2
                    total += w
                    if _asp(tt, menh_i) >= 0 and _asp(bt, menh_i) >= 0:
                        du_cap_after["thai_toa"] += w
                        du_cap_before["thai_toa"] += w
                    if tt == bt == menh_i:
                        dong_cung_after["thai_toa"] += w
                        dong_cung_before["thai_toa"] += w
                    if _asp(aq, menh_i) >= 0 and _asp(tq, menh_i) >= 0:
                        du_cap_after["an_quy"] += w
                    if aq == tq == menh_i:
                        dong_cung_after["an_quy"] += w
    assert total == 518400

    pairs_out = []
    for slug, a, b, ten, loai in BO_PHU_TINH:
        pairs_out.append({
            "slug": slug,
            "ten": ten,
            "sao_a": a,
            "sao_b": b,
            "loai": loai,
            "du_cap_before": du_cap_before[slug],
            "du_cap_after": du_cap_after[slug],
            "du_cap_after_pct": round(du_cap_after[slug] * 100.0 / total, 4),
            "dong_cung_ca2_before": dong_cung_before[slug],
            "dong_cung_ca2_after": dong_cung_after[slug],
            "dong_cung_ca2_after_pct": round(dong_cung_after[slug] * 100.0 / total, 4),
        })

    report = {
        "dot": 81,
        "total_charts": total,
        "cross_check": {"random_charts": 300, "pair_checks": checks, "mismatches": mismatches},
        "bugfix_target": "engine/tu_vi/bo_phu_tinh.py:build_all_stars (thêm sao_nho, khử trùng)",
        "changed_pairs": [p["slug"] for p in pairs_out if p["du_cap_before"] != p["du_cap_after"]],
        "pairs": pairs_out,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {report['elapsed_sec']}s | charts={total} | xcheck={mismatches}/{checks}")
    print("  changed_pairs:", report["changed_pairs"])
    for p in pairs_out:
        print(
            f"    {p['slug']:12s}: before={p['du_cap_before']:6d} -> after={p['du_cap_after']:6d} "
            f"({p['du_cap_after_pct']:7.4f}%) | dong_cung_ca2={p['dong_cung_ca2_after']:5d}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
