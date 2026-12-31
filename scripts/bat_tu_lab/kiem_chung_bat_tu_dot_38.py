# -*- coding: utf-8 -*-
"""Đợt 156 — Chuyên khảo 38 (TN83–TN84):
Kiểm định định lượng `2` nhóm mệnh đề nền tảng trong `di_biet_sach.py` & `suc_dung_than.py`:
- TN83 (*Cái đầu* / *Tiết cước* trong một *Đại vận*, *Trích Thiên Tủy* tr. 197–198):
  - Phân bố chính xác `5` kiểu quan hệ *Can–Chi* trên `60` Hoa Giáp (`ty_hoa`, `can_sinh_chi`,
    `chi_sinh_can`, `cai_dau`, `tiet_cuoc`).
  - Kiểm định trên trọn `269` dòng đủ *Can–Chi* (và `144` không xung, `109` câu đầu sạch cụm,
    `CMH` phân tầng theo *Lục Xung* và `n_full`, `MC = 20.000` hoán vị cấp lá, `SEED = 20261231`).
- TN84 (*Thương quan kiến Quan*, *Quan Sát hỗn tạp* & độ có lực của *Dụng thần*):
  - Tỷ lệ nền chính xác trên `518.400` bộ hợp lệ cho `tqgq`, `tqgq` có/không *Tài*, `qsht`
    (tính trên `3` can lộ + `4` chi tàng, bỏ *Nhật can*).
  - Kiểm chứng trên `386` / `219` lời bình *Trích Thiên Tủy* xem `tqgq`, `qsht` và `3` cờ
    `suc_dung_than` (`thau`, `co_goc`, `bi_dung` của *Dụng thần* phép tính điểm) có tạo khác biệt
    thống kê hay không (`Fisher exact`).

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không sửa mã sản phẩm.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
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
from engine.bat_tu.dieu_hau_bang import CHI_CUA_THANG
from engine.bat_tu.do_vuong import CAC_TRU, LUC_XUNG, danh_gia_nhat_chu
from engine.bat_tu.dung_than import chon_dung_than
from engine.bat_tu.nguyen_ly_do import doc_bo_do
from engine.bat_tu.suc_dung_than import suc_dung_than
from engine.bat_tu.thap_than import thap_than_of

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-38.json"
_SEED = 20261231
_MC_PERMS = 20_000
_FULL_PAIR_RE = re.compile(r"^(" + "|".join(HEAVENLY_STEMS) + r")\s+(" + "|".join(EARTHLY_BRANCHES) + r")$")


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


def _stem_branch_rel(stem: str, branch: str) -> str:
    se = STEM_ELEMENT[stem]
    be = BRANCH_ELEMENT[branch].lower()
    if se == be:
        return "ty_hoa"
    if ELEMENT_GENERATES[se] == be:
        return "can_sinh_chi"
    if ELEMENT_GENERATES[be] == se:
        return "chi_sinh_can"
    if ELEMENT_CONTROLS[se] == be:
        return "cai_dau"
    return "tiet_cuoc"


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


def _cmh_2x2(tables: list[tuple[int, int, int, int]]) -> dict[str, Any]:
    # (a, b, c, d): [[treated_pos, treated_neg], [ctrl_pos, ctrl_neg]]
    num = var = or_num = or_den = 0.0
    for a, b, c, d in tables:
        n = a + b + c + d
        if n <= 1:
            continue
        r1 = a + b; r2 = c + d; c1 = a + c; c2 = b + d
        num += a - r1 * c1 / n
        var += r1 * r2 * c1 * c2 / (n * n * (n - 1))
        or_num += a * d / n
        or_den += b * c / n
    chi2 = (num * num) / var if var > 0 else 0.0
    p_val = float(stats.chi2.sf(chi2, 1)) if var > 0 else 1.0
    or_mh = (or_num / or_den) if or_den > 0 else 0.0
    return {"chi2": round(chi2, 4), "or_mh": round(or_mh, 4), "p_two_sided": round(p_val, 6)}


def _strat_tables(sub: list[dict[str, Any]], key: str, strat_fn) -> list[tuple[int, int, int, int]]:
    groups: dict[Any, list[dict[str, Any]]] = {}
    for r in sub:
        groups.setdefault(strat_fn(r), []).append(r)
    out = []
    for rows in groups.values():
        a = sum(1 for r in rows if r[key] and r["tot"])
        b = sum(1 for r in rows if r[key] and not r["tot"])
        c = sum(1 for r in rows if not r[key] and r["tot"])
        d = sum(1 for r in rows if not r[key] and not r["tot"])
        out.append((a, b, c, d))
    return out


def _mc_chart_perm(sub: list[dict[str, Any]], key: str, seed: int) -> dict[str, Any]:
    # Hoán vị nhãn `tot` trong phạm vi cấp lá (bảo toàn cụm lá).
    charts: dict[str, list[dict[str, Any]]] = {}
    for r in sub:
        charts.setdefault(r["tru"], []).append(r)
    keys = sorted(charts)
    n_c = len(keys)
    c_n = np.array([len(charts[k]) for k in keys], dtype=np.float64)
    c_tot = np.array([sum(r["tot"] for r in charts[k]) for k in keys], dtype=np.float64)
    c_x = np.array([sum(r[key] for r in charts[k]) for k in keys], dtype=np.float64)
    c_xy = np.array([sum(r[key] * r["tot"] for r in charts[k]) for k in keys], dtype=np.float64)
    obs_1 = c_xy.sum() / c_x.sum()
    obs_0 = (c_tot.sum() - c_xy.sum()) / (c_n.sum() - c_x.sum())
    obs_diff = obs_1 - obs_0

    # Chỉ số cấp lá: hoán vị vector (x_rate) giữa các lá bằng tỷ lệ x_i / n_i là chưa chính xác khi n_i khác nhau;
    # thay vào đó dùng hoán vị nhãn `tot` trên từng dòng của lá? Chuẩn nhất giống Ch. 31: hoán vị nhãn kết quả `tot` giữa các lá khi giữ nguyên cấu trúc `x` từng lá (hoặc đổi ngẫu nhiên toàn cụm lá)!
    # Chuẩn Ch. 31: hoán vị tỷ lệ `y_bar_c` cấp lá — ở đây ta gán lại `tot_c / n_c` và trọng số `n_c` để kiểm tra mối liên hệ giữa cụm `x` và cụm `y`.
    rates_c = c_tot / c_n
    rng = np.random.default_rng(seed)
    n1 = c_x.sum()
    n0 = c_n.sum() - n1
    ge = 0
    for _ in range(_MC_PERMS):
        perm = rng.permutation(n_c)
        r_p = rates_c[perm]
        p_xy = float((c_x * r_p).sum())
        p_tot = float((c_n * r_p).sum())
        d = (p_xy / n1) - ((p_tot - p_xy) / n0)
        if abs(d) >= abs(obs_diff) - 1e-12:
            ge += 1
    return {
        "obs_diff_pp": round(100.0 * obs_diff, 2),
        "mc_p_two_sided": round((ge + 1) / (_MC_PERMS + 1), 6),
    }


def _tn83_cai_dau_tiet_cuoc() -> dict[str, Any]:
    # Phân bố nền chính xác trên 60 Hoa Giáp
    jg_rel = Counter(
        _stem_branch_rel(HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12])
        for i in range(60)
    )
    raw = doc_bo_do()
    assert len(raw) == 386

    # Đếm n_full mỗi lá để kiểm phân tầng giống Ch. 32
    n_full_by_tru = Counter()
    for tru, moc, _tot, _tr in raw:
        if any(_FULL_PAIR_RE.match(t.strip()) for t in moc):
            n_full_by_tru[tru] += 1

    seen_full: set[str] = set()
    rows_269: list[dict[str, Any]] = []
    for tru, moc, tot, _tr in raw:
        full_tokens = [t.strip() for t in moc if _FULL_PAIR_RE.match(t.strip())]
        if not full_tokens:
            continue
        p = _pillars_from_str(tru)
        rels = [_stem_branch_rel(*tk.split()) for tk in full_tokens]
        brs = [tk.split()[1] for tk in full_tokens]
        xung = int(any(frozenset((vb, p[k]["branch"])) in LUC_XUNG for vb in brs for k in CAC_TRU))
        # Chỉ tính cờ duy nhất nếu tất cả token đủ can-chi cùng loại (hầu hết chỉ có 1 token)
        rel_primary = rels[0]
        rows_269.append({
            "tru": tru,
            "is_first": int(tru not in seen_full),
            "tot": int(bool(tot)),
            "xung": xung,
            "n_full": n_full_by_tru[tru],
            "rel": rel_primary,
            "cai_dau": int(rel_primary == "cai_dau"),
            "tiet_cuoc": int(rel_primary == "tiet_cuoc"),
            "khac_any": int(rel_primary in ("cai_dau", "tiet_cuoc")),
            "sinh_any": int(rel_primary in ("can_sinh_chi", "chi_sinh_can")),
            "ty_hoa": int(rel_primary == "ty_hoa"),
        })
        seen_full.add(tru)

    # Ghi nhận đúng số dòng có >= 1 token can-chi đầy đủ trong `doc_bo_do()`
    no_xung = [r for r in rows_269 if not r["xung"]]
    first_full = [r for r in rows_269 if r["is_first"]]

    by_5 = {}
    for rel in ("ty_hoa", "can_sinh_chi", "chi_sinh_can", "cai_dau", "tiet_cuoc"):
        sub = [r for r in rows_269 if r["rel"] == rel]
        by_5[rel] = {"fav": sum(r["tot"] for r in sub), "n": len(sub), "pct": _pct(sum(r["tot"] for r in sub), len(sub))}

    mc_cd = _mc_chart_perm(rows_269, "cai_dau", _SEED)
    mc_tc = _mc_chart_perm(rows_269, "tiet_cuoc", _SEED + 1)

    return {
        "base_60_hoa_giap": {k: {"count": v, "pct": _pct(v, 60)} for k, v in sorted(jg_rel.items())},
        "n_rows_full_pair": len(rows_269),
        "n_charts_full_pair": len({r["tru"] for r in rows_269}),
        "n_no_xung": len(no_xung),
        "n_first_full": len(first_full),
        "by_5_types_all": by_5,
        "all_rows": {
            "cai_dau": _fisher_pair(rows_269, "cai_dau"),
            "tiet_cuoc": _fisher_pair(rows_269, "tiet_cuoc"),
            "khac_any": _fisher_pair(rows_269, "khac_any"),
            "ty_hoa": _fisher_pair(rows_269, "ty_hoa"),
        },
        "no_xung_rows": {
            "cai_dau": _fisher_pair(no_xung, "cai_dau"),
            "tiet_cuoc": _fisher_pair(no_xung, "tiet_cuoc"),
            "khac_any": _fisher_pair(no_xung, "khac_any"),
        },
        "first_entry_rows": {
            "cai_dau": _fisher_pair(first_full, "cai_dau"),
            "tiet_cuoc": _fisher_pair(first_full, "tiet_cuoc"),
            "khac_any": _fisher_pair(first_full, "khac_any"),
        },
        "cmh_strat_xung": {
            "cai_dau": _cmh_2x2(_strat_tables(rows_269, "cai_dau", lambda r: r["xung"])),
            "tiet_cuoc": _cmh_2x2(_strat_tables(rows_269, "tiet_cuoc", lambda r: r["xung"])),
        },
        "cmh_strat_n_full": {
            "cai_dau": _cmh_2x2(_strat_tables(rows_269, "cai_dau", lambda r: min(r["n_full"], 2))),
            "tiet_cuoc": _cmh_2x2(_strat_tables(rows_269, "tiet_cuoc", lambda r: min(r["n_full"], 2))),
        },
        "mc_chart_perm_bonf_m2": {
            "cai_dau": {**mc_cd, "p_bonf": round(min(1.0, mc_cd["mc_p_two_sided"] * 2), 6)},
            "tiet_cuoc": {**mc_tc, "p_bonf": round(min(1.0, mc_tc["mc_p_two_sided"] * 2), 6)},
        },
    }


def _tn84_tqgq_qsht_and_sdt() -> dict[str, Any]:
    # 1. Tỷ lệ nền chính xác trên 518.400 bộ hợp lệ (3 can lộ + 4 chi tàng, bỏ Nhật can)
    month_start = [2, 4, 6, 8, 0]
    hour_start = [0, 2, 4, 6, 8]
    pairs_60 = [(si, bi) for si in range(10) for bi in range(12) if (si % 2) == (bi % 2)]
    month_by_ys = [
        [((month_start[ys % 5] + k) % 10, EARTHLY_BRANCHES.index(CHI_CUA_THANG[k])) for k in range(12)]
        for ys in range(10)
    ]
    hour_by_ds = [
        [((hour_start[ds % 5] + k) % 10, k) for k in range(12)]
        for ds in range(10)
    ]
    # Bitmask cho 4 cờ: 0=Thương Quan, 1=Chính Quan, 2=Thất Sát, 3=Tài (Chính/Thiên Tài)
    def _mask_tt(tt: str) -> int:
        if tt == "Thương Quan": return 1
        if tt == "Chính Quan": return 2
        if tt == "Thất Sát": return 4
        if tt in ("Chính Tài", "Thiên Tài"): return 8
        return 0

    stem_m = [[_mask_tt(thap_than_of(HEAVENLY_STEMS[ds], HEAVENLY_STEMS[si])) for si in range(10)] for ds in range(10)]
    br_m = []
    for ds in range(10):
        sn = HEAVENLY_STEMS[ds]
        row = []
        for bi in range(12):
            m = 0
            for hs in BRANCH_HIDDEN_STEMS[EARTHLY_BRANCHES[bi]]:
                m |= _mask_tt(thap_than_of(sn, hs))
            row.append(m)
        br_m.append(row)

    # 720 (year, month) và 72 (day, hour) mỗi ds -> gộp mask (0..15) để đếm chính xác 518.400 trong <0.05s!
    ym_all = [(ys, yb, ms, mb) for ys, yb in pairs_60 for ms, mb in month_by_ys[ys]]
    assert len(ym_all) == 720
    dh_by_ds: dict[int, list[tuple[int, int, int]]] = {ds: [] for ds in range(10)}
    for ds, db in pairs_60:
        for hs, hb in hour_by_ds[ds]:
            dh_by_ds[ds].append((db, hs, hb))

    total = 0
    vis_cnt = Counter()
    all_cnt = Counter()
    for ds in range(10):
        sm = stem_m[ds]; bm = br_m[ds]
        # Visible-only (3 can lộ)
        ym_vc = Counter(sm[ys] | sm[ms] for ys, _yb, ms, _mb in ym_all)
        dh_vc = Counter(sm[hs] for _db, hs, _hb in dh_by_ds[ds])
        for m1, c1 in ym_vc.items():
            for m2, c2 in dh_vc.items():
                m = m1 | m2
                w = c1 * c2
                if (m & 3) == 3:
                    vis_cnt["tqgq"] += w
                    if m & 8:
                        vis_cnt["tqgq_co_tai"] += w
                    else:
                        vis_cnt["tqgq_khong_tai"] += w
                if (m & 6) == 6:
                    vis_cnt["qsht"] += w
        # Surface + hidden (3 can lộ + 4 chi tàng)
        ym_ac = Counter(sm[ys] | sm[ms] | bm[yb] | bm[mb] for ys, yb, ms, mb in ym_all)
        dh_ac = Counter(sm[hs] | bm[db] | bm[hb] for db, hs, hb in dh_by_ds[ds])
        for m1, c1 in ym_ac.items():
            for m2, c2 in dh_ac.items():
                m = m1 | m2
                w = c1 * c2
                total += w
                if (m & 3) == 3:
                    all_cnt["tqgq"] += w
                    if m & 8:
                        all_cnt["tqgq_co_tai"] += w
                    else:
                        all_cnt["tqgq_khong_tai"] += w
                if (m & 6) == 6:
                    all_cnt["qsht"] += w
    assert total == 518_400

    # 2. Kiểm định trên 386 / 219 dòng Trích Thiên Tủy
    raw = doc_bo_do()
    cache: dict[str, dict[str, Any]] = {}
    seen: set[str] = set()
    recs: list[dict[str, Any]] = []
    for tru, moc, tot, _tr in raw:
        if tru not in cache:
            p_raw = _pillars_from_str(tru)
            pf = _pillars_full(p_raw)
            ds_name = p_raw["day"]["stem"]
            tts_vis = {thap_than_of(ds_name, p_raw[k]["stem"]) for k in ("year", "month", "hour")}
            tts_all = set(tts_vis) | {
                thap_than_of(ds_name, hs)
                for k in CAC_TRU
                for hs in BRANCH_HIDDEN_STEMS[p_raw[k]["branch"]]
            }
            dg = danh_gia_nhat_chu(pf)
            cc = classify_cach_cuc(pf, ds_name)
            db_cat = nhan_cach_dac_biet(pf, dg)
            dt = chon_dung_than(danh_gia=dg, cach_cuc=cc, cach_dac_biet=db_cat, day_stem=ds_name, month_branch=p_raw["month"]["branch"])
            sdt = suc_dung_than(pf, dt["dung_than_element"], dg)
            cache[tru] = {
                "tqgq_vis": int("Thương Quan" in tts_vis and "Chính Quan" in tts_vis),
                "qsht_vis": int("Chính Quan" in tts_vis and "Thất Sát" in tts_vis),
                "tqgq_all": int("Thương Quan" in tts_all and "Chính Quan" in tts_all),
                "tqgq_all_no_tai": int("Thương Quan" in tts_all and "Chính Quan" in tts_all and not ("Chính Tài" in tts_all or "Thiên Tài" in tts_all)),
                "qsht_all": int("Chính Quan" in tts_all and "Thất Sát" in tts_all),
                "sdt_thau": int(bool(sdt["thau"])),
                "sdt_co_goc": int(bool(sdt["co_goc"])),
                "sdt_bi_dung": int(bool(sdt["bi_dung"])),
            }
        recs.append({
            "tru": tru,
            "is_first": int(tru not in seen),
            "tot": int(bool(tot)),
            **cache[tru],
        })
        seen.add(tru)

    def _eval_slice(sub: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "n_rows": len(sub),
            "tqgq_vis": _fisher_pair(sub, "tqgq_vis"),
            "qsht_vis": _fisher_pair(sub, "qsht_vis"),
            "tqgq_all": _fisher_pair(sub, "tqgq_all"),
            "tqgq_all_no_tai": _fisher_pair(sub, "tqgq_all_no_tai"),
            "qsht_all": _fisher_pair(sub, "qsht_all"),
            "sdt_thau": _fisher_pair(sub, "sdt_thau"),
            "sdt_co_goc": _fisher_pair(sub, "sdt_co_goc"),
            "sdt_bi_dung": _fisher_pair(sub, "sdt_bi_dung"),
        }

    return {
        "base_518400": {
            "total_charts": total,
            "visible_3_stems": {k: {"count": vis_cnt[k], "pct": _pct(vis_cnt[k], total)} for k in ("tqgq", "tqgq_co_tai", "tqgq_khong_tai", "qsht")},
            "surface_plus_hidden": {k: {"count": all_cnt[k], "pct": _pct(all_cnt[k], total)} for k in ("tqgq", "tqgq_co_tai", "tqgq_khong_tai", "qsht")},
        },
        "ttt_all_386": _eval_slice(recs),
        "ttt_first_219": _eval_slice([r for r in recs if r["is_first"]]),
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    out = {
        "dot": 38,
        "scope": "Kiểm định Cái đầu / Tiết cước trong Đại vận (Trích Thiên Tủy tr. 197–198), Thương quan kiến Quan, Quan sát hỗn tạp và 3 cờ độ có lực của Dụng thần (suc_dung_than) trên 518.400 bộ hợp lệ & 386/219 dòng Trích Thiên Tủy",
        "zero_pii": True,
        "zero_llm": True,
        "seed": _SEED,
        "mc_perms": _MC_PERMS,
        "tn83_cai_dau_tiet_cuoc": _tn83_cai_dau_tiet_cuoc(),
        "tn84_tqgq_qsht_and_sdt": _tn84_tqgq_qsht_and_sdt(),
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all(write=True)
    print(json.dumps(res, ensure_ascii=False, indent=2))
