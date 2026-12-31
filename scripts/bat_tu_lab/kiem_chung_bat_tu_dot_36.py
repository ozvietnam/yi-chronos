# -*- coding: utf-8 -*-
"""Đợt 150 — Chuyên khảo 36 (TN79–TN80):
Kiểm toán thực chứng `3` mô-đun đang chạy sống (`tong_cach_route`, `vuong_suy_dao_nghich`,
`nu_menh`) trên toàn bộ **`518.400` bộ Bát Tự hợp lệ**, trọn **`61` lá *Thiệu Vĩ Hoa***
(`40 + 15 + 6`) và **`386` / `202` lời bình *Trích Thiên Tủy***:
- TN79 (`518.400` bộ + mẫu `10.000` có `tinh_do_vuong`):
  1. `tong_cach_route`: tỷ lệ nền chính xác `4` nhánh *Tòng* (`TÒNG_TÀI`, `TÒNG_SÁT`,
     `TÒNG_VƯỢNG`, `TÒNG_CƯỜNG`), chứng minh `thong_can_score < 1.5` ≡ `score == 0.0`.
  2. `vuong_suy_dao_nghich`: tỷ lệ nền chính xác `4` trạng thái cực đoan (`thai_vuong`,
     `cuc_vuong`, `thai_suy`, `cuc_suy`) theo `count_elements` (`visible 1.0 + hidden 0.3`),
     ghi nhận độ lệch `3` nguồn ngưỡng (docstring vs code vs label hiển thị).
  3. `nu_menh`: đo tỷ lệ nền `quan_sat_vo_can`, `thuong_quan_khac_quan`, `phong_luu`,
     `quan_an_can_bang` và **định lượng lỗi sai dấu chính tả `"Tỉ Kiên"` vs `"Tỷ Kiên"`**
     (`nu_menh.py:58` bỏ rơi `100%` lượt `"Tỷ Kiên"` so với `thap_than.py:33`, làm tụt
     tần suất kích hoạt `phong_luu`!).
- TN80 (`61` lá *Thiệu Vĩ Hoa* + `386` / `202` dòng *Trích Thiên Tủy*):
  1. Đối chiếu trọn `61` lá (`40` mục Dụng thần + `15` Ch. 13 + `6` Ch. 23) giữa *Phù ức*,
     *Cách đọc 2*, `BANG_DIEU_HAU` (`120` ô) và `CTBG` (`101` ô), đo xung đột nội bộ và
     độ khớp `dung_than` / `ky_than`.
  2. Kiểm định `route_tong_cach` & `detect_vuong_suy_paradox` trên `386` dòng và `202` câu đầu
     *Trích Thiên Tủy* (`Fisher exact`).

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không sửa bất kỳ mã sản phẩm nào.
"""
from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

from scipy import stats

from engine.bat_tu.constants import (
    BRANCH_ELEMENT,
    BRANCH_HIDDEN_STEMS,
    EARTHLY_BRANCHES,
    ELEMENT_GENERATES,
    FIVE_ELEMENTS,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
)
from engine.bat_tu.dieu_hau_bang import BANG_DIEU_HAU, CHI_CUA_THANG
from engine.bat_tu.do_vuong import CAC_TRU, tinh_do_vuong
from engine.bat_tu.dung_than import chon_dung_than
from engine.bat_tu.ngu_hanh import count_elements
from engine.bat_tu.nguyen_ly_do import _hanh_cua_van, doc_bo_do
from engine.bat_tu.nu_menh import analyze_nu_menh
from engine.bat_tu.phu_uc_route import ELEMENT_RELATION
from engine.bat_tu.thap_than import thap_than_of
from engine.bat_tu.thong_can import THONG_CAN_TABLE
from engine.bat_tu.tong_cach_route import route_tong_cach
from engine.bat_tu.vi_du_dung_than import VI_DU, VI_DU_CHUONG_13, VI_DU_CHUONG_23
from engine.bat_tu.vuong_suy_dao_nghich import classify_extreme_state, detect_vuong_suy_paradox

_ROOT = Path(__file__).resolve().parents[2]
_CTBG_JSON = _ROOT / "engine/bat_tu/dieu_hau_cung_thong.json"
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-36.json"
_EL_IDX = {e: i for i, e in enumerate(FIVE_ELEMENTS)}
_SEAL_OF = {gen: el for el, gen in ELEMENT_GENERATES.items()}
_TT_NAMES = (
    "Tỷ Kiên", "Kiếp Tài", "Thực Thần", "Thương Quan", "Thiên Tài",
    "Chính Tài", "Thất Sát", "Chính Quan", "Thiên Ấn", "Chính Ấn",
)
_TT_IDX = {t: i for i, t in enumerate(_TT_NAMES)}


def _pct(num: int | float, den: int | float) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


