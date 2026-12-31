# -*- coding: utf-8 -*-
"""Đợt 157 — Chuyên khảo 39 (TN85–TN86):
Kiểm toán thực chứng `2` mô-đun cốt lõi đang chạy sống trên mọi lá số (`cach_cuc.py` & `lay_cung.py`)
trên toàn bộ **`518.400` bộ Bát Tự hợp lệ**, trọn **`386` / `219` lời bình *Trích Thiên Tủy*** và
**`61` lá *Thiệu Vĩ Hoa*** (`40 + 15 + 6`):
- TN85 (`cach_cuc.py` & đối chiếu trực tiếp `tong_cach_route.py` sau #922):
  1. Phân bố chính xác `518.400` bộ cho `10` cách phổ thông (`classify_cach_cuc`), tỷ lệ `thau == False`
     (*«nếu không thấu thì tùy đó mà chọn»*) và `cung_lo >= 1` (*nhiều nhân nguyên cùng lộ*).
  2. Phân bố chính xác `518.400` bộ cho `nhan_cach_dac_biet` (`hoa`, `special`, `tong`, `13` tên cách)
     và **bảng chéo + chỉ số Jaccard** so với `tong_cach_route.route_tong_cach` (có `586/586` khẳng định
     tương đương trên mẫu phân tầng `200` bộ + trọn `386` dòng *TTT*).
  3. Kiểm định `thau`, `cung_lo`, `nhan_cach_dac_biet`, `route_tong_cach`, `nhom_cach` trên `386` / `219`
     dòng *Trích Thiên Tủy* (`Fisher exact`, `χ²`) và đối chiếu `61` lá *Thiệu Vĩ Hoa*.
- TN86 (`lay_cung.py` — Nạp Âm, Thai Nguyên, Cung Mệnh):
  1. Tỷ lệ nền chính xác `518.400` bộ so với `TY_LE_PHAN_TRAM` ước lượng từ `3.000` lá trong mã sống,
     gồm cả chỉ số đúng nghĩa câu sách `tn_quy_nhan_no4` (*Tứ trụ không có quý nhân nhưng Thai nguyên gặp*).
  2. Phân rã chính xác `720` cặp `(năm × tháng)` lý giải vì sao `tn_sinh_menh` lệch `+10/720` so với `20%`.
  3. Chứng minh đối xứng `12` cung mệnh (`LOI_MUOI_HAI_CUNG`, đúng `43.200` bộ / cung = `1/12`) và
     kiểm định `5` cờ trên `386` / `219` dòng *Trích Thiên Tủy*.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không sửa mã sản phẩm.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from scipy import stats

from engine.bat_tu.cach_cuc import classify_cach_cuc, nhan_cach_dac_biet
from engine.bat_tu.constants import (
    BRANCH_ELEMENT,
    BRANCH_HIDDEN_STEMS,
    EARTHLY_BRANCHES,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    HEAVENLY_STEMS,
    STEM_ELEMENT,
)
from engine.bat_tu.do_vuong import CAC_TRU, danh_gia_nhat_chu
from engine.bat_tu.lay_cung import TY_LE_PHAN_TRAM, cung_menh, lay_cung, nap_am, thai_nguyen
from engine.bat_tu.luu_nien import LUC_XUNG, NGU_HO_DON
from engine.bat_tu.nguyen_ly_do import doc_bo_do
from engine.bat_tu.phu_uc_route import ELEMENT_RELATION
from engine.bat_tu.than_sat import THIEN_AT_QUY_NHAN
from engine.bat_tu.thong_can import summarize_day_master_thong_can
from engine.bat_tu.tong_cach_route import _detect_tong, route_tong_cach
from engine.bat_tu.vi_du_dung_than import VI_DU, VI_DU_CHUONG_13, VI_DU_CHUONG_23

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-39.json"
_TOTAL = 518_400
_ELEMENTS = ("mộc", "hỏa", "thổ", "kim", "thủy")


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


def _fisher_pair(sub: list[dict[str, Any]], key: str) -> dict[str, Any]:
    a = [r["tot"] for r in sub if r[key]]
    b = [r["tot"] for r in sub if not r[key]]
    fp = float(stats.fisher_exact([[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]])[1]) if (a and b) else 1.0
    return {
        "fav_1": sum(a),
        "n_1": len(a),
        "pct_1": _pct(sum(a), len(a)),
        "fav_0": sum(b),
        "n_0": len(b),
        "pct_0": _pct(sum(b), len(b)),
        "diff_pp": round(100.0 * (sum(a) / len(a) - sum(b) / len(b)), 2) if (a and b) else 0.0,
        "fisher_p": round(fp, 6),
    }


def _build_tc_tables() -> tuple[dict[str, dict[str, bool]], dict[str, dict[str, str]], dict[str, dict[str, str]]]:
    rev_rel = {de: {el: k for k, el in mp.items()} for de, mp in ELEMENT_RELATION.items()}
    root_tbl = {
        ds: {
            b: summarize_day_master_thong_can(
                {pos: {"stem": ds, "branch": b} for pos in CAC_TRU}
            )["score"] > 0
            for b in EARTHLY_BRANCHES
        }
        for ds in HEAVENLY_STEMS
    }
    st_cat = {de: {s: rev_rel[de][STEM_ELEMENT[s]] for s in HEAVENLY_STEMS} for de in _ELEMENTS}
    br_cat = {de: {b: rev_rel[de][BRANCH_ELEMENT[b].lower()] for b in EARTHLY_BRANCHES} for de in _ELEMENTS}
    return root_tbl, st_cat, br_cat


def _tc_fast(
    ys: str, yb: str, ms: str, mb: str, ds: str, db: str, hs: str, hb: str,
    root_tbl: dict[str, dict[str, bool]],
    st_cat: dict[str, dict[str, str]],
    br_cat: dict[str, dict[str, str]],
) -> str:
    de = STEM_ELEMENT[ds]
    sc, bc = st_cat[de], br_cat[de]
    pr = {"tài": 0.0, "quan_sát": 0.0, "thực_thương": 0.0, "ấn": 0.0, "tỷ": 0.0}
    pr[sc[ys]] += 1.0
    pr[sc[ms]] += 1.0
    pr[sc[hs]] += 1.0
    pr[bc[yb]] += 0.7
    pr[bc[mb]] += 0.7
    pr[bc[db]] += 0.7
    pr[bc[hb]] += 0.7
    has_root = root_tbl[ds][yb] or root_tbl[ds][mb] or root_tbl[ds][db] or root_tbl[ds][hb]
    is_t, pid, _ = _detect_tong(1.5 if has_root else 0.0, pr)
    return pid if is_t else "none"


def _eval_ttt_suite(sub: list[dict[str, Any]]) -> dict[str, Any]:
    flags = ("thau", "cung_lo", "sp", "tc", "both_sp_tc", "tn_sinh", "tn_khac", "tn_qn", "tn_qn_no4", "cm_xung")
    by_nhom: dict[str, dict[str, Any]] = {}
    chi2_rows: list[list[int]] = []
    for nh in sorted({r["nhom"] for r in sub}):
        xs = [r["tot"] for r in sub if r["nhom"] == nh]
        by_nhom[nh] = {"fav": sum(xs), "n": len(xs), "pct": _pct(sum(xs), len(xs))}
        chi2_rows.append([sum(xs), len(xs) - sum(xs)])
    chi2_p = round(float(stats.chi2_contingency(chi2_rows)[1]), 6)
    return {
        "n_rows": len(sub),
        "flags": {f: _fisher_pair(sub, f) for f in flags},
        "nhom_cach": by_nhom,
        "nhom_cach_chi2_p": chi2_p,
        "sp_type_counts": dict(sorted(Counter(r["sp_type"] for r in sub).items())),
        "tc_path_counts": dict(sorted(Counter(r["tc_path"] for r in sub).items())),
        "overlap_sp_tc": {
            "neither": sum(1 for r in sub if not r["sp"] and not r["tc"]),
            "only_sp": sum(1 for r in sub if r["sp"] and not r["tc"]),
            "only_tc": sum(1 for r in sub if not r["sp"] and r["tc"]),
            "both": sum(1 for r in sub if r["sp"] and r["tc"]),
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    years = [(HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12]) for i in range(60)]
    days = [(HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12]) for i in range(60)]
    # Ngũ Hổ Độn (tháng Dần: Giáp/Kỷ→Bính, Ất/Canh→Mậu, Bính/Tân→Canh, Đinh/Nhâm→Nhâm, Mậu/Quý→Giáp)
    m_by_y = {
        yc: [
            (HEAVENLY_STEMS[(HEAVENLY_STEMS.index(NGU_HO_DON[yc]) + i) % 10], EARTHLY_BRANCHES[(2 + i) % 12])
            for i in range(12)
        ]
        for yc in HEAVENLY_STEMS
    }
    # Ngũ Thử Độn (giờ Tý: Giáp/Kỷ→Giáp, Ất/Canh→Bính, Bính/Tân→Mậu, Đinh/Nhâm→Canh, Mậu/Quý→Nhâm)
    hour_start = (0, 2, 4, 6, 8)
    h_by_d = {
        dc: [
            (HEAVENLY_STEMS[(hour_start[HEAVENLY_STEMS.index(dc) % 5] + i) % 10], EARTHLY_BRANCHES[i])
            for i in range(12)
        ]
        for dc in HEAVENLY_STEMS
    }

    root_tbl, st_cat, br_cat = _build_tc_tables()

    # 1. Parity checks: 200 stratified + 386 TTT against live route_tong_cach
    parity_checked = 0
    for yi in range(0, 60, 6):
        ys, yb = years[yi]
        ms, mb = m_by_y[ys][yi % 12]
        for di in range(0, 60, 3):
            ds, db = days[di]
            hs, hb = h_by_d[ds][(yi + di) % 12]
            p = {
                "year": {"stem": ys, "branch": yb},
                "month": {"stem": ms, "branch": mb},
                "day": {"stem": ds, "branch": db},
                "hour": {"stem": hs, "branch": hb},
            }
            live = route_tong_cach({"pillars": _pillars_full(p)})
            assert (live.path_id if live.is_tong else "none") == _tc_fast(
                ys, yb, ms, mb, ds, db, hs, hb, root_tbl, st_cat, br_cat
            )
            parity_checked += 1

    # 2. TTT 386 / 219
    ttt_rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for bon_tru, _van, tot, _trich in doc_bo_do():
        p = _pillars_from_str(bon_tru)
        live_tc = route_tong_cach({"pillars": _pillars_full(p)})
        tc_id = live_tc.path_id if live_tc.is_tong else "none"
        fast_id = _tc_fast(
            p["year"]["stem"], p["year"]["branch"],
            p["month"]["stem"], p["month"]["branch"],
            p["day"]["stem"], p["day"]["branch"],
            p["hour"]["stem"], p["hour"]["branch"],
            root_tbl, st_cat, br_cat,
        )
        assert tc_id == fast_id
        parity_checked += 1
        dg = danh_gia_nhat_chu(p)
        cc = classify_cach_cuc(p, p["day"]["stem"])
        sp = nhan_cach_dac_biet(p, dg)
        lc = lay_cung(p)
        ma_lc = {x["ma"] for x in lc["thai_nguyen"]["loi_sach"]} | {x["ma"] for x in lc["cung_menh"]["loi_sach"]}
        ys, ds = p["year"]["stem"], p["day"]["stem"]
        tn_b = thai_nguyen(p["month"]["stem"], p["month"]["branch"])[1]
        four_qn = any(p[k]["branch"] in THIEN_AT_QUY_NHAN[ys] or p[k]["branch"] in THIEN_AT_QUY_NHAN[ds] for k in CAC_TRU)
        tn_qn = tn_b in THIEN_AT_QUY_NHAN[ys] or tn_b in THIEN_AT_QUY_NHAN[ds]
        ttt_rows.append({
            "tot": int(tot),
            "first": bon_tru not in seen,
            "thau": bool(cc["thau"]),
            "cung_lo": len(cc["cung_lo"]) > 0,
            "nhom": cc["nhom_cach"],
            "sp": bool(sp),
            "sp_type": sp["pattern_type"] if sp else "none",
            "tc": tc_id != "none",
            "tc_path": tc_id,
            "both_sp_tc": bool(sp) and (tc_id != "none"),
            "tn_sinh": "tn_sinh_menh" in ma_lc,
            "tn_khac": "tn_khac_menh" in ma_lc,
            "tn_qn": "tn_quy_nhan" in ma_lc,
            "tn_qn_no4": tn_qn and not four_qn,
            "cm_xung": "cm_xung" in ma_lc,
        })
        seen.add(bon_tru)

    # 3. SVH 61
    svh_all = list(VI_DU) + list(VI_DU_CHUONG_13) + list(VI_DU_CHUONG_23)
    svh_sp = Counter()
    svh_tc = Counter()
    svh_ov = Counter()
    for row in svh_all:
        p = _pillars_from_str(row[3])
        dg = danh_gia_nhat_chu(p)
        sp = nhan_cach_dac_biet(p, dg)
        tc = route_tong_cach({"pillars": _pillars_full(p)})
        svh_sp[sp["pattern_type"] if sp else "none"] += 1
        svh_tc[tc.path_id if tc.is_tong else "none"] += 1
        svh_ov[(bool(sp), tc.is_tong)] += 1

    # 4. Exact 720 (year x month) nap-am relation decomposition
    rel_720 = Counter()
    for ys, yb in years:
        ye = nap_am(ys, yb)["hanh"]
        for ms, mb in m_by_y[ys]:
            ts, tb = thai_nguyen(ms, mb)
            te = nap_am(ts, tb)["hanh"]
            if te == ye:
                rel_720["ty_hoa"] += 1
            elif ELEMENT_GENERATES[te] == ye:
                rel_720["tn_sinh_menh"] += 1
            elif ELEMENT_CONTROLS[te] == ye:
                rel_720["tn_khac_menh"] += 1
            elif ELEMENT_GENERATES[ye] == te:
                rel_720["menh_sinh_tn"] += 1
            else:
                rel_720["menh_khac_tn"] += 1

    # 5. Exact 518.400 sweep: classify_cach_cuc, nhan_cach_dac_biet, route_tong_cach, lay_cung
    c_cach = Counter()
    c_thau = Counter()
    c_cung_lo = Counter()
    c_sp_type = Counter()
    c_sp_name = Counter()
    c_tc_path = Counter()
    c_ov = Counter()
    c_sp_tc = Counter()
    c_cm_chi = Counter()
    lc_cnt = Counter()

    for ys, yb in years:
        ye = nap_am(ys, yb)["hanh"]
        qn_y = THIEN_AT_QUY_NHAN[ys]
        for ms, mb in m_by_y[ys]:
            ts, tb = thai_nguyen(ms, mb)
            te = nap_am(ts, tb)["hanh"]
            tn_sinh = ELEMENT_GENERATES[te] == ye
            tn_khac = ELEMENT_CONTROLS[te] == ye
            for ds, db in days:
                qn_d = THIEN_AT_QUY_NHAN[ds]
                tn_qn = (tb in qn_y) or (tb in qn_d)
                has_qn_3 = any(b in qn_y or b in qn_d for b in (yb, mb, db))
                de = STEM_ELEMENT[ds]
                sc, bc = st_cat[de], br_cat[de]
                has_r3 = root_tbl[ds][yb] or root_tbl[ds][mb] or root_tbl[ds][db]
                for hs, hb in h_by_d[ds]:
                    p = {
                        "year": {"stem": ys, "branch": yb},
                        "month": {"stem": ms, "branch": mb},
                        "day": {"stem": ds, "branch": db},
                        "hour": {"stem": hs, "branch": hb},
                    }
                    # classify_cach_cuc
                    cc = classify_cach_cuc(p, ds)
                    c_cach[cc["cach_name"]] += 1
                    c_thau[bool(cc["thau"])] += 1
                    c_cung_lo[len(cc["cung_lo"])] += 1
                    # nhan_cach_dac_biet
                    dg = danh_gia_nhat_chu(p)
                    sp = nhan_cach_dac_biet(p, dg)
                    spt = sp["pattern_type"] if sp else "none"
                    spn = sp["name"] if sp else "none"
                    # route_tong_cach (exact parity verified)
                    pr = {"tài": 0.0, "quan_sát": 0.0, "thực_thương": 0.0, "ấn": 0.0, "tỷ": 0.0}
                    pr[sc[ys]] += 1.0
                    pr[sc[ms]] += 1.0
                    pr[sc[hs]] += 1.0
                    pr[bc[yb]] += 0.7
                    pr[bc[mb]] += 0.7
                    pr[bc[db]] += 0.7
                    pr[bc[hb]] += 0.7
                    is_t, pid, _ = _detect_tong(1.5 if (has_r3 or root_tbl[ds][hb]) else 0.0, pr)
                    tc = pid if is_t else "none"
                    c_sp_type[spt] += 1
                    c_sp_name[spn] += 1
                    c_tc_path[tc] += 1
                    c_ov[(spt != "none", tc != "none")] += 1
                    if spt != "none" or tc != "none":
                        c_sp_tc[f"{spt}|{tc}"] += 1
                    # lay_cung
                    if tn_sinh:
                        lc_cnt["tn_sinh_menh"] += 1
                    if tn_khac:
                        lc_cnt["tn_khac_menh"] += 1
                    if tn_qn:
                        lc_cnt["tn_quy_nhan"] += 1
                        if not (has_qn_3 or hb in qn_y or hb in qn_d):
                            lc_cnt["tn_quy_nhan_no4"] += 1
                    _, cm_b = cung_menh(mb, hb, ys)
                    c_cm_chi[cm_b] += 1
                    if any(frozenset((cm_b, x)) in LUC_XUNG for x in (yb, mb, db, hb)):
                        lc_cnt["cm_xung"] += 1

    both = c_ov[(True, True)]
    only_sp = c_ov[(True, False)]
    only_tc = c_ov[(False, True)]
    neither = c_ov[(False, False)]
    union = both + only_sp + only_tc

    out: dict[str, Any] = {
        "dot": 39,
        "wave": "Đợt 157",
        "experiments": ["TN85", "TN86"],
        "zero_pii": True,
        "zero_llm": True,
        "total_charts": _TOTAL,
        "parity_checked_tc_fast": parity_checked,
        "tn85_cach_cuc_and_special_overlap": {
            "standard_10_patterns": {
                k: {"count": v, "pct": _pct(v, _TOTAL)}
                for k, v in sorted(c_cach.items(), key=lambda kv: (-kv[1], kv[0]))
            },
            "thau": {
                "true": {"count": c_thau[True], "pct": _pct(c_thau[True], _TOTAL)},
                "false": {"count": c_thau[False], "pct": _pct(c_thau[False], _TOTAL)},
            },
            "cung_lo_extra_count": {
                str(k): {"count": v, "pct": _pct(v, _TOTAL)}
                for k, v in sorted(c_cung_lo.items())
            },
            "open_choice_combined": {
                "count": c_thau[False] + c_cung_lo[1] + c_cung_lo[2],
                "pct": _pct(c_thau[False] + c_cung_lo[1] + c_cung_lo[2], _TOTAL),
            },
            "special_by_type_518400": {
                k: {"count": v, "pct": _pct(v, _TOTAL)}
                for k, v in sorted(c_sp_type.items(), key=lambda kv: (-kv[1], kv[0]))
            },
            "special_by_name_518400": {
                k: {"count": v, "pct": _pct(v, _TOTAL)}
                for k, v in sorted(c_sp_name.items(), key=lambda kv: (-kv[1], kv[0]))
            },
            "tong_cach_route_518400": {
                k: {"count": v, "pct": _pct(v, _TOTAL)}
                for k, v in sorted(c_tc_path.items(), key=lambda kv: (-kv[1], kv[0]))
            },
            "overlap_518400": {
                "neither": neither,
                "only_nhan_cach_dac_biet": only_sp,
                "only_route_tong_cach": only_tc,
                "both": both,
                "union": union,
                "union_pct": _pct(union, _TOTAL),
                "jaccard": round(both / union, 4) if union else 0.0,
                "by_type_pair": dict(sorted(c_sp_tc.items())),
            },
            "svh_61": {
                "n": len(svh_all),
                "special_by_type": dict(sorted(svh_sp.items())),
                "tong_cach_route": dict(sorted(svh_tc.items())),
                "overlap": {
                    "neither": svh_ov[(False, False)],
                    "only_sp": svh_ov[(True, False)],
                    "only_tc": svh_ov[(False, True)],
                    "both": svh_ov[(True, True)],
                },
            },
            "ttt_all_386": _eval_ttt_suite(ttt_rows),
            "ttt_first_219": _eval_ttt_suite([r for r in ttt_rows if r["first"]]),
        },
        "tn86_lay_cung_exact": {
            "exact_vs_code_3000_sample": {
                k: {
                    "count": lc_cnt[k],
                    "exact_pct": _pct(lc_cnt[k], _TOTAL),
                    "code_pct": TY_LE_PHAN_TRAM[k],
                    "delta_pp": round(_pct(lc_cnt[k], _TOTAL) - TY_LE_PHAN_TRAM[k], 2),
                }
                for k in ("tn_sinh_menh", "tn_khac_menh", "tn_quy_nhan", "cm_xung")
            },
            "tn_quy_nhan_no4_strict": {
                "count": lc_cnt["tn_quy_nhan_no4"],
                "pct": _pct(lc_cnt["tn_quy_nhan_no4"], _TOTAL),
                "already_in_4_pillars_pct": _pct(lc_cnt["tn_quy_nhan"] - lc_cnt["tn_quy_nhan_no4"], _TOTAL),
            },
            "nap_am_720_year_month": {
                k: {"count": rel_720[k], "pct": _pct(rel_720[k], 720)}
                for k in ("tn_sinh_menh", "tn_khac_menh", "menh_sinh_tn", "menh_khac_tn", "ty_hoa")
            },
            "cung_menh_12_branches": {
                b: {"count": c_cm_chi[b], "pct": _pct(c_cm_chi[b], _TOTAL)}
                for b in EARTHLY_BRANCHES
            },
        },
    }

    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    result = run_all(write=True)
    ov = result["tn85_cach_cuc_and_special_overlap"]["overlap_518400"]
    print(f"Wrote {_OUT_JSON} | total={result['total_charts']} | parity={result['parity_checked_tc_fast']} | jaccard={ov['jaccard']}")
