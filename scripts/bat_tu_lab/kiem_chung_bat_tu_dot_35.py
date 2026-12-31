# -*- coding: utf-8 -*-
"""Đợt 147 — Chuyên khảo 35 (TN77–TN78):
Đối sánh gốc *Cùng Thông Bảo Giám* (`101` ô) vs `BANG_DIEU_HAU` (`120` ô), định lý
va chạm *Lục Xung* trên cả `4` trụ trên toàn bộ **`518.400` bộ Bát Tự**, và đấu trường
`5-fold GroupKFold` (nhóm theo lá) đối chiếu `Lục Xung`, `Phù ức`, `Tòng >= 80%` & `CTBG`:
- TN77: So sánh `101` ô chung (`can đầu` / `hành đầu`), liệt kê `19` ô thiếu trong `CTBG`,
  kiểm `CTBG` trên `Trích Thiên Tủy` (`ge80` vs `40–80%`), và tính **chính xác** xác suất
  một chi thuộc hành *Điều hầu* chính xung **ít nhất 1 trong 4 trụ** trên `518.400` bộ
  (so với kỳ vọng đều khi chọn ngẫu nhiên 1 chi trong 12 chi).
- TN78: Đấu trường `5-fold GroupKFold` (logistic `L2`, nhóm nghiêm theo mã lá `tru`) trên
  `353` dòng có Địa chi và `202` câu đầu sạch cụm (`Lục Xung`, `Phù ức`, `Tòng >= 80%`,
  `Lục Xung + Phù ức`, `Lục Xung + Tòng >= 80%`, `Lục Xung + Điều hầu`).

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không sửa bất kỳ mã sản phẩm nào.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

from engine.bat_tu.constants import BRANCH_ELEMENT, EARTHLY_BRANCHES, STEM_ELEMENT
from engine.bat_tu.dieu_hau_bang import BANG_DIEU_HAU, CHI_CUA_THANG
from engine.bat_tu.do_vuong import CAC_TRU, LUC_XUNG, tinh_do_vuong
from engine.bat_tu.nguyen_ly_do import HANH, _hanh_cua_van, doc_bo_do, vai_cua

_ROOT = Path(__file__).resolve().parents[2]
_CTBG_JSON = _ROOT / "engine/bat_tu/dieu_hau_cung_thong.json"
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-35.json"

_SEASONS = {"xuân": (1, 2, 3), "hạ": (4, 5, 6), "thu": (7, 8, 9), "đông": (10, 11, 12)}
_SEASON_OF = {m: s for s, ms in _SEASONS.items() for m in ms}


def _pct(num: int | float, den: int | float) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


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


def _logistic_fit_predict(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, l2: float = 0.5) -> np.ndarray:
    n, d = X_tr.shape
    Xa = np.hstack([np.ones((n, 1)), X_tr])
    Xb = np.hstack([np.ones((len(X_te), 1)), X_te])
    w = np.zeros(d + 1, dtype=np.float64)
    reg = np.eye(d + 1, dtype=np.float64) * l2
    reg[0, 0] = 0.0
    for _ in range(40):
        z = np.clip(Xa @ w, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        grad = Xa.T @ (p - y_tr) + reg @ w
        W = p * (1.0 - p) + 1e-8
        H = Xa.T @ (Xa * W[:, None]) + reg
        step = np.linalg.solve(H, grad)
        w -= step
        if np.max(np.abs(step)) < 1e-8:
            break
    return 1.0 / (1.0 + np.exp(-np.clip(Xb @ w, -30.0, 30.0)))


def _auroc(y: np.ndarray, p: np.ndarray) -> float:
    pos = p[y == 1]
    neg = p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    wins = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return float(wins / (len(pos) * len(neg)))


def _group_kfold_eval(sub: list[dict[str, Any]], cols: list[str], k: int = 5) -> dict[str, Any]:
    charts = sorted({r["tru"] for r in sub})
    fold_of = {c: i % k for i, c in enumerate(charts)}
    X = np.array([[float(r[c]) for c in cols] for r in sub], dtype=np.float64)
    y = np.array([int(r["tot"]) for r in sub], dtype=np.float64)
    folds = np.array([fold_of[r["tru"]] for r in sub], dtype=np.int32)
    oof = np.zeros(len(sub), dtype=np.float64)
    for f in range(k):
        tr = folds != f
        te = folds == f
        if te.any():
            oof[te] = _logistic_fit_predict(X[tr], y[tr], X[te], l2=0.5)
    oof_c = np.clip(oof, 1e-9, 1.0 - 1e-9)
    logloss = -float(np.mean(y * np.log(oof_c) + (1.0 - y) * np.log(1.0 - oof_c)))
    acc = float(np.mean((oof >= 0.5) == (y == 1)))
    return {
        "features": cols,
        "n_charts": len(charts),
        "n_rows": len(sub),
        "auroc": round(_auroc(y, oof), 4),
        "log_loss": round(logloss, 4),
        "accuracy_pct": round(100.0 * acc, 2),
    }


def _exact_518400_dh_clash() -> dict[str, Any]:
    """Mỗi tổ hợp (can ngày × tháng) ứng đúng 6 × 12 × 6 × 12 = 5.184 bộ hợp lệ:
    6 can năm cho mỗi can ngày (60 Hoa Giáp: 6×10 năm, 6×10 ngày × 12 tháng × 12 giờ -> 518.400).
    Thực chất Địa chi 3 trụ (năm, ngày, giờ) quét ĐỀU và ĐỘC LẬP 12 × 12 × 12 (chú ý trụ ngày: mỗi can ngày chỉ có 6 Địa chi hợp lệ cùng âm/dương!).
    Ta tính chính xác tuyệt đối trên đủ 518.400 bộ = 10 can ngày × 6 chi ngày cùng cực tính × 5 can năm × 12 chi năm × 12 tháng × 12 chi giờ!"""
    # Không gian Bát Tự hợp lệ:
    # - Trụ năm: 60 Hoa Giáp (10 can × 6 chi cùng cực tính)
    # - Trụ tháng: 12 chi (can khóa bởi Ngũ Hổ Độn)
    # - Trụ ngày: 60 Hoa Giáp (10 can × 6 chi cùng cực tính)
    # - Trụ giờ: 12 chi (can khóa bởi Ngũ Thử Độn)
    # Tổng = 60 × 12 × 60 × 12 = 518.400 bộ!
    branches_of_el = {h: [b for b in EARTHLY_BRANCHES if BRANCH_ELEMENT[b] == h] for h in HANH}
    stems_all = tuple(STEM_ELEMENT.keys())
    even_br = EARTHLY_BRANCHES[0::2]  # Dương chi (Tý, Dần, Thìn, Ngọ, Thân, Tuất)
    odd_br = EARTHLY_BRANCHES[1::2]   # Âm chi (Sửu, Mão, Tỵ, Mùi, Dậu, Hợi)

    # Đối xứng trụ năm (60 = 5 × 12): quét đủ 12 chi năm với trọng số 5
    # Trụ ngày cố định (can ngày, 6 chi cùng cực tính); trụ giờ: 12 chi
    opp = {b: next(iter(next(p - {b} for p in LUC_XUNG if b in p))) for b in EARTHLY_BRANCHES}
    dh_hits = 0.0
    rand_hits = 0.0
    by_season = {s: [0.0, 0.0, 0] for s in _SEASONS}  # [dh_sum, rand_sum, count]
    total_charts = 0

    for s_idx, d_stem in enumerate(stems_all):
        d_brs = even_br if (s_idx % 2 == 0) else odd_br
        for thang in range(1, 13):
            m_br = CHI_CUA_THANG[thang - 1]
            dh_p_el = STEM_ELEMENT[BANG_DIEU_HAU[(d_stem, thang)][0][0]]
            dh_cand = branches_of_el[dh_p_el]
            # Đối với mỗi tổ hợp chi (y, m, d, h), xác suất 1 chi chọn đều từ `dh_cand` xung >= 1 trụ:
            # Ta đếm trên (y_br ∈ 12, d_br ∈ 6, h_br ∈ 12) với hệ số 5 (5 can năm cho mỗi chi năm)
            # = 5 × 12 × 6 × 12 = 4.320 bộ cho mỗi (d_stem, thang); tổng 120 × 4.320 = 518.400!
            s_dh = 0.0
            s_rd = 0.0
            for d_br in d_brs:
                base_set = {m_br, d_br}
                for y_br in EARTHLY_BRANCHES:
                    s2 = base_set | {y_br}
                    for h_br in EARTHLY_BRANCHES:
                        nat_opp = {opp[x] for x in (s2 | {h_br})}
                        hit_dh = sum(1 for c in dh_cand if c in nat_opp) / len(dh_cand)
                        hit_rd = len(nat_opp) / 12.0
                        s_dh += 5.0 * hit_dh
                        s_rd += 5.0 * hit_rd
            dh_hits += s_dh
            rand_hits += s_rd
            total_charts += 4320
            sn = _SEASON_OF[thang]
            by_season[sn][0] += s_dh
            by_season[sn][1] += s_rd
            by_season[sn][2] += 4320

    assert total_charts == 518_400
    return {
        "total_charts": total_charts,
        "dh_primary_any_pillar_clash_pct": _pct(dh_hits, total_charts),
        "random_branch_any_pillar_clash_pct": _pct(rand_hits, total_charts),
        "diff_pp": round(100.0 * (dh_hits - rand_hits) / total_charts, 2),
        "by_season": {
            s: {
                "dh_pct": _pct(a, n),
                "rand_pct": _pct(b, n),
                "diff_pp": round(100.0 * (a - b) / n, 2),
            }
            for s, (a, b, n) in by_season.items()
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    ctbg_raw = json.loads(_CTBG_JSON.read_text(encoding="utf-8"))["o"]
    missing_cells = []
    same_first_stem = same_first_el = overlap_any = 0
    for (nc, thang), (dh_stems, _note, _pg) in BANG_DIEU_HAU.items():
        key = f"{nc}|{thang}"
        if key not in ctbg_raw:
            missing_cells.append(key)
            continue
        c_stems = ctbg_raw[key]
        if c_stems and c_stems[0] == dh_stems[0]:
            same_first_stem += 1
        if c_stems and STEM_ELEMENT[c_stems[0]] == STEM_ELEMENT[dh_stems[0]]:
            same_first_el += 1
        if any(s in dh_stems for s in c_stems):
            overlap_any += 1

    # Kiểm định CTBG và đấu trường 5-fold GroupKFold
    raw = doc_bo_do()
    seen: set[str] = set()
    records: list[dict[str, Any]] = []
    ctbg_covered = 0
    for tru, moc, tot, _trich in raw:
        p = _pillars_from_str(tru)
        phe = float(tinh_do_vuong(p)["ty_le_phe_minh"])
        nc = p["day"]["stem"]
        nc_el = STEM_ELEMENT[nc]
        thang = CHI_CUA_THANG.index(p["month"]["branch"]) + 1
        key = f"{nc}|{thang}"
        w = _hanh_cua_van(moc)
        dom = max(HANH, key=lambda h: w[h])
        w_phe = sum(v for h, v in w.items() if vai_cua(h, nc_el) in ("ti_kiep", "an"))
        pred_phu_uc = int(w_phe >= 0.5) if phe < 50.0 else int(w_phe < 0.5)
        pred_tong80 = int(w_phe >= 0.5) if (phe < 50.0 or phe >= 80.0) else int(w_phe < 0.5)
        dh_els = {STEM_ELEMENT[s] for s in BANG_DIEU_HAU[(nc, thang)][0]}
        dh_any = int(dom in dh_els)
        ctbg_hit = None
        if key in ctbg_raw:
            ctbg_els = {STEM_ELEMENT[s] for s in ctbg_raw[key]}
            ctbg_hit = int(dom in ctbg_els)
            ctbg_covered += 1
        bs = [t.split()[-1] for t in moc if t.split()[-1] in EARTHLY_BRANCHES]
        has_branch = int(bool(bs))
        xung = int(bool(bs) and any(frozenset((vb, p[k]["branch"])) in LUC_XUNG for vb in bs for k in CAC_TRU))
        is_first = int(tru not in seen)
        seen.add(tru)
        records.append({
            "tru": tru,
            "tot": int(tot),
            "phe_band": "lt40" if phe < 40.0 else ("40_80" if phe < 80.0 else "ge80"),
            "has_branch": has_branch,
            "is_first": is_first,
            "no_xung": 1 - xung,
            "phu_uc": pred_phu_uc,
            "tong80": pred_tong80,
            "dh_any": dh_any,
            "ctbg_hit": ctbg_hit,
        })

    ctbg_rows = [r for r in records if r["ctbg_hit"] is not None]
    ctbg_ge80 = [r for r in ctbg_rows if r["phe_band"] == "ge80"]
    ctbg_40_80 = [r for r in ctbg_rows if r["phe_band"] == "40_80"]
    branch_353 = [r for r in records if r["has_branch"] == 1]
    first_202 = [r for r in branch_353 if r["is_first"] == 1]

    tn77 = {
        "n_cells_bang_dieu_hau": len(BANG_DIEU_HAU),
        "n_cells_ctbg": len(ctbg_raw),
        "n_missing_in_ctbg": len(missing_cells),
        "missing_cells_sample": missing_cells[:19],
        "same_first_stem": same_first_stem,
        "same_first_stem_pct": _pct(same_first_stem, len(ctbg_raw)),
        "same_first_element": same_first_el,
        "same_first_element_pct": _pct(same_first_el, len(ctbg_raw)),
        "overlap_any_stem": overlap_any,
        "overlap_any_stem_pct": _pct(overlap_any, len(ctbg_raw)),
        "ctbg_on_ttt": {
            "all_covered": _fisher_pair(ctbg_rows, "ctbg_hit"),
            "band_40_80": _fisher_pair(ctbg_40_80, "ctbg_hit"),
            "band_ge80": _fisher_pair(ctbg_ge80, "ctbg_hit"),
        },
        "exact_518400_four_pillar_clash": _exact_518400_dh_clash(),
    }

    tn78 = {
        "branch_353": {
            "phu_uc": _group_kfold_eval(branch_353, ["phu_uc"]),
            "tong80": _group_kfold_eval(branch_353, ["tong80"]),
            "no_xung": _group_kfold_eval(branch_353, ["no_xung"]),
            "no_xung_plus_phu_uc": _group_kfold_eval(branch_353, ["no_xung", "phu_uc"]),
            "no_xung_plus_tong80_exploratory": _group_kfold_eval(branch_353, ["no_xung", "tong80"]),
            "no_xung_plus_dh_any": _group_kfold_eval(branch_353, ["no_xung", "dh_any"]),
        },
        "first_202_clean_cluster": {
            "phu_uc": _group_kfold_eval(first_202, ["phu_uc"]),
            "tong80": _group_kfold_eval(first_202, ["tong80"]),
            "no_xung": _group_kfold_eval(first_202, ["no_xung"]),
            "no_xung_plus_phu_uc": _group_kfold_eval(first_202, ["no_xung", "phu_uc"]),
            "no_xung_plus_tong80_exploratory": _group_kfold_eval(first_202, ["no_xung", "tong80"]),
            "no_xung_plus_dh_any": _group_kfold_eval(first_202, ["no_xung", "dh_any"]),
        },
    }

    out = {
        "dot": 35,
        "scope": "Đối sánh gốc Cùng Thông Bảo Giám (101 ô) vs BANG_DIEU_HAU (120 ô), định lý va chạm Lục Xung trên cả 4 trụ trên toàn bộ 518.400 bộ hợp lệ, và đấu trường 5-fold GroupKFold (nhóm theo lá) trên 353 dòng / 202 câu đầu sạch cụm",
        "zero_pii": True,
        "zero_llm": True,
        "tn77_ctbg_vs_bang_and_518400": tn77,
        "tn78_group_kfold_arena": tn78,
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    r = run_all(write=True)
    t77 = r["tn77_ctbg_vs_bang_and_518400"]
    c5 = t77["exact_518400_four_pillar_clash"]
    g = r["tn78_group_kfold_arena"]["first_202_clean_cluster"]
    print(
        f"OK dot 35: ctbg_same_first={t77['same_first_stem']}/101 | "
        f"518400 dh={c5['dh_primary_any_pillar_clash_pct']}% vs rand={c5['random_branch_any_pillar_clash_pct']}% | "
        f"202 auroc no_xung={g['no_xung']['auroc']} +tong80={g['no_xung_plus_tong80_exploratory']['auroc']}"
    )