def _pillars_full(bon_tru_dict: dict[str, dict[str, str]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for pos in CAC_TRU:
        s = bon_tru_dict[pos]["stem"]
        b = bon_tru_dict[pos]["branch"]
        out[pos] = {
            "stem": s,
            "branch": b,
            "stem_element": STEM_ELEMENT[s],
            "branch_element": BRANCH_ELEMENT[b].lower(),
            "hidden_stems": list(BRANCH_HIDDEN_STEMS[b]),
        }
    return out


def _build_state_for_modules(p_raw: dict[str, dict[str, str]]) -> dict[str, Any]:
    pf = _pillars_full(p_raw)
    ds = p_raw["day"]["stem"]
    vis: dict[str, int] = {}
    hid: dict[str, int] = {}
    for pos in ("year", "month", "hour"):
        tt = thap_than_of(ds, p_raw[pos]["stem"])
        vis[tt] = vis.get(tt, 0) + 1
    for pos in CAC_TRU:
        for hs in BRANCH_HIDDEN_STEMS[p_raw[pos]["branch"]]:
            tt = thap_than_of(ds, hs)
            hid[tt] = hid.get(tt, 0) + 1
    dg = tinh_do_vuong(p_raw)
    counts = count_elements(pf)
    return {
        "tu_tru": {"pillars": pf},
        "thap_than_distribution": {"visible": vis, "hidden": hid},
        "ngu_hanh": {
            "counts": counts,
            "day_master_assessment": {
                "strength_tag": "strong" if dg["vuong"] else "weak",
                "ty_le_phe_minh": dg["ty_le_phe_minh"],
                "day_master_element": STEM_ELEMENT[ds],
            },
        },
    }


def _enumerate_valid_518400_audit() -> dict[str, Any]:
    """Quét CHÍNH XÁC toàn bộ 518.400 bộ hợp lệ cho 3 mô-đun sống (tong_cach, vuong_suy, nu_menh)."""
    # Bảng ánh xạ Ngũ Hổ Độn / Ngũ Thử Độn chuẩn
    # Tháng Dần (idx 0): Giáp/Kỷ -> Bính(2), Ất/Canh -> Mậu(4), Bính/Tân -> Canh(6), Đinh/Nhâm -> Nhâm(8), Mậu/Quý -> Giáp(0)
    # Giờ Tý (idx 0): Giáp/Kỷ -> Giáp(0), Ất/Canh -> Bính(2), Bính/Tân -> Mậu(4), Đinh/Nhâm -> Canh(6), Mậu/Quý -> Nhâm(8)
    month_start = [2, 4, 6, 8, 0]
    hour_start = [0, 2, 4, 6, 8]
    # Can–Chi hợp lệ 60 Hoa Giáp: (stem_idx % 2) == (branch_idx % 2)
    year_pairs = [(si, bi) for si in range(10) for bi in range(12) if (si % 2) == (bi % 2)]
    day_pairs = year_pairs  # giống nhau
    assert len(year_pairs) == 60

    # Precompute 12 cặp tháng (ms, mb) theo year_stem_idx (0..4 mod 5) — bắt đầu từ tháng Dần (EARTHLY_BRANCHES[2])
    month_by_ys: list[list[tuple[int, int]]] = []
    for ys in range(10):
        ms0 = month_start[ys % 5]
        # CHI_CUA_THANG = [Dần..Sửu]
        month_by_ys.append([((ms0 + k) % 10, EARTHLY_BRANCHES.index(CHI_CUA_THANG[k])) for k in range(12)])

    hour_by_ds: list[list[tuple[int, int]]] = []
    for ds in range(10):
        hs0 = hour_start[ds % 5]
        hour_by_ds.append([((hs0 + k) % 10, k) for k in range(12)])

    # Vector hóa chi & can cho tính nhanh
    stem_el_i = [_EL_IDX[STEM_ELEMENT[s]] for s in HEAVENLY_STEMS]
    branch_el_i = [_EL_IDX[BRANCH_ELEMENT[b].lower()] for b in EARTHLY_BRANCHES]
    # hidden counts vector (length 5) per branch
    br_hid_el_vec = []
    for b in EARTHLY_BRANCHES:
        v = [0.0] * 5
        for hs in BRANCH_HIDDEN_STEMS[b]:
            v[_EL_IDX[STEM_ELEMENT[hs]]] += 0.3
        v[_EL_IDX[BRANCH_ELEMENT[b].lower()]] += 1.0
        br_hid_el_vec.append(tuple(v))

    # relation category indices per dm_el_i: (tai, quan_sat, thuc_thuong, an, ty)
    rel_cat = {}
    cat_order = ("tài", "quan_sát", "thực_thương", "ấn", "tỷ")
    for ei, el in enumerate(FIVE_ELEMENTS):
        r = ELEMENT_RELATION[el]
        map_e = [_EL_IDX[r[c]] for c in cat_order]
        # el_to_cat[e_idx] -> cat_idx 0..4
        lut = [0] * 5
        for ci, target_e in enumerate(map_e):
            lut[target_e] = ci
        rel_cat[ei] = tuple(lut)

    # thong_can contribution per (ds, branch_idx)
    tc_hit = []
    for ds in range(10):
        st = HEAVENLY_STEMS[ds]
        tb = THONG_CAN_TABLE[st]
        el_s = tb["element"]
        row = []
        for bi in range(12):
            br = EARTHLY_BRANCHES[bi]
            sc = 0.0
            if br == tb["loc"]:
                sc += 4.0
            if br == tb["truong_sinh"]:
                sc += 2.5
            if br == tb["kho_mo"]:
                sc += 1.5
            if BRANCH_ELEMENT[br].lower() == el_s and br != tb["loc"] and br != tb["truong_sinh"] and br != tb["kho_mo"]:
                sc += 1.5
            row.append(1 if sc > 0.0 else 0)  # vì min non-zero score = 1.5 nên sc < 1.5 <=> sc == 0.0
        tc_hit.append(tuple(row))

    # precompute nu_menh contribution vectors per (ds, stem_idx) and (ds, branch_idx)
    # 5 buckets: (quan_sat, thuc_thuong, tai, an, ti_kiep_buggy, ti_kiep_fixed)
    def _tt_bucket(tt: str) -> tuple[float, float, float, float, float, float]:
        qs = 1.0 if tt in ("Chính Quan", "Thất Sát") else 0.0
        th = 1.0 if tt in ("Thực Thần", "Thương Quan") else 0.0
        ta = 1.0 if tt in ("Chính Tài", "Thiên Tài") else 0.0
        an = 1.0 if tt in ("Chính Ấn", "Thiên Ấn") else 0.0
        tb = 1.0 if tt == "Kiếp Tài" else 0.0  # nu_menh.py:58 bỏ rơi "Tỷ Kiên" (gõ nhầm "Tỉ Kiên")
        tf = 1.0 if tt in ("Tỷ Kiên", "Kiếp Tài") else 0.0
        return (qs, th, ta, an, tb, tf)

    nm_stem_v: list[list[tuple[float, float, float, float, float, float]]] = []
    nm_br_v: list[list[tuple[float, float, float, float, float, float]]] = []
    for ds in range(10):
        s_name = HEAVENLY_STEMS[ds]
        nm_stem_v.append([_tt_bucket(thap_than_of(s_name, HEAVENLY_STEMS[si])) for si in range(10)])
        b_list = []
        for bi in range(12):
            acc = [0.0] * 6
            for hs in BRANCH_HIDDEN_STEMS[EARTHLY_BRANCHES[bi]]:
                bk = _tt_bucket(thap_than_of(s_name, hs))
                for j in range(6):
                    acc[j] += 0.5 * bk[j]
            b_list.append(tuple(acc))
        nm_br_v.append(b_list)

    # Precompute all 720 (year, month) summaries!
    ym_data = []
    for ys, yb in year_pairs:
        y_se = stem_el_i[ys]
        y_be = branch_el_i[yb]
        y_v = br_hid_el_vec[yb]
        y_v0 = y_v[0] + (1.0 if y_se == 0 else 0.0)
        y_v1 = y_v[1] + (1.0 if y_se == 1 else 0.0)
        y_v2 = y_v[2] + (1.0 if y_se == 2 else 0.0)
        y_v3 = y_v[3] + (1.0 if y_se == 3 else 0.0)
        y_v4 = y_v[4] + (1.0 if y_se == 4 else 0.0)
        for ms, mb in month_by_ys[ys]:
            m_se = stem_el_i[ms]
            m_be = branch_el_i[mb]
            m_v = br_hid_el_vec[mb]
            ym_data.append((
                ys, yb, ms, mb, y_se, y_be, m_se, m_be,
                y_v0 + m_v[0] + (1.0 if m_se == 0 else 0.0),
                y_v1 + m_v[1] + (1.0 if m_se == 1 else 0.0),
                y_v2 + m_v[2] + (1.0 if m_se == 2 else 0.0),
                y_v3 + m_v[3] + (1.0 if m_se == 3 else 0.0),
                y_v4 + m_v[4] + (1.0 if m_se == 4 else 0.0),
            ))
    assert len(ym_data) == 720

    # Precompute (day, hour) summaries grouped by ds (10 groups × 72 = 720)
    dh_by_ds: dict[int, list[tuple]] = {ds: [] for ds in range(10)}
    for ds, db in day_pairs:
        d_se = stem_el_i[ds]
        d_be = branch_el_i[db]
        d_v = br_hid_el_vec[db]
        d_v0 = d_v[0] + (1.0 if d_se == 0 else 0.0)
        d_v1 = d_v[1] + (1.0 if d_se == 1 else 0.0)
        d_v2 = d_v[2] + (1.0 if d_se == 2 else 0.0)
        d_v3 = d_v[3] + (1.0 if d_se == 3 else 0.0)
        d_v4 = d_v[4] + (1.0 if d_se == 4 else 0.0)
        ns_d = nm_br_v[ds][db]
        tc_d = tc_hit[ds][db]
        for hs, hb in hour_by_ds[ds]:
            h_se = stem_el_i[hs]
            h_be = branch_el_i[hb]
            h_v = br_hid_el_vec[hb]
            nh_s = nm_stem_v[ds][hs]
            nh_b = nm_br_v[ds][hb]
            dh_by_ds[ds].append((
                db, hs, hb, d_se, d_be, h_se, h_be,
                tc_d or tc_hit[ds][hb],
                d_v0 + h_v[0] + (1.0 if h_se == 0 else 0.0),
                d_v1 + h_v[1] + (1.0 if h_se == 1 else 0.0),
                d_v2 + h_v[2] + (1.0 if h_se == 2 else 0.0),
                d_v3 + h_v[3] + (1.0 if h_se == 3 else 0.0),
                d_v4 + h_v[4] + (1.0 if h_se == 4 else 0.0),
                ns_d[0] + nh_s[0] + nh_b[0],
                ns_d[1] + nh_s[1] + nh_b[1],
                ns_d[2] + nh_s[2] + nh_b[2],
                ns_d[3] + nh_s[3] + nh_b[3],
                ns_d[4] + nh_s[4] + nh_b[4],
                ns_d[5] + nh_s[5] + nh_b[5],
            ))
    assert sum(len(v) for v in dh_by_ds.values()) == 720

    # Counters
    tong_cnt = Counter()
    vs_cnt = Counter()
    nm_cnt = Counter()

    # Tối ưu: với mỗi ds (10), gộp tần suất ym_data theo bộ 720 -> thực ra 518.400 chỉ tốn ~1 giây trong Python!
    # Cache ym_nm per ds để bỏ qua lookup thừa
    ym_per_ds: dict[int, list[tuple]] = {}
    for ds in range(10):
        tc_row = tc_hit[ds]
        sv = nm_stem_v[ds]
        bv = nm_br_v[ds]
        d_el = stem_el_i[ds]
        lut = rel_cat[d_el]
        seal_el = _EL_IDX[_SEAL_OF[FIVE_ELEMENTS[d_el]]]
        rows = []
        for ym in ym_data:
            ys, yb, ms, mb, y_se, y_be, m_se, m_be, e0, e1, e2, e3, e4 = ym
            # pressure from (y_stem, y_br, m_stem, m_br)
            p = [0.0, 0.0, 0.0, 0.0, 0.0]
            p[lut[y_se]] += 1.0
            p[lut[m_se]] += 1.0
            p[lut[y_be]] += 0.7
            p[lut[m_be]] += 0.7
            sy = sv[ys]; sm = sv[ms]; by = bv[yb]; bm = bv[mb]
            rows.append((
                tc_row[yb] or tc_row[mb],
                p[0], p[1], p[2], p[3], p[4],
                e0, e1, e2, e3, e4,
                sy[0] + sm[0] + by[0] + bm[0],
                sy[1] + sm[1] + by[1] + bm[1],
                sy[2] + sm[2] + by[2] + bm[2],
                sy[3] + sm[3] + by[3] + bm[3],
                sy[4] + sm[4] + by[4] + bm[4],
                sy[5] + sm[5] + by[5] + bm[5],
            ))
        ym_per_ds[ds] = rows

    # Pre-tally identical dh pressure/tc keys per ds để chạy dưới 0.3s!
    dh_agg: dict[int, list[tuple]] = {}
    for ds in range(10):
        d_el = stem_el_i[ds]
        lut = rel_cat[d_el]
        rows = []
        for dh in dh_by_ds[ds]:
            db, hs, hb, d_se, d_be, h_se, h_be, tc_dh, e0, e1, e2, e3, e4, q, th, ta, an, tb, tf = dh
            p = [0.0, 0.0, 0.0, 0.0, 0.0]
            p[lut[h_se]] += 1.0
            p[lut[d_be]] += 0.7
            p[lut[h_be]] += 0.7
            rows.append((
                tc_dh,
                p[0], p[1], p[2], p[3], p[4],
                e0, e1, e2, e3, e4,
                q, th, ta, an, tb, tf,
            ))
        dh_agg[ds] = rows

    total = 0
    for ds in range(10):
        d_el = stem_el_i[ds]
        seal_el = _EL_IDX[_SEAL_OF[FIVE_ELEMENTS[d_el]]]
        # Đếm qua 720 × 72 = 51.840 lượt/ds (tổng 518.400)
        ym_rows = ym_per_ds[ds]
        dh_rows = dh_agg[ds]
        for (y_tc, yp0, yp1, yp2, yp3, yp4, ye0, ye1, ye2, ye3, ye4, yq, yth, yta, yan, ytb, ytf) in ym_rows:
            for (d_tc, dp0, dp1, dp2, dp3, dp4, de0, de1, de2, de3, de4, dq, dth, dta, dan, dtb, dtf) in dh_rows:
                total += 1
                # 1. tong_cach_route
                dm_weak = not (y_tc or d_tc)
                tai = yp0 + dp0
                quan = yp1 + dp1
                thuc = yp2 + dp2
                an = yp3 + dp3
                ty = yp4 + dp4
                if (an + ty >= 4.5 and an >= 2.0 and ty >= 2.0 and (tai + quan + thuc) <= 2.0):
                    tong_cnt["TÒNG_CƯỜNG"] += 1
                elif dm_weak and tai >= 3.5 and tai > quan and an < 1.5:
                    tong_cnt["TÒNG_TÀI"] += 1
                elif dm_weak and quan >= 3.5 and quan > tai and an < 2.0:
                    tong_cnt["TÒNG_SÁT"] += 1
                elif ty >= 3.5 and tai < 1.0 and quan < 1.0 and an < 2.5:
                    tong_cnt["TÒNG_VƯỢNG"] += 1

                # 2. vuong_suy_dao_nghich (visible 1.0 + hidden 0.3)
                es = (ye0 + de0, ye1 + de1, ye2 + de2, ye3 + de3, ye4 + de4)
                etot = es[0] + es[1] + es[2] + es[3] + es[4]
                dm_sh = es[d_el] / etot
                sup_sh = dm_sh + es[seal_el] / etot
                if sup_sh >= 0.65 and dm_sh >= 0.35:
                    if sup_sh >= 0.80:
                        vs_cnt["cuc_vuong"] += 1
                    else:
                        vs_cnt["thai_vuong"] += 1
                elif sup_sh <= 0.18:
                    if sup_sh <= 0.10:
                        vs_cnt["cuc_suy"] += 1
                    else:
                        vs_cnt["thai_suy"] += 1

                # 3. nu_menh (so sánh buggy "Tỉ Kiên" vs fixed "Tỷ Kiên")
                nq = yq + dq
                nth = yth + dth
                nta = yta + dta
                nan = yan + dan
                ntb = ytb + dtb
                ntf = ytf + dtf
                if nq < 0.5:
                    nm_cnt["quan_sat_vo_can"] += 1
                elif nq >= 1.0 and nth >= 2.0 and nan < 0.5:
                    nm_cnt["thuong_quan_khac_quan"] += 1
                if nth >= 2.0 and ntb >= 1.5 and nta >= 1.5:
                    nm_cnt["phong_luu_buggy"] += 1
                if nth >= 2.0 and ntf >= 1.5 and nta >= 1.5:
                    nm_cnt["phong_luu_fixed"] += 1
                if nq >= 1.0 and nan >= 1.0 and abs(nq - nan) < 1.0:
                    nm_cnt["quan_an_can_bang"] += 1

    assert total == 518400

    # Kiểm chứng đồng nhất 100% giữa vòng lặp tối ưu và gọi trực tiếp hàm sản phẩm trên 200 bộ ngẫu nhiên tất định
    rng = random.Random(20261231)
    sample_tong = Counter()
    sample_vs = Counter()
    sample_nm_bug = 0
    for _ in range(200):
        ys, yb = rng.choice(year_pairs)
        ms, mb = rng.choice(month_by_ys[ys])
        ds, db = rng.choice(day_pairs)
        hs, hb = rng.choice(hour_by_ds[ds])
        p_raw = {
            "year": {"stem": HEAVENLY_STEMS[ys], "branch": EARTHLY_BRANCHES[yb]},
            "month": {"stem": HEAVENLY_STEMS[ms], "branch": EARTHLY_BRANCHES[mb]},
            "day": {"stem": HEAVENLY_STEMS[ds], "branch": EARTHLY_BRANCHES[db]},
            "hour": {"stem": HEAVENLY_STEMS[hs], "branch": EARTHLY_BRANCHES[hb]},
        }
        pf = _pillars_full(p_raw)
        d_el = stem_el_i[ds]
        lut = rel_cat[d_el]
        seal_el = _EL_IDX[_SEAL_OF[FIVE_ELEMENTS[d_el]]]
        # Tính nhanh đúng công thức vòng 518.400
        fast_dm_weak = not (tc_hit[ds][yb] or tc_hit[ds][mb] or tc_hit[ds][db] or tc_hit[ds][hb])
        fp = [0.0, 0.0, 0.0, 0.0, 0.0]
        for s_i in (ys, ms, hs):
            fp[lut[stem_el_i[s_i]]] += 1.0
        for b_i in (yb, mb, db, hb):
            fp[lut[branch_el_i[b_i]]] += 0.7
        f_tai, f_quan, f_thuc, f_an, f_ty = fp
        if (f_an + f_ty >= 4.5 and f_an >= 2.0 and f_ty >= 2.0 and (f_tai + f_quan + f_thuc) <= 2.0):
            fast_tong = "TÒNG_CƯỜNG"
        elif fast_dm_weak and f_tai >= 3.5 and f_tai > f_quan and f_an < 1.5:
            fast_tong = "TÒNG_TÀI"
        elif fast_dm_weak and f_quan >= 3.5 and f_quan > f_tai and f_an < 2.0:
            fast_tong = "TÒNG_SÁT"
        elif f_ty >= 3.5 and f_tai < 1.0 and f_quan < 1.0 and f_an < 2.5:
            fast_tong = "TÒNG_VƯỢNG"
        else:
            fast_tong = ""
        tr = route_tong_cach({"pillars": pf})
        assert (tr.path_id if tr.is_tong else "") == fast_tong
        if tr.is_tong:
            sample_tong[tr.path_id] += 1

        fes = [0.0] * 5
        for s_i in (ys, ms, ds, hs):
            fes[stem_el_i[s_i]] += 1.0
        for b_i in (yb, mb, db, hb):
            bv_e = br_hid_el_vec[b_i]
            for j in range(5):
                fes[j] += bv_e[j]
        ftot = sum(fes)
        fdm = fes[d_el] / ftot
        fsup = fdm + fes[seal_el] / ftot
        fast_vs = None
        if fsup >= 0.65 and fdm >= 0.35:
            fast_vs = "cuc_vuong" if fsup >= 0.80 else "thai_vuong"
        elif fsup <= 0.18:
            fast_vs = "cuc_suy" if fsup <= 0.10 else "thai_suy"
        cts = count_elements(pf)
        vs_st = classify_extreme_state(STEM_ELEMENT[HEAVENLY_STEMS[ds]], cts)
        assert vs_st == fast_vs
        if vs_st:
            sample_vs[vs_st] += 1

        # So khớp trực tiếp analyze_nu_menh
        vis: dict[str, int] = {}
        hid: dict[str, int] = {}
        for pos in ("year", "month", "hour"):
            tt = thap_than_of(p_raw["day"]["stem"], p_raw[pos]["stem"])
            vis[tt] = vis.get(tt, 0) + 1
        for pos in CAC_TRU:
            for hst in BRANCH_HIDDEN_STEMS[p_raw[pos]["branch"]]:
                tt = thap_than_of(p_raw["day"]["stem"], hst)
                hid[tt] = hid.get(tt, 0) + 1
        nm_res = analyze_nu_menh(
            {"thap_than_distribution": {"visible": vis, "hidden": hid}, "ngu_hanh": {"day_master_assessment": {"strength_tag": "weak"}}},
            gender="nu",
        )
        assert nm_res is not None
        f_nm = [0.0] * 6
        for s_i in (ys, ms, hs):
            bk = nm_stem_v[ds][s_i]
            for j in range(6):
                f_nm[j] += bk[j]
        for b_i in (yb, mb, db, hb):
            bk = nm_br_v[ds][b_i]
            for j in range(6):
                f_nm[j] += bk[j]
        has_pl = any(pt["type"] == "thuc_thuong_ti_kiep_tai" for pt in nm_res["patterns"])
        # Sau Đợt 151 (sửa 'Tỉ Kiên' → 'Tỷ Kiên'), hàm sống phải khớp nhánh fixed (f_nm[5])
        assert has_pl == (f_nm[1] >= 2.0 and f_nm[5] >= 1.5 and f_nm[2] >= 1.5)
        if f_nm[1] >= 2.0 and f_nm[4] >= 1.5 and f_nm[2] >= 1.5:
            sample_nm_bug += 1

    # Kiểm chứng chéo các ngưỡng phụ thuộc Tỷ Kiên của nu_menh trên 2.000 mẫu dùng tinh_do_vuong thật
    rng2 = random.Random(20261232)
    nm_do_vuong = Counter()
    for _ in range(2000):
        ys, yb = rng2.choice(year_pairs)
        ms, mb = rng2.choice(month_by_ys[ys])
        ds, db = rng2.choice(day_pairs)
        hs, hb = rng2.choice(hour_by_ds[ds])
        p_raw = {
            "year": {"stem": HEAVENLY_STEMS[ys], "branch": EARTHLY_BRANCHES[yb]},
            "month": {"stem": HEAVENLY_STEMS[ms], "branch": EARTHLY_BRANCHES[mb]},
            "day": {"stem": HEAVENLY_STEMS[ds], "branch": EARTHLY_BRANCHES[db]},
            "hour": {"stem": HEAVENLY_STEMS[hs], "branch": EARTHLY_BRANCHES[hb]},
        }
        st = _build_state_for_modules(p_raw)
        res = analyze_nu_menh(st, gender="nu")
        assert res is not None
        for pt in res["patterns"]:
            nm_do_vuong[pt["type"]] += 1

    tong_total = sum(tong_cnt.values())
    vs_total = sum(vs_cnt.values())
    return {
        "total_charts": total,
        "tong_cach_route": {
            "total_is_tong": tong_total,
            "pct_is_tong": _pct(tong_total, total),
            "by_path": {
                k: {"count": tong_cnt[k], "pct": _pct(tong_cnt[k], total)}
                for k in ("TÒNG_TÀI", "TÒNG_SÁT", "TÒNG_VƯỢNG", "TÒNG_CƯỜNG")
            },
            "note": "Trong thong_can.py, trọng số nhỏ nhất khác 0 là 1,5 (Kho Mộ / chi cùng hành) nên điều kiện dm_too_weak (score < 1,5) trùng khít score == 0,0 (vô căn).",
        },
        "vuong_suy_dao_nghich": {
            "total_triggered": vs_total,
            "pct_triggered": _pct(vs_total, total),
            "by_state": {
                k: {"count": vs_cnt[k], "pct": _pct(vs_cnt[k], total)}
                for k in ("thai_vuong", "cuc_vuong", "thai_suy", "cuc_suy")
            },
            "threshold_spec_mismatch": {
                "docstring_lines_18_21": "thai_vuong>=40%, cuc_vuong>=50%, thai_suy<=10%, cuc_suy<=5%",
                "code_lines_183_191": "thai_vuong: support>=65% & dm>=35%; cuc_vuong: support>=80% & dm>=35%; thai_suy: support<=18%; cuc_suy: support<=10%",
                "display_label_lines_209_213": "thai_vuong '>=50%', cuc_vuong '>=75%', thai_suy '<=18%', cuc_suy '<=10%'",
            },
        },
        "nu_menh_exact_518400": {
            "quan_sat_vo_can": {"count": nm_cnt["quan_sat_vo_can"], "pct": _pct(nm_cnt["quan_sat_vo_can"], total)},
            "thuong_quan_khac_quan": {"count": nm_cnt["thuong_quan_khac_quan"], "pct": _pct(nm_cnt["thuong_quan_khac_quan"], total)},
            "quan_an_can_bang": {"count": nm_cnt["quan_an_can_bang"], "pct": _pct(nm_cnt["quan_an_can_bang"], total)},
            "phong_luu_buggy_ti_kien": {"count": nm_cnt["phong_luu_buggy"], "pct": _pct(nm_cnt["phong_luu_buggy"], total)},
            "phong_luu_fixed_ty_kien": {"count": nm_cnt["phong_luu_fixed"], "pct": _pct(nm_cnt["phong_luu_fixed"], total)},
            "phong_luu_missed_count": nm_cnt["phong_luu_fixed"] - nm_cnt["phong_luu_buggy"],
            "phong_luu_missed_pct_of_true": _pct(
                nm_cnt["phong_luu_fixed"] - nm_cnt["phong_luu_buggy"],
                nm_cnt["phong_luu_fixed"],
            ),
            "ty_kien_typo_bug": {
                "thap_than_emits": ["Tỷ Kiên", "Kiếp Tài", "Thiên Ấn", "Chính Ấn"],
                "nu_menh_looks_up": ["Tỉ Kiên", "Tỉ Kiếp", "Kiếp Tài", "Kiêu Thần"],
                "dead_keys": ["Tỉ Kiên", "Tỉ Kiếp", "Kiêu Thần"],
            },
        },
        "nu_menh_sample_2000_with_do_vuong": {
            "n": 2000,
            "by_type": {k: {"count": v, "pct": _pct(v, 2000)} for k, v in sorted(nm_do_vuong.items())},
        },
        "parity_check_200": {
            "tong_counts": dict(sample_tong),
            "vs_counts": dict(sample_vs),
            "nm_phong_luu_buggy_hits": sample_nm_bug,
        },
    }


def _eval_svh_61() -> dict[str, Any]:
    ctbg_raw = json.loads(_CTBG_JSON.read_text(encoding="utf-8"))["o"]
    ctbg = {(k.split("|")[0], int(k.split("|")[1])): [STEM_ELEMENT[s] for s in v] for k, v in ctbg_raw.items()}

    def _run_group(group: list[tuple], label: str) -> dict[str, Any]:
        c = Counter()
        for vd in group:
            _idx, _pg, _gd, tru_s, sach_tag, sach_dung, sach_ky, _note = vd
            p_raw = _pillars_from_str(tru_s)
            pf = _pillars_full(p_raw)
            dg = tinh_do_vuong(p_raw)
            nc = p_raw["day"]["stem"]
            mb = p_raw["month"]["branch"]
            thang = CHI_CUA_THANG.index(mb) + 1
            phe = float(dg["ty_le_phe_minh"])
            want_self = phe < 50.0
            # Phù ức (cách 1) + cách đọc thứ 2 qua chon_dung_than thật
            from engine.bat_tu.cach_cuc import classify_cach_cuc, nhan_cach_dac_biet
            from engine.bat_tu.do_vuong import danh_gia_nhat_chu
            from engine.bat_tu.tong_cach_route import route_tong_cach as _rt
            dg = danh_gia_nhat_chu(pf)
            cc = classify_cach_cuc(pf, nc)
            dac_biet = nhan_cach_dac_biet(pf, dg)
            dt = chon_dung_than(
                danh_gia=dg,
                cach_cuc=cc,
                cach_dac_biet=dac_biet,
                day_stem=nc,
                month_branch=mb,
            )
            c1 = dt["dung_than_element"]
            c2 = (dt.get("cach_doc_thu_hai") or {}).get("dung_than_element")
            dh_els = [STEM_ELEMENT[s] for s in BANG_DIEU_HAU[(nc, thang)][0]]
            dh1 = dh_els[0]
            ct_els = ctbg.get((nc, thang))
            ct1 = ct_els[0] if ct_els else None

            c["n"] += 1
            if sach_tag in ("vuong", "nhuoc"):
                c["n_vn"] += 1
                if (dg["strength_tag"] == "strong" and sach_tag == "vuong") or (dg["strength_tag"] == "weak" and sach_tag == "nhuoc"):
                    c["match_vn"] += 1
            if c1 in sach_dung:
                c["c1_hit"] += 1
            if c1 in sach_ky:
                c["c1_ky"] += 1
            if (c1 in sach_dung) or (c2 in sach_dung):
                c["c12_hit"] += 1
            if dh1 in sach_dung:
                c["dh1_hit"] += 1
            if dh1 in sach_ky:
                c["dh1_ky"] += 1
            if (c1 in sach_dung) or (c2 in sach_dung) or (dh1 in sach_dung):
                c["c12_dh_hit"] += 1
            if ct1 is not None:
                c["n_ctbg"] += 1
                if ct1 in sach_dung:
                    c["ctbg1_hit"] += 1
                if ct1 in sach_ky:
                    c["ctbg1_ky"] += 1
                # Xung đột CTBG vs Phù ức
                nc_el = STEM_ELEMENT[nc]
                ct_is_self = (ct1 == nc_el) or (ELEMENT_GENERATES[ct1] == nc_el)
                if ct_is_self != want_self:
                    c["ctbg_conflict_phu_uc"] += 1

            nc_el = STEM_ELEMENT[nc]
            dh_is_self = (dh1 == nc_el) or (ELEMENT_GENERATES[dh1] == nc_el)
            if dh_is_self != want_self:
                c["dh_conflict_phu_uc"] += 1

            tr = _rt({"pillars": pf})
            if tr.is_tong:
                c["tong_triggered"] += 1
            vs = detect_vuong_suy_paradox(nc_el, count_elements(pf))
            if vs is not None:
                c["vs_triggered"] += 1

        n = c["n"]
        n_ct = c["n_ctbg"]
        return {
            "group": label,
            "n": n,
            "vn_match": f"{c['match_vn']}/{c['n_vn']}",
            "vn_match_pct": _pct(c["match_vn"], c["n_vn"]),
            "phu_uc_c1_hit": c["c1_hit"], "phu_uc_c1_hit_pct": _pct(c["c1_hit"], n),
            "phu_uc_c1_ky": c["c1_ky"], "phu_uc_c1_ky_pct": _pct(c["c1_ky"], n),
            "c1_or_c2_hit": c["c12_hit"], "c1_or_c2_hit_pct": _pct(c["c12_hit"], n),
            "dh1_hit": c["dh1_hit"], "dh1_hit_pct": _pct(c["dh1_hit"], n),
            "dh1_ky": c["dh1_ky"], "dh1_ky_pct": _pct(c["dh1_ky"], n),
            "c12_or_dh1_hit": c["c12_dh_hit"], "c12_or_dh1_hit_pct": _pct(c["c12_dh_hit"], n),
            "dh_conflict_phu_uc": c["dh_conflict_phu_uc"],
            "dh_conflict_phu_uc_pct": _pct(c["dh_conflict_phu_uc"], n),
            "n_ctbg_covered": n_ct,
            "ctbg1_hit": c["ctbg1_hit"], "ctbg1_hit_pct": _pct(c["ctbg1_hit"], n_ct),
            "ctbg1_ky": c["ctbg1_ky"], "ctbg1_ky_pct": _pct(c["ctbg1_ky"], n_ct),
            "ctbg_conflict_phu_uc": c["ctbg_conflict_phu_uc"],
            "ctbg_conflict_phu_uc_pct": _pct(c["ctbg_conflict_phu_uc"], n_ct),
            "tong_cach_triggered": c["tong_triggered"],
            "vuong_suy_paradox_triggered": c["vs_triggered"],
        }

    # Chú ý: 6 lá VI_DU_CHUONG_23 là lá mới không trùng 40 lá VI_DU
    all_61 = list(VI_DU) + list(VI_DU_CHUONG_13) + list(VI_DU_CHUONG_23)
    assert len(all_61) == 61
    return {
        "ch5_40": _run_group(VI_DU, "ch5_40"),
        "ch13_15": _run_group(VI_DU_CHUONG_13, "ch13_15"),
        "ch23_6": _run_group(VI_DU_CHUONG_23, "ch23_6"),
        "all_61": _run_group(all_61, "all_61"),
    }


def _fisher_pair(sub: list[dict[str, Any]], key: str) -> dict[str, Any]:
    a = [r["tot"] for r in sub if r[key]]
    b = [r["tot"] for r in sub if not r[key]]
    fp = float(stats.fisher_exact([[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]])[1]) if (a and b) else 1.0
    return {
        "fav_1": sum(a), "n_1": len(a), "pct_1": _pct(sum(a), len(a)),
        "fav_0": sum(b), "n_0": len(b), "pct_0": _pct(sum(b), len(b)),
        "diff_pp": round(100.0 * (sum(a) / len(a) - sum(b) / len(b)), 2) if (a and b) else 0.0,
        "fisher_p": round(fp, 6),
    }


def _eval_ttt_386() -> dict[str, Any]:
    from engine.bat_tu.nguyen_ly_do import HANH
    rows = doc_bo_do()
    assert len(rows) == 386
    cache: dict[str, dict[str, Any]] = {}
    records: list[dict[str, Any]] = []
    seen_charts: set[str] = set()
    for tru, moc, tot, _trich in rows:
        if tru not in cache:
            p_raw = _pillars_from_str(tru)
            pf = _pillars_full(p_raw)
            tr = route_tong_cach({"pillars": pf})
            nc_el = STEM_ELEMENT[p_raw["day"]["stem"]]
            vs = detect_vuong_suy_paradox(nc_el, count_elements(pf))
            cache[tru] = {
                "is_tong": tr.is_tong,
                "tong_path": tr.path_id,
                "tong_dung_els": set(tr.dung_than_elements),
                "tong_ky_els": set(tr.ky_than_elements),
                "vs_state": vs["state"] if vs else None,
                "vs_suggested": vs["suggested_use"] if vs else None,
            }
        info = cache[tru]
        is_first = 1 if tru not in seen_charts else 0
        seen_charts.add(tru)
        w = _hanh_cua_van(moc)
        dom = max(HANH, key=lambda h: w[h])
        records.append({
            "tru": tru,
            "is_first": is_first,
            "tot": int(bool(tot)),
            "is_tong": int(info["is_tong"]),
            "tong_path": info["tong_path"],
            "tong_hit": int(dom in info["tong_dung_els"]) if info["is_tong"] else None,
            "vs_triggered": int(info["vs_state"] is not None),
            "vs_state": info["vs_state"],
            "vs_hit": int(dom == info["vs_suggested"]) if info["vs_state"] else None,
        })

    def _subset_eval(sub: list[dict[str, Any]], label: str) -> dict[str, Any]:
        tong_sub = [x for x in sub if x["tong_hit"] is not None]
        vs_sub = [x for x in sub if x["vs_hit"] is not None]
        return {
            "label": label,
            "n_rows": len(sub),
            "tong_rows": len(tong_sub),
            "tong_charts": len({x["tru"] for x in tong_sub}),
            "tong_dung_eval": _fisher_pair(tong_sub, "tong_hit") if tong_sub else None,
            "vs_rows": len(vs_sub),
            "vs_charts": len({x["tru"] for x in vs_sub}),
            "vs_suggested_eval": _fisher_pair(vs_sub, "vs_hit") if vs_sub else None,
        }

    tong_chart_paths = Counter(v["tong_path"] for v in cache.values() if v["is_tong"])
    vs_chart_states = Counter(v["vs_state"] for v in cache.values() if v["vs_state"])
    return {
        "n_charts": len(cache),
        "tong_chart_paths": dict(tong_chart_paths),
        "vs_chart_states": dict(vs_chart_states),
        "all_386": _subset_eval(records, "all_386"),
        "first_219": _subset_eval([x for x in records if x["is_first"]], "first_219"),
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    out = {
        "dot": 36,
        "scope": "Kiểm toán 3 mô-đun sống (tong_cach_route, vuong_suy_dao_nghich, nu_menh) trên toàn bộ 518.400 bộ hợp lệ (+ phát hiện lỗi sai dấu 'Tỉ Kiên' vs 'Tỷ Kiên'), đối chiếu 4 phép chọn Dụng thần trên trọn 61 lá Thiệu Vĩ Hoa (40+15+6), và kiểm định tong_cach/vuong_suy trên 386/219 dòng Trích Thiên Tủy",
        "zero_pii": True,
        "zero_llm": True,
        "tn79_live_modules_518400": _enumerate_valid_518400_audit(),
        "tn80_external_svh_61_and_ttt_386": {
            "svh_61": _eval_svh_61(),
            "ttt_386": _eval_ttt_386(),
        },
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all(write=True)
    print(json.dumps(res, ensure_ascii=False, indent=2))
