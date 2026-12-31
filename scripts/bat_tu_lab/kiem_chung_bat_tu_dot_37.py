# -*- coding: utf-8 -*-
"""Đợt 152 — Chuyên khảo 37 (TN81–TN82):
Kiểm toán thực chứng `2` mô-đun còn lại chưa soát sách (`phu_uc_route`, `nguyen_luu_trace`):
- TN81: Quét **CHÍNH XÁC** toàn bộ **`518.400` bộ Bát Tự hợp lệ** (kèm kiểm đồng nhất `200/200`
  với gọi trực tiếp `route_phu_uc` & `trace_nguyen_luu`):
  1. `phu_uc_route` (`9` lộ trình định tuyến sau `#917`: `8` trong `ALL_PATHS` + nhánh dự phòng trung tính
     `PATH_NHUOC_THIEU_TRO`): tỷ lệ `nhược` / `vượng` / `trung_hòa`, phân bố `9` lộ trình, số bộ rơi vào
     `PATH_NHUOC_THIEU_TRO` dù `tai <= 2,0` (thậm chí `tai == 0`), và tỷ lệ trùng lặp phần tử (`0%` sau `#917`+`#922`).
  2. `nguyen_luu_trace`: phân bố điểm `cat_hung_score` (`8.5 / 7.0 / 5.0 / 4.0`), độ dài chuỗi
     `luu_chain` (`1..5`), tỷ lệ tắc mạch (`blocked_el`), và tỷ lệ `diem_dich_la_hi_than`.
- TN82: Đối chiếu ngoại bộ trên **`386` / `219` dòng *Trích Thiên Tủy*** và trọn **`61` lá
  *Thiệu Vĩ Hoa*** (`40 + 15 + 6`) bằng `Fisher exact` và `Spearman`.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII — không chép trụ lá cá nhân nào trong chú thích mã nguồn),
0 gọi LLM (Zero-LLM), tái lập tất định 100%, không sửa mã sản phẩm.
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
    FIVE_ELEMENTS,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
)
from engine.bat_tu.dieu_hau_bang import CHI_CUA_THANG
from engine.bat_tu.do_vuong import CAC_TRU
from engine.bat_tu.nguyen_luu_trace import ELEMENT_KE, ELEMENT_SHENG, trace_nguyen_luu
from engine.bat_tu.nguyen_ly_do import HANH, _hanh_cua_van, doc_bo_do
from engine.bat_tu.phu_uc_route import (
    ALL_PATHS,
    ELEMENT_RELATION,
    PATH_NHUOC_QUAN_VUONG,
    PATH_NHUOC_TAI_KHAC_AN,
    PATH_NHUOC_TAI_NHIEU_AN_MANH,
    PATH_NHUOC_THIEU_TRO,
    PATH_NHUOC_THUC_THUONG_TIET,
    PATH_TRUNG_HOA,
    PATH_VUONG_AN_DANG_TIET,
    PATH_VUONG_TAI_QUAN_LO,
    PATH_VUONG_TY_KIEP_NHIEU,
    resolve_thap_than_element,
    route_phu_uc,
)
from engine.bat_tu.thong_can import THONG_CAN_TABLE
from engine.bat_tu.vi_du_dung_than import VI_DU, VI_DU_CHUONG_13, VI_DU_CHUONG_23

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-37.json"
_EL_IDX = {e: i for i, e in enumerate(FIVE_ELEMENTS)}
_SHENG_I = tuple(_EL_IDX[ELEMENT_SHENG[e]] for e in FIVE_ELEMENTS)
_KE_I = tuple(_EL_IDX[ELEMENT_KE[e]] for e in FIVE_ELEMENTS)
_NL_ORDER = ("mộc", "hỏa", "thổ", "kim", "thủy")  # Thứ tự chèn dict trong nguyen_luu_trace._count_elements_in_pillars


def _pct(num: int | float, den: int | float) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


def _pillars_full(p_raw: dict[str, dict[str, str]]) -> dict[str, dict[str, Any]]:
    return {
        pos: {
            "stem": p_raw[pos]["stem"],
            "branch": p_raw[pos]["branch"],
            "stem_element": STEM_ELEMENT[p_raw[pos]["stem"]],
            "branch_element": BRANCH_ELEMENT[p_raw[pos]["branch"]].lower(),
            "hidden_stems": list(BRANCH_HIDDEN_STEMS[p_raw[pos]["branch"]]),
        }
        for pos in CAC_TRU
    }


def _resolve_dedup_path_els(path: dict, dm_el: str, field: str) -> list[str]:
    """Dùng chung resolve_thap_than_element & khử trùng giống route_phu_uc()."""
    raw = [resolve_thap_than_element(tok, dm_el) for tok in path[field]]
    return list(dict.fromkeys(e for e in raw if e))


def _enumerate_518400_phu_uc_nl() -> dict[str, Any]:
    month_start = [2, 4, 6, 8, 0]
    hour_start = [0, 2, 4, 6, 8]
    year_pairs = [(si, bi) for si in range(10) for bi in range(12) if (si % 2) == (bi % 2)]
    day_pairs = year_pairs
    month_by_ys = [
        [((month_start[ys % 5] + k) % 10, EARTHLY_BRANCHES.index(CHI_CUA_THANG[k])) for k in range(12)]
        for ys in range(10)
    ]
    hour_by_ds = [
        [((hour_start[ds % 5] + k) % 10, k) for k in range(12)]
        for ds in range(10)
    ]
    stem_el_i = [_EL_IDX[STEM_ELEMENT[s]] for s in HEAVENLY_STEMS]
    branch_el_i = [_EL_IDX[BRANCH_ELEMENT[b].lower()] for b in EARTHLY_BRANCHES]
    cat_order = ("tài", "quan_sát", "thực_thương", "ấn", "tỷ")
    rel_cat = {}
    for ei, el in enumerate(FIVE_ELEMENTS):
        r = ELEMENT_RELATION[el]
        lut = [0] * 5
        for ci, target_e in enumerate([_EL_IDX[r[c]] for c in cat_order]):
            lut[target_e] = ci
        rel_cat[ei] = tuple(lut)

    # Exact thong_can score per (ds, branch_idx)
    tc_score_tbl = []
    for ds in range(10):
        tb = THONG_CAN_TABLE[HEAVENLY_STEMS[ds]]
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
            row.append(sc)
        tc_score_tbl.append(tuple(row))

    # Precompute dung/ky element sets (as int bitmasks & has_dup flags) per (dm_el_i, path_idx)
    # Path indices 0..8 (bao gồm nhánh dự phòng trung tính PATH_NHUOC_THIEU_TRO từ #917)
    paths_list = (
        PATH_NHUOC_QUAN_VUONG,       # 0
        PATH_NHUOC_TAI_KHAC_AN,      # 1
        PATH_NHUOC_TAI_NHIEU_AN_MANH,  # 2
        PATH_NHUOC_THUC_THUONG_TIET, # 3
        PATH_VUONG_AN_DANG_TIET,     # 4
        PATH_VUONG_TY_KIEP_NHIEU,    # 5
        PATH_VUONG_TAI_QUAN_LO,      # 6
        PATH_TRUNG_HOA,              # 7
        PATH_NHUOC_THIEU_TRO,        # 8
    )
    path_ids = tuple(p["path_id"] for p in paths_list)
    dung_mask_tbl = []
    ky_mask_tbl = []
    dung_dup_tbl = []
    ky_dup_tbl = []
    for _ei, el in enumerate(FIVE_ELEMENTS):
        dm_l = []
        km_l = []
        dd_l = []
        kd_l = []
        for p in paths_list:
            de = _resolve_dedup_path_els(p, el, "dung_than")
            ke = _resolve_dedup_path_els(p, el, "ky_than")
            m = 0
            for x in de:
                m |= (1 << _EL_IDX[x])
            km = 0
            for x in ke:
                km |= (1 << _EL_IDX[x])
            dm_l.append(m)
            km_l.append(km)
            dd_l.append(1 if len(de) != len(set(de)) else 0)
            kd_l.append(1 if len(ke) != len(set(ke)) else 0)
        dung_mask_tbl.append(tuple(dm_l))
        ky_mask_tbl.append(tuple(km_l))
        dung_dup_tbl.append(tuple(dd_l))
        ky_dup_tbl.append(tuple(kd_l))

    # Tòng cách dung mask per dm_el_i: (TÒNG_CƯỜNG, TÒNG_TÀI, TÒNG_SÁT, TÒNG_VƯỢNG)
    tong_masks = {}
    for ei, el in enumerate(FIVE_ELEMENTS):
        r = ELEMENT_RELATION[el]
        def _bm(*cats: str) -> int:
            m = 0
            for c in cats:
                m |= (1 << _EL_IDX[r[c]])
            return m
        tong_masks[ei] = (
            _bm("ấn", "tỷ"),
            _bm("thực_thương", "tài"),
            _bm("tài", "quan_sát"),
            _bm("tỷ", "thực_thương"),
        )

    # Precompute 720 (year, month) & 72 (day, hour) per ds
    ym_data = []
    for ys, yb in year_pairs:
        y_se = stem_el_i[ys]
        y_be = branch_el_i[yb]
        yc = [0, 0, 0, 0, 0]
        yc[y_se] += 1
        yc[y_be] += 1
        for ms, mb in month_by_ys[ys]:
            m_se = stem_el_i[ms]
            m_be = branch_el_i[mb]
            c = list(yc)
            c[m_se] += 1
            c[m_be] += 1
            ym_data.append((ys, yb, ms, mb, y_se, y_be, m_se, m_be, c[0], c[1], c[2], c[3], c[4]))
    assert len(ym_data) == 720

    dh_by_ds: dict[int, list[tuple]] = {ds: [] for ds in range(10)}
    for ds, db in day_pairs:
        d_se = stem_el_i[ds]
        d_be = branch_el_i[db]
        dc = [0, 0, 0, 0, 0]
        dc[d_se] += 1
        dc[d_be] += 1
        t_d = tc_score_tbl[ds][db]
        for hs, hb in hour_by_ds[ds]:
            h_se = stem_el_i[hs]
            h_be = branch_el_i[hb]
            c = list(dc)
            c[h_se] += 1
            c[h_be] += 1
            dh_by_ds[ds].append((db, hs, hb, d_se, d_be, h_se, h_be, t_d + tc_score_tbl[ds][hb], c[0], c[1], c[2], c[3], c[4]))
    assert sum(len(v) for v in dh_by_ds.values()) == 720

    pu_str = Counter()
    pu_path = Counter()
    fallback_tai_le2 = 0
    fallback_tai_zero = 0
    dung_dup_cnt = 0
    ky_dup_cnt = 0
    nl_score = Counter()
    nl_len = Counter()
    nl_blocked = 0
    nl_hi = 0
    nl_dm = 0
    nl_pat = Counter()

    # Exact parity order for _find_nguyen: Python sort is stable on ("mộc","hỏa","thổ","kim","thủy")!
    nl_order_idx = tuple(_EL_IDX[e] for e in _NL_ORDER)
    n0, n1, n2, n3, n4 = nl_order_idx

    total = 0
    for ds in range(10):
        d_el = stem_el_i[ds]
        lut = rel_cat[d_el]
        t_row = tc_score_tbl[ds]
        dm_tbl = dung_mask_tbl[d_el]
        dd_tbl = dung_dup_tbl[d_el]
        kd_tbl = ky_dup_tbl[d_el]
        t_m_cuong, t_m_tai, t_m_sat, t_m_vuong = tong_masks[d_el]

        ym_rows = []
        for (ys, yb, ms, mb, y_se, y_be, m_se, m_be, c0, c1, c2, c3, c4) in ym_data:
            p = [0.0, 0.0, 0.0, 0.0, 0.0]
            p[lut[y_se]] += 1.0
            p[lut[m_se]] += 1.0
            p[lut[y_be]] += 0.7
            p[lut[m_be]] += 0.7
            ym_rows.append((t_row[yb] + t_row[mb], p[0], p[1], p[2], p[3], p[4], c0, c1, c2, c3, c4))

        dh_rows = []
        for (db, hs, hb, d_se, d_be, h_se, h_be, t_dh, c0, c1, c2, c3, c4) in dh_by_ds[ds]:
            p = [0.0, 0.0, 0.0, 0.0, 0.0]
            p[lut[h_se]] += 1.0
            p[lut[d_be]] += 0.7
            p[lut[h_be]] += 0.7
            dh_rows.append((t_dh, p[0], p[1], p[2], p[3], p[4], c0, c1, c2, c3, c4))

        for (y_tc, yp0, yp1, yp2, yp3, yp4, yc0, yc1, yc2, yc3, yc4) in ym_rows:
            for (d_tc, dp0, dp1, dp2, dp3, dp4, dc0, dc1, dc2, dc3, dc4) in dh_rows:
                total += 1
                tc = y_tc + d_tc
                tai = yp0 + dp0
                quan = yp1 + dp1
                thuc = yp2 + dp2
                an = yp3 + dp3
                ty = yp4 + dp4
                pho = an + ty
                kt = tai + quan + thuc
                tot_s = tc + pho * 1.2

                # phu_uc_route strength & path
                if tot_s < 3.0 or tc < 1.0:
                    st_i = 0  # nhược
                elif tot_s > 7.0 and pho > kt:
                    st_i = 1  # vượng
                elif kt > pho + 2.0 and tc < 4.0:
                    st_i = 0  # nhược
                else:
                    st_i = 2  # trung_hòa
                pu_str[st_i] += 1

                if st_i == 0:
                    if quan > 2.0 and quan >= tai:
                        pi = 0
                    elif tai > 2.0:
                        pi = 1 if an < 1.0 else 2
                    elif thuc > 1.5:
                        pi = 3
                    else:
                        pi = 8  # PATH_NHUOC_THIEU_TRO (nhánh dự phòng trung tính sau #917)
                        fallback_tai_le2 += 1
                        if tai == 0.0:
                            fallback_tai_zero += 1
                elif st_i == 1:
                    if an > 2.5:
                        pi = 4
                    elif ty > 2.5 and (tai + quan) < 1.5:
                        pi = 5
                    else:
                        pi = 6
                else:
                    pi = 7
                pu_path[pi] += 1
                dung_dup_cnt += dd_tbl[pi]
                ky_dup_cnt += kd_tbl[pi]

                # nguyen_luu_trace hi_than_elements = tong nếu is_tong else phu_uc
                if (an + ty >= 4.5 and an >= 2.0 and ty >= 2.0 and kt <= 2.0):
                    hi_mask = t_m_cuong
                elif tc < 1.5 and tai >= 3.5 and tai > quan and an < 1.5:
                    hi_mask = t_m_tai
                elif tc < 1.5 and quan >= 3.5 and quan > tai and an < 2.0:
                    hi_mask = t_m_sat
                elif ty >= 3.5 and tai < 1.0 and quan < 1.0 and an < 2.5:
                    hi_mask = t_m_vuong
                else:
                    hi_mask = dm_tbl[pi]

                ec = (yc0 + dc0, yc1 + dc1, yc2 + dc2, yc3 + dc3, yc4 + dc4)
                # stable argmax over ("mộc","hỏa","thổ","kim","thủy")
                ng = n0
                best_v = ec[n0]
                if ec[n1] > best_v:
                    ng = n1
                    best_v = ec[n1]
                if ec[n2] > best_v:
                    ng = n2
                    best_v = ec[n2]
                if ec[n3] > best_v:
                    ng = n3
                    best_v = ec[n3]
                if ec[n4] > best_v:
                    ng = n4
                    best_v = ec[n4]

                cur = ng
                clen = 1
                blocked = False
                for _ in range(5):
                    nxt = _SHENG_I[cur]
                    if nxt == ng or clen >= 5:
                        break
                    if ec[nxt] > 0:
                        cur = nxt
                        clen += 1
                    else:
                        blocked = True
                        break
                nl_len[clen] += 1
                if blocked:
                    nl_blocked += 1
                is_hi = bool(hi_mask & (1 << cur))
                is_dm = (cur == d_el)
                if is_dm:
                    nl_dm += 1
                if is_hi:
                    nl_hi += 1
                    sc_v = 8.5
                elif is_dm:
                    sc_v = 7.0
                elif blocked:
                    sc_v = 4.0
                else:
                    sc_v = 5.0
                nl_score[sc_v] += 1

                if ng == d_el:
                    if cur == _KE_I[d_el]:
                        pat = "khởi_tỷ_kiếp_kết_tài"
                    elif _KE_I[cur] == d_el:
                        pat = "khởi_tỷ_kiếp_kết_quan_sát"
                    else:
                        pat = "khởi_tỷ_kiếp_kết_khác"
                elif ng == _KE_I[d_el] and cur == d_el:
                    pat = "khởi_tài_kết_tỷ_kiếp"
                elif _SHENG_I[ng] == d_el and cur == d_el:
                    pat = "khởi_ấn_kết_dm"
                else:
                    pat = f"khởi_{FIVE_ELEMENTS[ng]}_kết_{FIVE_ELEMENTS[cur]}"
                nl_pat[pat] += 1

    assert total == 518_400

    # Strict 200/200 per-chart parity check against live route_phu_uc & trace_nguyen_luu
    rng = random.Random(20261231)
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
        pu = route_phu_uc({"pillars": pf})
        nl = trace_nguyen_luu({"pillars": pf})
        # Recompute with exact fast formula
        d_el = stem_el_i[ds]
        lut = rel_cat[d_el]
        tc = sum(tc_score_tbl[ds][bi] for bi in (yb, mb, db, hb))
        fp = [0.0, 0.0, 0.0, 0.0, 0.0]
        for s_i in (ys, ms, hs):
            fp[lut[stem_el_i[s_i]]] += 1.0
        for b_i in (yb, mb, db, hb):
            fp[lut[branch_el_i[b_i]]] += 0.7
        tai, quan, thuc, an, ty = fp
        pho = an + ty
        kt = tai + quan + thuc
        tot_s = tc + pho * 1.2
        f_st = "nhược" if (tot_s < 3.0 or tc < 1.0 or (kt > pho + 2.0 and tc < 4.0)) else ("vượng" if (tot_s > 7.0 and pho > kt) else "trung_hòa")
        assert pu.strength_tag == f_st
        if f_st == "nhược":
            f_pi = 0 if (quan > 2.0 and quan >= tai) else ((1 if an < 1.0 else 2) if tai > 2.0 else (3 if thuc > 1.5 else 8))
        elif f_st == "vượng":
            f_pi = 4 if an > 2.5 else (5 if (ty > 2.5 and (tai + quan) < 1.5) else 6)
        else:
            f_pi = 7
        assert pu.path_id == path_ids[f_pi]
        dm_set = {FIVE_ELEMENTS[i] for i in range(5) if dung_mask_tbl[d_el][f_pi] & (1 << i)}
        km_set = {FIVE_ELEMENTS[i] for i in range(5) if ky_mask_tbl[d_el][f_pi] & (1 << i)}
        assert set(pu.dung_than_elements) == dm_set
        assert set(pu.ky_than_elements) == km_set
        assert len(pu.dung_than_elements) == len(set(pu.dung_than_elements))
        assert len(pu.ky_than_elements) == len(set(pu.ky_than_elements))
        # Recompute nl
        ec = [0, 0, 0, 0, 0]
        for s_i in (ys, ms, ds, hs):
            ec[stem_el_i[s_i]] += 1
        for b_i in (yb, mb, db, hb):
            ec[branch_el_i[b_i]] += 1
        ng = max(nl_order_idx, key=lambda i: ec[i])
        assert nl.nguyen_element == FIVE_ELEMENTS[ng]
        cur = ng
        cl = 1
        f_blocked = False
        for _k in range(5):
            nxt = _SHENG_I[cur]
            if nxt == ng or cl >= 5:
                break
            if ec[nxt] > 0:
                cur = nxt
                cl += 1
            else:
                f_blocked = True
                break
        assert len(nl.luu_chain) == cl and nl.diem_dich == FIVE_ELEMENTS[cur]
        t_m_cuong, t_m_tai, t_m_sat, t_m_vuong = tong_masks[d_el]
        if an + ty >= 4.5 and an >= 2.0 and ty >= 2.0 and kt <= 2.0:
            f_hi_mask = t_m_cuong
        elif tc < 1.5 and tai >= 3.5 and tai > quan and an < 1.5:
            f_hi_mask = t_m_tai
        elif tc < 1.5 and quan >= 3.5 and quan > tai and an < 2.0:
            f_hi_mask = t_m_sat
        elif ty >= 3.5 and tai < 1.0 and quan < 1.0 and an < 2.5:
            f_hi_mask = t_m_vuong
        else:
            f_hi_mask = dung_mask_tbl[d_el][f_pi]
        f_sc = 8.5 if (f_hi_mask & (1 << cur)) else (7.0 if cur == d_el else (4.0 if f_blocked else 5.0))
        assert nl.cat_hung_score == f_sc

    return {
        "total_charts": total,
        "phu_uc_route": {
            "strength": {
                "nhược": {"count": pu_str[0], "pct": _pct(pu_str[0], total)},
                "vượng": {"count": pu_str[1], "pct": _pct(pu_str[1], total)},
                "trung_hòa": {"count": pu_str[2], "pct": _pct(pu_str[2], total)},
            },
            "by_path": {
                path_ids[i]: {"count": pu_path[i], "pct": _pct(pu_path[i], total)}
                for i in range(len(path_ids))
            },
            "fallback_nhuoc_thieu_tro": {
                "count": fallback_tai_le2,
                "pct_of_all": _pct(fallback_tai_le2, total),
                "tai_exactly_zero_count": fallback_tai_zero,
                "tai_exactly_zero_pct_of_all": _pct(fallback_tai_zero, total),
                "note": "Đã tách sang PATH_NHUOC_THIEU_TRO từ #917 (không còn gán nhầm vào NHƯỢC_TÀI_TRÙNG_ĐIỆP_ẤN_BỊ_KHẮC).",
            },
            "duplicate_elements_bug": {
                "dung_than_has_dup": {"count": dung_dup_cnt, "pct": _pct(dung_dup_cnt, total)},
                "ky_than_has_dup": {"count": ky_dup_cnt, "pct": _pct(ky_dup_cnt, total)},
                "note": "Đã khử trùng từ #917 và dùng chung resolve_thap_than_element() từ #922.",
            },
            "n_paths_defined": len(ALL_PATHS),
            "n_paths_routed": len(paths_list),
        },
        "nguyen_luu_trace": {
            "score_distribution": {
                str(k): {"count": nl_score[k], "pct": _pct(nl_score[k], total)}
                for k in (8.5, 7.0, 5.0, 4.0)
            },
            "chain_length": {
                str(k): {"count": nl_len[k], "pct": _pct(nl_len[k], total)}
                for k in range(1, 6)
            },
            "blocked_count": nl_blocked,
            "blocked_pct": _pct(nl_blocked, total),
            "diem_dich_la_hi_than_count": nl_hi,
            "diem_dich_la_hi_than_pct": _pct(nl_hi, total),
            "diem_dich_la_dm_count": nl_dm,
            "diem_dich_la_dm_pct": _pct(nl_dm, total),
            "top_patterns": [
                {"pattern": k, "count": v, "pct": _pct(v, total)}
                for k, v in nl_pat.most_common(6)
            ],
            "docstring_hygiene_note": "Đã dọn ví dụ cá nhân trong chú thích đầu nguyen_luu_trace.py từ #917 (chỉ còn ví dụ giả lập tổng quát).",
        },
        "parity_checked_charts": 200,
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


def _eval_external() -> dict[str, Any]:
    # 1. Trích Thiên Tủy 386 / 219
    raw = doc_bo_do()
    assert len(raw) == 386
    cache: dict[str, dict[str, Any]] = {}
    seen: set[str] = set()
    recs: list[dict[str, Any]] = []
    for tru, moc, tot, _trich in raw:
        if tru not in cache:
            pf = _pillars_full(_pillars_from_str(tru))
            pu = route_phu_uc({"pillars": pf})
            nl = trace_nguyen_luu({"pillars": pf})
            cache[tru] = {
                "pu_dung": set(pu.dung_than_elements),
                "pu_ky": set(pu.ky_than_elements),
                "pu_path": pu.path_id,
                "nl_score": nl.cat_hung_score,
                "nl_hi": nl.diem_dich_la_hi_than,
                "nl_blocked": bool(nl.chan_tro_element),
            }
        info = cache[tru]
        w = _hanh_cua_van(moc)
        dom = max(HANH, key=lambda h: w[h])
        recs.append({
            "tru": tru,
            "is_first": int(tru not in seen),
            "tot": int(bool(tot)),
            "pu_dung_hit": int(dom in info["pu_dung"]),
            "pu_ky_hit": int(dom in info["pu_ky"]),
            "nl_score": info["nl_score"],
            "nl_score_85": int(info["nl_score"] == 8.5),
            "nl_blocked": int(info["nl_blocked"]),
        })
        seen.add(tru)

    def _ttt_slice(sub: list[dict[str, Any]], label: str) -> dict[str, Any]:
        scores = [r["nl_score"] for r in sub]
        tots = [r["tot"] for r in sub]
        sp_r, sp_p = stats.spearmanr(scores, tots)
        by_sc = {
            str(s): {
                "fav": sum(r["tot"] for r in sub if r["nl_score"] == s),
                "n": sum(1 for r in sub if r["nl_score"] == s),
                "pct": _pct(sum(r["tot"] for r in sub if r["nl_score"] == s), sum(1 for r in sub if r["nl_score"] == s)),
            }
            for s in (8.5, 7.0, 5.0, 4.0)
        }
        return {
            "label": label,
            "n_rows": len(sub),
            "phu_uc_dung_hit": _fisher_pair(sub, "pu_dung_hit"),
            "phu_uc_ky_hit": _fisher_pair(sub, "pu_ky_hit"),
            "nguyen_luu_85_vs_rest": _fisher_pair(sub, "nl_score_85"),
            "nguyen_luu_blocked": _fisher_pair(sub, "nl_blocked"),
            "nguyen_luu_spearman": {"r": round(float(sp_r), 4), "p": round(float(sp_p), 6)},
            "nguyen_luu_by_score": by_sc,
        }

    # 2. Thiệu Vĩ Hoa 61 lá
    all_61 = list(VI_DU) + list(VI_DU_CHUONG_13) + list(VI_DU_CHUONG_23)
    assert len(all_61) == 61
    c = Counter()
    for _idx, _pg, _gd, tru_s, sach_tag, sach_dung, sach_ky, _note in all_61:
        pf = _pillars_full(_pillars_from_str(tru_s))
        pu = route_phu_uc({"pillars": pf})
        nl = trace_nguyen_luu({"pillars": pf})
        c["n"] += 1
        if sach_tag in ("vuong", "nhuoc"):
            c["n_vn"] += 1
            if (pu.strength_tag == "vượng" and sach_tag == "vuong") or (pu.strength_tag == "nhược" and sach_tag == "nhuoc"):
                c["vn_exact"] += 1
            if pu.strength_tag == "trung_hòa":
                c["vn_trung_hoa"] += 1
        d_set = set(pu.dung_than_elements)
        k_set = set(pu.ky_than_elements)
        if d_set & set(sach_dung):
            c["pu_dung_any_hit"] += 1
        if d_set & set(sach_ky):
            c["pu_dung_hits_sach_ky"] += 1
        if k_set & set(sach_dung):
            c["pu_ky_hits_sach_dung"] += 1
        if nl.diem_dich_la_hi_than:
            c["nl_85"] += 1
        if nl.chan_tro_element:
            c["nl_blocked"] += 1

    return {
        "ttt_all_386": _ttt_slice(recs, "all_386"),
        "ttt_first_219": _ttt_slice([r for r in recs if r["is_first"]], "first_219"),
        "svh_61": {
            "n": c["n"],
            "n_vn": c["n_vn"],
            "pu_strength_exact": f"{c['vn_exact']}/{c['n_vn']}",
            "pu_strength_exact_pct": _pct(c["vn_exact"], c["n_vn"]),
            "pu_strength_trung_hoa_count": c["vn_trung_hoa"],
            "pu_dung_any_hit": c["pu_dung_any_hit"],
            "pu_dung_any_hit_pct": _pct(c["pu_dung_any_hit"], c["n"]),
            "pu_dung_hits_sach_ky": c["pu_dung_hits_sach_ky"],
            "pu_dung_hits_sach_ky_pct": _pct(c["pu_dung_hits_sach_ky"], c["n"]),
            "pu_ky_hits_sach_dung": c["pu_ky_hits_sach_dung"],
            "pu_ky_hits_sach_dung_pct": _pct(c["pu_ky_hits_sach_dung"], c["n"]),
            "nl_score_85_count": c["nl_85"],
            "nl_score_85_pct": _pct(c["nl_85"], c["n"]),
            "nl_blocked_count": c["nl_blocked"],
            "nl_blocked_pct": _pct(c["nl_blocked"], c["n"]),
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    out = {
        "dot": 37,
        "scope": "Kiểm toán định lượng 2 mô-đun còn lại (phu_uc_route, nguyen_luu_trace) trên toàn bộ 518.400 bộ hợp lệ, 386/219 dòng Trích Thiên Tủy và 61 lá Thiệu Vĩ Hoa",
        "zero_pii": True,
        "zero_llm": True,
        "tn81_exact_518400": _enumerate_518400_phu_uc_nl(),
        "tn82_external_ttt_and_svh": _eval_external(),
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all(write=True)
    print(json.dumps(res, ensure_ascii=False, indent=2))
