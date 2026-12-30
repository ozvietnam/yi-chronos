#!/usr/bin/env python3
"""Đợt 85 — Kiểm chứng vét cạn `518.400` lá cho *Lưu Niên & Vận 12 Tháng Đón Tết `2027` (Đinh Mùi)* (`luu_nien_12_thang.py`).

Đo chính xác (0-LLM, Zero-PII, không đường dẫn cá nhân):
1. Xác nhận ngày mùng 1 Tết `2027` (Đinh Mùi, có/không tháng nhuận) và `12` can chi tháng qua `month_can_chi("Đinh", m)`.
2. Bất biến `thang_gieng` (`m=1`) trên `518.400` lá: do `Đinh Mùi` là năm Âm chi, tháng Giêng chỉ rơi vào `6` cung lẻ (`0%` ở `Mệnh` và `5` cung chẵn).
3. Tỷ lệ nền **`loc_dong_cung` / `ky_dong_cung`** trong `12` tháng năm `2027` trên đủ **`518.400` lá × `5` bảng Tứ Hóa** (đặc biệt tách riêng sự khác biệt của `Canh` — tháng `9` — vì `Lộc` giống nhau 100% ở cả 5 phái, chỉ `Kỵ` ở can `Canh` rẽ nhánh!).
4. Đo độ đa dạng chống Barnum (Jaccard) trên `36` lá tổng hợp đều (`12` tháng × `3` giờ) bằng chính `measure_jaccard_diversity()` và đối chứng chéo `12` lá với `tinh_luu_nien_12_thang_tet()`.
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import an_sao as an
from engine.tu_vi.luu_nguyet import month_can_chi
from engine.tu_vi.luu_nien_12_thang import (
    _scan_lunar_year_meta,
    measure_jaccard_diversity,
    tinh_luu_nien_12_thang_tet,
)
from engine.tu_vi.tu_hoa_phai import PHAI, bang_tu_hoa

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-85-tet-2027-luu-nien-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
PALACE_ORDER = [
    "Mệnh", "Huynh Đệ", "Phu Thê", "Tử Tức", "Tài Bạch", "Tật Ách",
    "Thiên Di", "Nô Bộc", "Quan Lộc", "Điền Trạch", "Phúc Đức", "Phụ Mẫu",
]
PHAI_LIST = tuple(PHAI.keys())


def main() -> int:
    t0 = time.time()
    year_2027 = _scan_lunar_year_meta(2027)
    ln_stem, ln_branch = STEMS[(2027 - 1984) % 10], BRANCHES[(2027 - 1984) % 12]
    assert (ln_stem, ln_branch) == ("Đinh", "Mùi")
    ln_idx = BRANCHES.index(ln_branch)

    month_cc = [month_can_chi(ln_stem, m) for m in range(1, 13)]
    month_stems = [s for s, _ in month_cc]

    # Precompute 14 main stars + ta_phu/huu_bat/van_xuong/van_khuc (all Tu Hoa target stars)
    # Verify all Tu Hoa targets across 5 schools are in {14 main} U {ta_phu, huu_bat, van_xuong, van_khuc}
    tv_14 = [an.place_14_chinh_tinh(tv) for tv in range(12)]
    all_targets = {
        bang_tu_hoa(p)[st][h]
        for p in PHAI_LIST
        for st in STEMS
        for h in ("Lộc", "Quyền", "Khoa", "Kỵ")
    }
    aux_names = {"Tả Phù", "Tả Phụ", "Hữu Bật", "Văn Xương", "Văn Khúc"}
    assert all_targets <= (set(tv_14[0].keys()) | aux_names), f"Unexpected target: {all_targets - set(tv_14[0].keys()) - aux_names}"

    # Verify annual 2027 Đinh Tu Hoa invariance
    year_hoa = {
        p: {h: bang_tu_hoa(p)["Đinh"][h] for h in ("Lộc", "Quyền", "Khoa", "Kỵ")}
        for p in PHAI_LIST
    }
    assert len({tuple(sorted(v.items())) for v in year_hoa.values()}) == 1

    # Sweep all 518,400 charts (259,200 x 2 genders; neither ln nor month Tu Hoa depends on gender)
    thang_gieng_palaces = Counter()
    loc_hits_ge1 = {p: 0 for p in PHAI_LIST}
    ky_hits_ge1 = {p: 0 for p in PHAI_LIST}
    loc_hist = {p: Counter() for p in PHAI_LIST}
    ky_hist = {p: Counter() for p in PHAI_LIST}
    ky_by_month = {p: [0] * 12 for p in PHAI_LIST}
    loc_by_month = {p: [0] * 12 for p in PHAI_LIST}

    bang_map = {p: bang_tu_hoa(p) for p in PHAI_LIST}
    target_lk = {
        p: [(bang_map[p][ms]["Lộc"], bang_map[p][ms]["Kỵ"]) for ms in month_stems]
        for p in PHAI_LIST
    }

    total_charts = 0
    for si in range(10):
        st = STEMS[si]
        for m_num in range(1, 13):
            tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
            for hi in range(12):
                menh_i = an.cung_menh_index(m_num, hi + 1)
                cuc = an.cuc_so(st, BRANCHES[menh_i])
                vx_i, vk_i = an.van_xuong(hi + 1), an.van_khuc(hi + 1)
                tg_idx = (ln_idx - (m_num - 1) + hi) % 12
                tg_pal = PALACE_ORDER[(menh_i - tg_idx) % 12]
                w_base = 12  # 6 year branches per stem x 2 genders
                thang_gieng_palaces[tg_pal] += w_base * 30
                aux_pos = {
                    "Tả Phù": tp_i, "Tả Phụ": tp_i, "Hữu Bật": hb_i,
                    "Văn Xương": vx_i, "Văn Khúc": vk_i,
                }
                for d_num in range(1, 31):
                    tv_i = an.tu_vi_position(cuc, d_num)
                    t14 = tv_14[tv_i]
                    total_charts += w_base
                    for p in PHAI_LIST:
                        lc = 0
                        kc = 0
                        t_lk = target_lk[p]
                        for m_i in range(12):
                            m_br_i = (tg_idx + m_i) % 12
                            loc_s, ky_s = t_lk[m_i]
                            loc_i = t14.get(loc_s, aux_pos.get(loc_s, -1))
                            ky_i = t14.get(ky_s, aux_pos.get(ky_s, -1))
                            if loc_i == m_br_i:
                                lc += 1
                                loc_by_month[p][m_i] += w_base
                            if ky_i == m_br_i:
                                kc += 1
                                ky_by_month[p][m_i] += w_base
                        if lc > 0:
                            loc_hits_ge1[p] += w_base
                        if kc > 0:
                            ky_hits_ge1[p] += w_base
                        loc_hist[p][lc] += w_base
                        ky_hist[p][kc] += w_base
    assert total_charts == 518400

    # Cross-check 12 synthetic profiles (year 1990-1999 placeholders, zero personal DOBs)
    # against live tinh_luu_nien_12_thang_tet() AND verify auxiliary star names
    synth_profiles = [
        (f"199{m % 10}-{m:02d}-15T{h:02d}:30:00", "nam" if (m + h) % 2 == 0 else "nữ")
        for m in range(1, 13)
        for h in (2, 10, 18)
    ]
    xcheck_mismatches = 0
    for bdt, g_vi in synth_profiles[:12]:
        res = tinh_luu_nien_12_thang_tet(birth_datetime_local=bdt, gender=g_vi, nam_am_lich=2027, tu_hoa_phai="mac_dinh")
        lg = res["la_so_goc"]
        st_l = lg["can_chi_nam_sinh"].split()[0]
        m_l = int(lg["lunar_month"])
        d_l = int(lg["lunar_day"])
        hi_l = BRANCHES.index(lg["hour_branch"])
        menh_l = BRANCHES.index(lg["menh_branch"])
        cuc_l = an.cuc_so(st_l, BRANCHES[menh_l])
        tv_l = an.tu_vi_position(cuc_l, d_l)
        t14_l = tv_14[tv_l]
        tp_l, hb_l = an.ta_phu(m_l), an.huu_bat(m_l)
        vx_l, vk_l = an.van_xuong(hi_l + 1), an.van_khuc(hi_l + 1)
        aux_l = {"Tả Phù": tp_l, "Tả Phụ": tp_l, "Hữu Bật": hb_l, "Văn Xương": vx_l, "Văn Khúc": vk_l}
        tg_l = (ln_idx - (m_l - 1) + hi_l) % 12
        for m_i, item in enumerate(res["van_12_thang"]):
            m_br_i = (tg_l + m_i) % 12
            loc_s, ky_s = target_lk["mac_dinh"][m_i]
            exp_loc = t14_l.get(loc_s, aux_l.get(loc_s, -1)) == m_br_i
            exp_ky = t14_l.get(ky_s, aux_l.get(ky_s, -1)) == m_br_i
            if exp_loc != item["diem_hoi_tu"]["loc_dong_cung"] or exp_ky != item["diem_hoi_tu"]["ky_dong_cung"]:
                xcheck_mismatches += 1
    assert xcheck_mismatches == 0, f"Cross-check failed: {xcheck_mismatches}"

    # Jaccard anti-Barnum diversity on 36 synthetic profiles (zero personal DOBs)
    jacc = measure_jaccard_diversity(synth_profiles, nam_am_lich=2027)

    # Note: verify which month differs across schools for Kỵ
    diff_ky_months = [
        m_i + 1 for m_i in range(12)
        if len({ky_by_month[p][m_i] for p in PHAI_LIST}) > 1
    ]

    report = {
        "dot": 85,
        "year_am_lich": 2027,
        "can_chi_nam": f"{ln_stem} {ln_branch}",
        "tet_solar_date": year_2027["tet_solar_date"],
        "leap_month": year_2027["leap_month"],
        "month_can_chi": [f"{s} {b}" for s, b in month_cc],
        "annual_tu_hoa_invariant_all_5": year_hoa["mac_dinh"],
        "total_charts": total_charts,
        "cross_check": {"synthetic_profiles": 12, "months_checked": 144, "mismatches": xcheck_mismatches},
        "thang_gieng_palaces": dict(sorted(thang_gieng_palaces.items())),
        "thang_gieng_menh_hits": thang_gieng_palaces["Mệnh"],
        "schools": {
            p: {
                "loc_ge1_count": loc_hits_ge1[p],
                "loc_ge1_pct": round(loc_hits_ge1[p] * 100.0 / total_charts, 4),
                "ky_ge1_count": ky_hits_ge1[p],
                "ky_ge1_pct": round(ky_hits_ge1[p] * 100.0 / total_charts, 4),
                "loc_hist": {str(k): loc_hist[p][k] for k in sorted(loc_hist[p])},
                "ky_hist": {str(k): ky_hist[p][k] for k in sorted(ky_hist[p])},
                "loc_by_month": loc_by_month[p],
                "ky_by_month": ky_by_month[p],
            }
            for p in PHAI_LIST
        },
        "ky_diff_months_across_5_schools": diff_ky_months,
        "jaccard_36_synthetic": jacc,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {report['elapsed_sec']}s | tet={report['tet_solar_date']} | leap={report['leap_month']}")
    print("  months:", report["month_can_chi"])
    print("  thang_gieng:", report["thang_gieng_palaces"])
    print("  diff_ky_months:", diff_ky_months)
    for p in PHAI_LIST:
        s = report["schools"][p]
        print(f"  {p:18s}: loc>=1={s['loc_ge1_count']} ({s['loc_ge1_pct']}%) | ky>=1={s['ky_ge1_count']} ({s['ky_ge1_pct']}%)")
    print("  jaccard_36:", jacc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
