#!/usr/bin/env python3
"""Viện Tử Vi Thực Chứng (yi-tu-vi) — Kịch bản kiểm chứng Đợt 6 (TN20–TN22).

- TN20: Kiểm định cỡ mẫu lớn độc lập N=600 (từ Wikidata SPARQL, cân bằng tuyệt đối
        cả 5 thời kỳ sinh lẫn 10 Thiên Can năm sinh mod 10, tách biệt hoàn toàn khỏi tập N=100 cũ).
        Chạy 20.000 hoán vị (tự do + khóa tầng era × mod 10) và bắt buộc phân rã từng trụ
        (pillar ablation) kiểm định ngưỡng AUROC >= 0.60 (lực 80%, alpha_Bonf = 0.001667)
        cho cả Tử Vi, 122 luật Tử Vi Hàm Số (so với 115 trước sửa), Trung Châu và Song Phái 50D.
- TN21: Khảo sát vét cạn 17.280 khuôn (60 Hoa Giáp × 12 tháng × 12 giờ × 2 giới, ngày 15) +
        chứng minh đại số 144/144 tổ hợp cho nhánh chết 30094 và 720/720 trạng thái cho 30055
        trên toàn bộ 122 luật `data/tu_vi/ham_so_han.json` (trước vs sau bản vá M5 & TN21);
        kèm sổ định lượng toàn bộ 101 dị bản `data/tu_vi/di_ban_toan_thu.json`
        (xuất riêng `docs/nghien-cuu-tu-vi/so-di-ban-toan-thu-101.json`, gắn cờ các dị bản ĐẢO CỰC CÁT/HUNG).
- TN22: Kiểm định `N = 10.000` cặp ngẫu nhiên trên `engine/tu_vi/hop_hon.py` sau bản vá M5
        (Dual Barnum 95.92% -> <40%, điểm `ha_lac` thật r > 0 thay hằng số 50, độ nhạy lệch +1 giờ trên 1.000 cặp)
        và xác minh đồng bộ tuổi mụ + dọn import thừa tại `engine/tu_vi/cdk_cung_analyzer.py`.

Khóa `SEED = 20261231`, `MC_PERMS = 20_000`.
Xuất: `docs/nghien-cuu-tu-vi/so-lieu-dot-6.json` và `docs/nghien-cuu-tu-vi/so-di-ban-toan-thu-101.json`.
"""
from __future__ import annotations

import ast
import json
import math
import random
import re
import time
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import sxtwl

from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.constants import BRANCH_ELEMENT, ELEMENT_CONTROLS, ELEMENT_GENERATES, STEM_ELEMENT
from engine.ha_lac.cast import cast_ha_lac
from engine.tu_vi import cdk_cung_analyzer, from_birth
from engine.tu_vi.an_sao import BRANCHES_TVI, STEMS_TVI, cast_la_so
from engine.tu_vi.hop_hon import DUAL_BARNUM_CALIBRATION, phan_tich_hop_hon
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.luat_van import luat as luat_van_fn
from engine.tu_vi.nguyet_do import La, doc_dieu_kien

SEED = 20261231
MC_PERMS = 20_000
BONF_ALPHA_GLOBAL = 0.01
ROOT = Path(__file__).resolve().parents[2]
COHORT_600_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "cohort-lich-su-600-wikidata.json"
COHORT_100_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "cohort-lich-su-100-lien-vien.json"
DI_BAN_OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-di-ban-toan-thu-101.json"
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-6.json"

_ELEMS_5 = ("mộc", "hỏa", "thổ", "kim", "thủy")
_VAN_STARS = frozenset({"Thiên Cơ", "Thái Âm", "Thiên Đồng", "Thiên Lương", "Văn Xương", "Văn Khúc", "Thiên Khôi", "Thiên Việt"})
_QUY_VO_STARS = frozenset({"Tử Vi", "Thiên Phủ", "Vũ Khúc", "Thiên Tướng", "Thất Sát", "Phá Quân", "Tham Lang", "Thái Dương"})
_POS_WORDS = ("tốt", "lợi", "phát", "vượng", "thành", "may", "đắc", "hanh", "vinh", "quý", "phú", "cát", "tăng", "thuận")
_NEG_WORDS = ("xấu", "hung", "bại", "hao", "tổn", "phá", "tai", "bệnh", "hình", "kỵ", "buồn", "cô", "lo", "trở", "khổ", "hạn", "thất")

# Bản ghi nguyên trạng trước bản vá PR #189 (`a8bd4945f^`) của 7 luật để tái lập độc lập kể cả trong clone nông
_PRE_M5_7_RULES: dict[int, str] = {
    30008: "hoi:loc_ton,thien_ma,thien_co,thien_hy,hong_loan",
    30009: "hoi:cu_mon,hoa_quyen",
    30046: "hoi:cu_mon gioi:F",
    30084: "hoi:thien_rieu,thien_hy",
    30089: "hoi:ts_moc_duc,long_tri,phuong_cac",
    30094: "hoi:hong_loan,ta_phu,huu_bat,long_tri,phuong_cac,thien_rieu",
    30117: "hoi:tang_mon,bach_ho",
}
_PRE_TN21_30094_BRANCH1 = "hoi:hong_loan,ta_phu,huu_bat,thien_rieu"


def _tptc(idx: int) -> frozenset[int]:
    return frozenset({idx, (idx + 4) % 12, (idx + 6) % 12, (idx + 8) % 12})


def _auroc_vec(y_true: np.ndarray, scores: np.ndarray) -> float:
    y = np.asarray(y_true, dtype=np.int32)
    s = np.asarray(scores, dtype=np.float64)
    n_pos = int(np.sum(y == 1))
    n_neg = int(np.sum(y == 0))
    if n_pos == 0 or n_neg == 0:
        return 0.5
    from scipy.stats import rankdata
    ranks = rankdata(s)
    return float((np.sum(ranks[y == 1]) - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def _auroc_batch(Y_bin: np.ndarray, S: np.ndarray) -> np.ndarray:
    """Tính AUROC chính xác theo lô cho ma trận `(n, B)` nhãn nhị phân `Y_bin` và điểm `S` (tie average)."""
    from scipy.stats import rankdata
    n, B = S.shape
    out = np.empty(B, dtype=np.float64)
    for b in range(B):
        yb = Y_bin[:, b]
        sb = S[:, b]
        n_pos = int(yb.sum())
        n_neg = n - n_pos
        if n_pos == 0 or n_neg == 0:
            out[b] = 0.5
        else:
            ranks = rankdata(sb)
            out[b] = (ranks[yb == 1].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)
    return out


def _ridge_loo_matrix(X: np.ndarray, lam: float = 10.0) -> np.ndarray:
    """Ma trận chiếu LOOCV `W_loo` sao cho `y_loo = W_loo @ y` chính xác đại số (không phụ thuộc y)."""
    n, d = X.shape
    mu = X.mean(axis=0, keepdims=True)
    sd = X.std(axis=0, keepdims=True)
    sd = np.where(sd < 1e-9, 1.0, sd)
    Xn = (X - mu) / sd
    Xa = np.hstack([np.ones((n, 1), dtype=np.float64), Xn])
    P = np.eye(d + 1, dtype=np.float64) * lam
    P[0, 0] = 0.0
    H = Xa @ np.linalg.inv(Xa.T @ Xa + P) @ Xa.T
    h_diag = np.diag(H)
    H_off = H - np.diag(h_diag)
    return H_off / np.maximum(1.0 - h_diag, 1e-12)[:, None]


def _ridge_perm_test(
    X: np.ndarray,
    y: np.ndarray,
    n_perm: int,
    rng: np.random.Generator,
    lam: float = 10.0,
    strata_indices: list[np.ndarray] | None = None,
) -> dict[str, Any]:
    W = _ridge_loo_matrix(X, lam=lam)
    yf = y.astype(np.float64)
    y_loo = W @ yf
    obs_acc = float(np.mean((y_loo >= 0.5).astype(np.int32) == y))
    obs_auc = _auroc_vec(y, y_loo)
    n = len(y)
    batch = 500
    ge_free = 0
    ge_strat = 0
    for start in range(0, n_perm, batch):
        B = min(batch, n_perm - start)
        Y_free = np.empty((n, B), dtype=np.float64)
        for b in range(B):
            Y_free[:, b] = rng.permutation(yf)
        S_free = W @ Y_free
        aucs_free = _auroc_batch(Y_free.astype(np.int32), S_free)
        ge_free += int(np.sum(aucs_free >= obs_auc - 1e-12))

        if strata_indices is not None:
            Y_st = np.empty((n, B), dtype=np.float64)
            for b in range(B):
                yp = yf.copy()
                for idxs in strata_indices:
                    yp[idxs] = rng.permutation(yf[idxs])
                Y_st[:, b] = yp
            S_st = W @ Y_st
            aucs_st = _auroc_batch(Y_st.astype(np.int32), S_st)
            ge_strat += int(np.sum(aucs_st >= obs_auc - 1e-12))

    res: dict[str, Any] = {
        "n": n,
        "n_features": int(X.shape[1]),
        "loocv_acc": round(obs_acc, 4),
        "loocv_auroc": round(obs_auc, 5),
        "p_perm_free": round((ge_free + 1) / (n_perm + 1), 6),
    }
    if strata_indices is not None:
        res["p_perm_stratified"] = round((ge_strat + 1) / (n_perm + 1), 6)
    return res


def _sign_flip_perm_test(deltas: np.ndarray, n_perm: int, rng: np.random.Generator) -> dict[str, Any]:
    d = np.asarray(deltas, dtype=np.float64)
    n = len(d)
    if n == 0:
        return {"n": 0, "mean_delta": 0.0, "p_two_sided": 1.0}
    obs = float(np.mean(d))
    batch = 2000
    ge = 0
    ge_pos = 0
    for start in range(0, n_perm, batch):
        B = min(batch, n_perm - start)
        signs = rng.choice(np.array([-1.0, 1.0], dtype=np.float64), size=(B, n))
        pm = (signs @ d) / n
        ge += int(np.sum(np.abs(pm) >= abs(obs) - 1e-12))
        ge_pos += int(np.sum(pm >= obs - 1e-12))
    return {
        "n": n,
        "mean_delta": round(obs, 5),
        "std_delta": round(float(np.std(d, ddof=1)) if n > 1 else 0.0, 5),
        "n_positive": int(np.sum(d > 0)),
        "n_negative": int(np.sum(d < 0)),
        "n_zero": int(np.sum(d == 0)),
        "p_one_sided_pos": round((ge_pos + 1) / (n_perm + 1), 6),
        "p_two_sided": round((ge + 1) / (n_perm + 1), 6),
    }


def _solar_to_tu_vi_lunar(b_date: date, hour_24: int) -> tuple[int, int, str, str, str]:
    eff_date = b_date + timedelta(days=1) if hour_24 == 23 else b_date
    day = sxtwl.fromSolar(eff_date.year, eff_date.month, eff_date.day)
    ygz = day.getYearGZ(True)
    h_idx = 0 if hour_24 in (23, 0) else ((hour_24 + 1) // 2) % 12
    return day.getLunarMonth(), day.getLunarDay(), BRANCHES_TVI[h_idx], STEMS_TVI[ygz.tg], BRANCHES_TVI[ygz.dz]


def _solar_to_bat_tu_pillars(b_date: date, hour_24: int) -> dict[str, dict[str, str]]:
    day = sxtwl.fromSolar(b_date.year, b_date.month, b_date.day)
    ygz = day.getYearGZ(False)
    mgz = day.getMonthGZ()
    dgz = day.getDayGZ()
    hgz = sxtwl.getShiGz(dgz.tg, hour_24)
    return {
        "year": {"stem": STEMS_TVI[ygz.tg], "branch": BRANCHES_TVI[ygz.dz]},
        "month": {"stem": STEMS_TVI[mgz.tg], "branch": BRANCHES_TVI[mgz.dz]},
        "day": {"stem": STEMS_TVI[dgz.tg], "branch": BRANCHES_TVI[dgz.dz]},
        "hour": {"stem": STEMS_TVI[hgz.tg], "branch": BRANCHES_TVI[hgz.dz]},
    }


def _sentiment_score(text: str) -> int:
    tl = text.lower()
    pos = sum(1 for w in _POS_WORDS if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", tl))
    neg = sum(1 for w in _NEG_WORDS if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", tl))
    return pos - neg


def _tu_vi_domain_score(ls: dict[str, Any]) -> float:
    mi = ls["menh_index"]
    zone = _tptc(mi)
    score = 0.0
    for bucket in ("chinh_tinh", "phu_tinh"):
        for s, idx in ls[bucket].items():
            if idx in zone:
                w = 1.5 if idx == mi else 1.0
                if s in _VAN_STARS:
                    score += w
                elif s in _QUY_VO_STARS:
                    score -= w
    return score


def _tu_vi_25d_features(ls: dict[str, Any]) -> np.ndarray:
    chinh_14 = (
        "Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh",
        "Thiên Phủ", "Thái Âm", "Tham Lang", "Cự Môn", "Thiên Tướng", "Thiên Lương",
        "Thất Sát", "Phá Quân",
    )
    f = np.zeros(25, dtype=np.float64)
    mi = ls["menh_index"]
    zone = _tptc(mi)
    ct = ls["chinh_tinh"]
    for i, s in enumerate(chinh_14):
        idx = ct[s]
        if idx == mi:
            f[i] = 1.0
        elif idx in zone:
            f[i] = 0.5
    pos = {**ct, **ls["phu_tinh"], **ls["sat_tinh"]}
    for j, hk in enumerate(("Lộc", "Quyền", "Khoa", "Kỵ")):
        if pos.get(ls["tu_hoa"][hk]) in zone:
            f[14 + j] = 1.0
    f[18] = (ls["cuc"] - 2.0) / 4.0
    f[19] = 1.0 if ((ls["than_index"] - mi) % 12) in (0, 4, 6) else 0.0
    f[20] = 1.0 if ls["sat_tinh"]["Lộc Tồn"] in zone else 0.0
    f[21] = 1.0 if BRANCHES_TVI.index(ls["year_branch"]) in zone else 0.0
    ts_m = next((k for k, v in ls["trang_sinh"].items() if v == mi), "")
    f[22] = 1.0 if ts_m in ("Trường Sinh", "Quan Đới", "Lâm Quan", "Đế Vượng") else 0.0
    f[23] = 1.0 if not any(idx == mi for idx in ct.values()) else 0.0
    f[24] = sum(1 for s in ("Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp") if ls["sat_tinh"][s] == mi) / 6.0
    return f


def _bat_tu_25d_features_local(ps: dict[str, dict[str, str]]) -> np.ndarray:
    el_idx = {e: i for i, e in enumerate(_ELEMS_5)}
    f = np.zeros(25, dtype=np.float64)
    for t in ("year", "month", "day", "hour"):
        f[el_idx[STEM_ELEMENT[ps[t]["stem"]]]] += 0.25
        f[5 + el_idx[BRANCH_ELEMENT[ps[t]["branch"]]]] += 0.25
    f[10 + el_idx[STEM_ELEMENT[ps["day"]["stem"]]]] = 1.0
    f[15 + el_idx[BRANCH_ELEMENT[ps["month"]["branch"]]]] = 1.0
    dm_el = STEM_ELEMENT[ps["day"]["stem"]]
    sinh_dm = next(k for k, v in ELEMENT_GENERATES.items() if v == dm_el)
    phe_minh = f[el_idx[dm_el]] + f[5 + el_idx[dm_el]] + f[el_idx[sinh_dm]] + f[5 + el_idx[sinh_dm]]
    dt_el = ELEMENT_CONTROLS[dm_el] if phe_minh >= 1.0 else sinh_dm
    f[20 + el_idx[dt_el]] = 1.0
    return f


def _mde_auroc_80pct(n_total: int, alpha_two_sided: float) -> float:
    from scipy.stats import norm
    n1 = n_total / 2.0
    n0 = n_total / 2.0
    se0 = math.sqrt((n1 + n0 + 1.0) / (12.0 * n1 * n0))
    return float(min(0.9999, 0.5 + (float(norm.ppf(1.0 - alpha_two_sided / 2.0)) + float(norm.ppf(0.80))) * se0))


def _required_n_for_auroc(target_auroc: float, alpha_two_sided: float, power: float = 0.80) -> int:
    from scipy.stats import norm
    ratio = (float(norm.ppf(1.0 - alpha_two_sided / 2.0)) + float(norm.ppf(power))) / (target_auroc - 0.5)
    return int(math.ceil((ratio * ratio) / 3.0))


def _pearson(xs: list[float], ys: list[float]) -> float:
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
    return round(num / den, 5) if den > 0 else 0.0


# ══════════════════════════════ TN20 ══════════════════════════════

@lru_cache(maxsize=1)
def run_tn20() -> dict[str, Any]:
    rng = np.random.default_rng(SEED + 20)
    data = json.loads(COHORT_600_JSON.read_text(encoding="utf-8"))
    people = data["people"]
    n = len(people)
    assert n >= 530, f"Cần N>=530, nhận {n}"

    # Xác minh tách biệt khỏi tập N=100 cũ
    c100 = json.loads(COHORT_100_JSON.read_text(encoding="utf-8"))
    c100_names = {r[1].strip().lower() for r in c100["historical_cohort_40"] + c100["additional_cohort_60"]}
    overlap = sum(1 for p in people if p["name"].strip().lower() in c100_names)
    assert overlap == 0, f"Trùng {overlap} nhân vật với cohort N=100 cũ!"

    # Nạp đủ 122 luật `ham_so_han.json` (và nhóm 115 luật trước M5 để đối chứng)
    hs_raw = json.loads((ROOT / "data" / "tu_vi" / "ham_so_han.json").read_text(encoding="utf-8"))
    hs_defs_122 = [
        (d["ma"], d["sao"], [doc_dieu_kien(k) for k in d["khi"].split(";")], d["loi"], d.get("nang", ""),
         -1.5 if d.get("nang", "") in ("benh_nang", "loi_che") else float(_sentiment_score(d["loi"])))
        for d in hs_raw["y"]
    ]
    hs_defs_115 = [r for r in hs_defs_122 if r[0] not in _PRE_M5_7_RULES]

    y_dom = np.array([1 if p["domain"] == "van_nghe" else 0 for p in people], dtype=np.int32)
    dom_score_12h = np.zeros(n, dtype=np.float64)
    X_tv = np.zeros((n, 25), dtype=np.float64)
    X_bt = np.zeros((n, 25), dtype=np.float64)
    X_yr = np.zeros((n, 10), dtype=np.float64)
    X_mo = np.zeros((n, 10), dtype=np.float64)
    X_dy = np.zeros((n, 10), dtype=np.float64)
    ys_idx = np.zeros(n, dtype=np.int32)
    b_years = np.zeros(n, dtype=np.float64)
    el_i = {e: idx for idx, e in enumerate(_ELEMS_5)}

    strata_map: dict[tuple[str, int], list[int]] = defaultdict(list)
    delta_tc_12h = []
    delta_hs122_12h = []
    delta_hs115_12h = []
    peak_n = 0

    for i, p in enumerate(people):
        bd = date.fromisoformat(p["birth_date"])
        by = bd.year
        b_years[i] = by
        gender = p["gender"]
        strata_map[(p["era"], p["year_mod_10"])].append(i)

        ps12 = _solar_to_bat_tu_pillars(bd, 12)
        ys_idx[i] = el_i[STEM_ELEMENT[ps12["year"]["stem"]]]
        X_yr[i, ys_idx[i]] = 1.0
        X_yr[i, 5 + el_i[BRANCH_ELEMENT[ps12["year"]["branch"]]]] = 1.0
        X_mo[i, el_i[STEM_ELEMENT[ps12["month"]["stem"]]]] = 1.0
        X_mo[i, 5 + el_i[BRANCH_ELEMENT[ps12["month"]["branch"]]]] = 1.0
        X_dy[i, el_i[STEM_ELEMENT[ps12["day"]["stem"]]]] = 1.0
        X_dy[i, 5 + el_i[BRANCH_ELEMENT[ps12["day"]["branch"]]]] = 1.0

        pk_yr = p.get("peak_year")
        ad_yr = p["death_year"]
        has_pk = isinstance(pk_yr, int) and by + 15 <= pk_yr <= ad_yr
        if has_pk:
            peak_n += 1
            pk_mc = BRANCHES_TVI.index(BRANCHES_TVI[(pk_yr - 4) % 12])
            ad_mc = BRANCHES_TVI.index(BRANCHES_TVI[(ad_yr - 4) % 12])
            pk_stem, pk_br = STEMS_TVI[(pk_yr - 4) % 10], BRANCHES_TVI[(pk_yr - 4) % 12]
            ad_stem, ad_br = STEMS_TVI[(ad_yr - 4) % 10], BRANCHES_TVI[(ad_yr - 4) % 12]

        dom_h = np.zeros(12, dtype=np.float64)
        tv_h = np.zeros((12, 25), dtype=np.float64)
        bt_h = np.zeros((12, 25), dtype=np.float64)
        tc_diffs = []
        hs122_diffs = []
        hs115_diffs = []

        for h_idx in range(12):
            hh = 0 if h_idx == 0 else 2 * h_idx
            lm, ld, hb, ys, yb = _solar_to_tu_vi_lunar(bd, hh)
            ls = cast_la_so(lunar_month=lm, lunar_day=ld, hour_branch=hb, year_stem=ys, year_branch=yb, gender=gender)
            dom_h[h_idx] = _tu_vi_domain_score(ls)
            tv_h[h_idx] = _tu_vi_25d_features(ls)
            ps_h = _solar_to_bat_tu_pillars(bd, hh)
            bt_h[h_idx] = _bat_tu_25d_features_local(ps_h)

            if has_pk:
                lunar_by = sxtwl.fromSolar(bd.year, bd.month, bd.day).getLunarYear()
                if hh == 23:
                    eff = bd + timedelta(days=1)
                    lunar_by = sxtwl.fromSolar(eff.year, eff.month, eff.day).getLunarYear()
                age_mu_pk = max(1, pk_yr - lunar_by + 1)
                age_mu_ad = max(1, ad_yr - lunar_by + 1)
                la_pk = La(build_la_so_input(ls, gender, birth_year=lunar_by, age_mu=age_mu_pk))
                la_ad = La(build_la_so_input(ls, gender, birth_year=lunar_by, age_mu=age_mu_ad))
                # Trung Châu
                s_tc_p = float(sum(_sentiment_score(it.get("rule", "")) for it in luat_van_fn(la_pk, pk_mc, "luu_nien", pk_stem, pk_br)))
                s_tc_a = float(sum(_sentiment_score(it.get("rule", "")) for it in luat_van_fn(la_ad, ad_mc, "luu_nien", ad_stem, ad_br)))
                tc_diffs.append(s_tc_p - s_tc_a)
                # Hàm Số 122 vs 115
                sp122 = sum(w for _, sao, dks, _, _, w in hs_defs_122 if sao in la_pk.cho[pk_mc] and any(la_pk.dung(dk, pk_mc) is not None for dk in dks))
                sa122 = sum(w for _, sao, dks, _, _, w in hs_defs_122 if sao in la_ad.cho[ad_mc] and any(la_ad.dung(dk, ad_mc) is not None for dk in dks))
                hs122_diffs.append(sp122 - sa122)
                sp115 = sum(w for _, sao, dks, _, _, w in hs_defs_115 if sao in la_pk.cho[pk_mc] and any(la_pk.dung(dk, pk_mc) is not None for dk in dks))
                sa115 = sum(w for _, sao, dks, _, _, w in hs_defs_115 if sao in la_ad.cho[ad_mc] and any(la_ad.dung(dk, ad_mc) is not None for dk in dks))
                hs115_diffs.append(sp115 - sa115)

        dom_score_12h[i] = float(dom_h.mean())
        X_tv[i] = tv_h.mean(axis=0)
        X_bt[i] = bt_h.mean(axis=0)
        if has_pk:
            delta_tc_12h.append(float(np.mean(tc_diffs)))
            delta_hs122_12h.append(float(np.mean(hs122_diffs)))
            delta_hs115_12h.append(float(np.mean(hs115_diffs)))

    strata_indices = [np.array(v, dtype=np.int32) for v in strata_map.values()]
    M = 6
    alpha_bonf = BONF_ALPHA_GLOBAL / M

    # Kiểm định cân bằng mẫu (thế kỷ/thời kỳ sinh + 10 Thiên Can năm sinh mod 10)
    from scipy.stats import chisquare, fisher_exact
    mod10_vn = [int(sum(1 for p in people if p["domain"] == "van_nghe" and p["year_mod_10"] == m)) for m in range(10)]
    mod10_qc = [int(sum(1 for p in people if p["domain"] == "quan_chinh_khoa" and p["year_mod_10"] == m)) for m in range(10)]
    chi2_m10_vn, p_m10_vn = chisquare(mod10_vn)
    chi2_m10_qc, p_m10_qc = chisquare(mod10_qc)
    era_keys = sorted({p["era"] for p in people})
    era_vn = [int(sum(1 for p in people if p["domain"] == "van_nghe" and p["era"] == e)) for e in era_keys]
    era_qc = [int(sum(1 for p in people if p["domain"] == "quan_chinh_khoa" and p["era"] == e)) for e in era_keys]
    _, p_era_vn = chisquare(era_vn)
    _, p_era_qc = chisquare(era_qc)

    # 1. L1: Chỉ số cổ điển Văn tinh vs Võ–Quý tinh (N=600, 20.000 perms tự do + khóa tầng)
    l1_auc = _auroc_vec(y_dom, dom_score_12h)
    ge1_f = ge1_s = 0
    for _ in range(MC_PERMS):
        if _auroc_vec(rng.permutation(y_dom), dom_score_12h) >= l1_auc - 1e-12:
            ge1_f += 1
        ys_st = y_dom.copy()
        for idxs in strata_indices:
            ys_st[idxs] = rng.permutation(y_dom[idxs])
        if _auroc_vec(ys_st, dom_score_12h) >= l1_auc - 1e-12:
            ge1_s += 1
    l1_p_free = (ge1_f + 1) / (MC_PERMS + 1)
    l1_p_strat = (ge1_s + 1) / (MC_PERMS + 1)

    # 2. L3 (Trung Châu), L4_115 & L4_122 (Tử Vi Hàm Số): peak_year thật vs death_year thật (12h trung bình)
    l3_res = _sign_flip_perm_test(np.asarray(delta_tc_12h), MC_PERMS, rng)
    l4_115_res = _sign_flip_perm_test(np.asarray(delta_hs115_12h), MC_PERMS, rng)
    l4_122_res = _sign_flip_perm_test(np.asarray(delta_hs122_12h), MC_PERMS, rng)

    # 3. L5 (TV 25D), L6 (Song Phái 50D) & bắt buộc pillar ablation (BT 25D, YEAR_10, MONTH_10, DAY_10)
    l5_res = _ridge_perm_test(X_tv, y_dom, MC_PERMS, rng, lam=10.0, strata_indices=strata_indices)
    bt_res = _ridge_perm_test(X_bt, y_dom, MC_PERMS, rng, lam=10.0, strata_indices=strata_indices)
    l6_res = _ridge_perm_test(np.hstack([X_tv, X_bt]), y_dom, MC_PERMS, rng, lam=10.0, strata_indices=strata_indices)
    yr_res = _ridge_perm_test(X_yr, y_dom, MC_PERMS, rng, lam=10.0, strata_indices=strata_indices)
    mo_res = _ridge_perm_test(X_mo, y_dom, MC_PERMS, rng, lam=10.0, strata_indices=strata_indices)
    dy_res = _ridge_perm_test(X_dy, y_dom, MC_PERMS, rng, lam=10.0, strata_indices=strata_indices)

    # Fisher exact cho Kim/Thủy vs Mộc/Hỏa theo Can năm (kiểm chứng đã diệt sạch bẫy TN19!)
    vn_kt = int(np.isin(ys_idx[y_dom == 1], [3, 4]).sum())
    vn_mh = int(np.isin(ys_idx[y_dom == 1], [0, 1]).sum())
    qc_kt = int(np.isin(ys_idx[y_dom == 0], [3, 4]).sum())
    qc_mh = int(np.isin(ys_idx[y_dom == 0], [0, 1]).sum())
    _, f_p = fisher_exact([[vn_kt, vn_mh], [qc_kt, qc_mh]])

    def _v(p_raw: float) -> dict[str, Any]:
        pb = min(1.0, p_raw * M)
        return {"p_raw": round(p_raw, 6), "p_bonf_6": round(pb, 6), "verdict": "ĐẠT" if pb < BONF_ALPHA_GLOBAL else "BÁC BỎ"}

    return {
        "cohort_summary": {
            "n_total": n,
            "n_van_nghe": int(np.sum(y_dom == 1)),
            "n_quan_chinh_khoa": int(np.sum(y_dom == 0)),
            "n_with_real_peak_year": peak_n,
            "disjoint_from_cohort_100": True,
            "max_death_year": max(p["death_year"] for p in people),
            "birth_year_mean_van_nghe": round(float(b_years[y_dom == 1].mean()), 2),
            "birth_year_mean_quan_chinh": round(float(b_years[y_dom == 0].mean()), 2),
            "balance_mod10_van_nghe": mod10_vn,
            "balance_mod10_quan_chinh": mod10_qc,
            "chi2_mod10_p": {"van_nghe": round(float(p_m10_vn), 4), "quan_chinh": round(float(p_m10_qc), 4)},
            "balance_era": {k: {"van_nghe": era_vn[i], "quan_chinh": era_qc[i]} for i, k in enumerate(era_keys)},
            "chi2_era_p": {"van_nghe": round(float(p_era_vn), 4), "quan_chinh": round(float(p_era_qc), 4)},
            "gender_balance": data["meta"]["balance_checks"]["by_gender_and_domain"],
        },
        "bonferroni_m": M,
        "bonferroni_alpha": round(alpha_bonf, 6),
        "mc_perms": MC_PERMS,
        "statistical_power_adr0002": {
            "mde_auroc_n600_bonf6_80pct": round(_mde_auroc_80pct(n, alpha_bonf), 4),
            "mde_auroc_peak_subset_bonf6_80pct": round(_mde_auroc_80pct(peak_n, alpha_bonf), 4) if peak_n >= 20 else None,
            "required_n_for_auroc_060_80pct": _required_n_for_auroc(0.60, alpha_bonf),
        },
        "tests_6": {
            "L1_domain_classic_tu_vi": {
                "n": n, "auroc": round(l1_auc, 5), "p_perm_free": round(l1_p_free, 6),
                "p_perm_stratified": round(l1_p_strat, 6), **_v(l1_p_strat),
            },
            "L3_van_han_trung_chau_peak_vs_death": {**l3_res, **_v(l3_res["p_two_sided"])},
            "L4_ham_so_han_115_prefix_peak_vs_death": {**l4_115_res, **_v(l4_115_res["p_two_sided"])},
            "L4_ham_so_han_122_fixed_peak_vs_death": {**l4_122_res, **_v(l4_122_res["p_two_sided"])},
            "L5_loocv_ridge_tu_vi_25d": {**l5_res, **_v(l5_res["p_perm_stratified"])},
            "L6_loocv_ridge_song_phai_50d": {**l6_res, **_v(l6_res["p_perm_stratified"])},
        },
        "pillar_ablation": {
            "bt_25d_local": bt_res,
            "tv_25d": l5_res,
            "song_phai_50d": l6_res,
            "year_10": yr_res,
            "month_10": mo_res,
            "day_10": dy_res,
            "birth_year_only_auroc": round(_auroc_vec(y_dom, b_years), 5),
            "year_stem_kim_thuy_vs_moc_hoa": {
                "van_nghe_kim_thuy": vn_kt, "van_nghe_moc_hoa": vn_mh,
                "quan_chinh_kim_thuy": qc_kt, "quan_chinh_moc_hoa": qc_mh,
                "fisher_p_two_sided": round(float(f_p), 6),
            },
        },
    }


# ══════════════════════════════ TN21 ══════════════════════════════

def _classify_variant(a: str, b: str) -> tuple[str, bool, str]:
    """Phân loại định lượng 101 dị bản Toàn Thư và gắn cờ riêng các ca ĐẢO CỰC CÁT/HUNG."""
    # Kiểm tra đảo cực cát ↔ hung trực tiếp (ảnh hưởng 180 độ tới luận giải!)
    polarity_pairs = [
        ("吉", "凶"), ("福", "祸"), ("无深", "忧深"), ("无祸", "有祸"),
        ("可免多死亡", "恶多死亡"), ("未等论", "夭寿论"), ("性重", "性恶"),
    ]
    is_polarity = any(
        ((x in a and x not in b) and (y in b and y not in a))
        or ((y in a and y not in b) and (x in b and x not in a))
        for x, y in polarity_pairs
    )
    if is_polarity and (a != b):
        return "dao_cuc_cat_hung", True, "Đảo chiều tốt↔xấu hoặc nặng↔nhẹ giữa hai bản mộc bản; cấm tin đơn bản."

    elements_zh = set("金木水火土")
    ganzhi_zh = set("甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥")
    stars_zh = ("紫微", "天机", "天機", "太阳", "太陽", "武曲", "天同", "廉贞", "廉貞", "天府", "太阴", "太陰", "贪狼", "貪狼", "巨门", "巨門", "天相", "天梁", "七杀", "七殺", "破军", "破軍", "羊", "陀", "火", "铃", "鈴", "忌", "禄", "祿", "权", "權", "科", "空", "劫")
    if "□" in a or "□" in b:
        return "khuyet_chu_moc_ban", False, "Chữ khuyết/mờ trên bản quét gốc."
    if any(c in elements_zh for c in (set(a) ^ set(b))):
        return "sai_ngu_hanh_sao", False, "Lệch Ngũ hành bản mệnh của sao (vd. Liêm Trinh Thủy/Mộc vs Hỏa)."
    if any(c in ganzhi_zh for c in (set(a) ^ set(b))) and len(a) <= 12 and len(b) <= 12:
        return "sai_can_chi_cung_vi", False, "Lệch Thiên Can / Địa Chi hoặc tên cung vị."
    if abs(len(b) - len(a)) >= 2 or any(w in (a + b) for w in ("无制", "制", "冲", "合", "破局", "相救")):
        return "them_bot_dieu_kien_sao", False, "Thêm/bớt điều kiện sao hội chiếu hoặc chế hóa."
    if any(st in (a + b) for st in stars_zh):
        return "sai_ten_sao", False, "Ghi sai/nhầm tên sao gần hình."
    return "chinh_ta_dau_cau_gan_hinh", False, "Lỗi chính tả, tự dạng gần hình hoặc ngắt dấu câu."


@lru_cache(maxsize=1)
def run_tn21() -> dict[str, Any]:
    pairs_60 = [(STEMS_TVI[j % 10], BRANCHES_TVI[j % 12]) for j in range(60)]
    hs_raw = json.loads((ROOT / "data" / "tu_vi" / "ham_so_han.json").read_text(encoding="utf-8"))
    rules = [(d["ma"], d["sao"], d["khi"].split(";"), [doc_dieu_kien(k) for k in d["khi"].split(";")], d["loi"]) for d in hs_raw["y"]]
    pre_rules = [(ma, next(d["sao"] for d in hs_raw["y"] if d["ma"] == ma), [doc_dieu_kien(k) for k in khi.split(";")], khi) for ma, khi in sorted(_PRE_M5_7_RULES.items())]

    # 1. Quét vét cạn 17.280 khuôn (60 Hoa Giáp × 2 giới × 12 tháng × 12 giờ, ngày 15)
    cur_hits = {r[0]: [0] * len(r[3]) for r in rules}
    pre_hits = {r[0]: [0] * len(r[2]) for r in pre_rules}
    for jz, (ys, yb) in enumerate(pairs_60):
        for g in ("nam", "nữ"):
            for m in range(1, 13):
                for h in BRANCHES_TVI:
                    ls = cast_la_so(lunar_month=m, lunar_day=15, hour_branch=h, year_stem=ys, year_branch=yb, gender=g)
                    la = La(build_la_so_input(ls, g, birth_year=1924 + jz, age_mu=30))
                    by_star: dict[str, list[int]] = {}
                    for mc in range(12):
                        for s in la.cho[mc]:
                            by_star.setdefault(s, []).append(mc)
                    for ma, sao, _, dks, _ in rules:
                        for mc in by_star.get(sao, ()):
                            for bi, dk in enumerate(dks):
                                if la.dung(dk, mc) is not None:
                                    cur_hits[ma][bi] += 1
                    for ma, sao, dks, _ in pre_rules:
                        for mc in by_star.get(sao, ()):
                            for bi, dk in enumerate(dks):
                                if la.dung(dk, mc) is not None:
                                    pre_hits[ma][bi] += 1

    # 2. Kiểm riêng 6 luật nhạy với lunar_day (0 trên ngày 15) trên dải ngày 1..30
    day15_zero = [r for r in rules if sum(cur_hits[r[0]]) == 0]
    day30_hits: dict[int, int] = {r[0]: 0 for r in day15_zero}
    if day15_zero:
        for day in range(1, 31):
            for jz in range(0, 60, 5):
                ys, yb = pairs_60[jz]
                for m in range(1, 7):
                    for h in ("Tý", "Dần", "Ngọ", "Thân"):
                        ls = cast_la_so(lunar_month=m, lunar_day=day, hour_branch=h, year_stem=ys, year_branch=yb, gender="nam")
                        la = La(build_la_so_input(ls, "nam", birth_year=1924 + jz, age_mu=30))
                        for ma, sao, _, dks, _ in day15_zero:
                            for mc in range(12):
                                if sao in la.cho[mc] and any(la.dung(dk, mc) is not None for dk in dks):
                                    day30_hits[ma] += 1
                                    break

    # 3. Chứng minh đại số 720/720 trạng thái (jz × tv_pos) cho 30055
    dk_30055 = doc_dieu_kien("toi:thai_duong hoi:tang_mon,da_la,hoa_ky")
    states_720 = 0
    hits_30055_720 = 0
    hits_30055_examples = []
    for jz, (ys, yb) in enumerate(pairs_60):
        found_tv: set[int] = set()
        for m in range(1, 13):
            if len(found_tv) == 12:
                break
            for day in range(1, 31):
                ls = cast_la_so(lunar_month=m, lunar_day=day, hour_branch="Tý", year_stem=ys, year_branch=yb, gender="nam")
                tvp = ls["chinh_tinh"]["Tử Vi"]
                if tvp in found_tv:
                    continue
                found_tv.add(tvp)
                states_720 += 1
                la = La(build_la_so_input(ls, "nam", birth_year=1924 + jz, age_mu=30))
                for mc in range(12):
                    if "thai_duong" in la.cho[mc] and la.dung(dk_30055, mc) is not None:
                        hits_30055_720 += 1
                        hits_30055_examples.append({"year_ganzhi": f"{ys} {yb}", "tu_vi_chi": BRANCHES_TVI[tvp], "thai_duong_chi": BRANCHES_TVI[mc]})

    # 4. Chứng minh đại số 144/144 tổ hợp (chi năm × tháng âm) cho nhánh chết cũ của 30094
    dk_30094_dead = doc_dieu_kien(_PRE_TN21_30094_BRANCH1)
    dead_30094_hits = 0
    dead_30094_max_sub = 0
    dead_30094_best = None
    for jz in range(12):
        ys, yb = pairs_60[jz]
        for m in range(1, 13):
            ls = cast_la_so(lunar_month=m, lunar_day=1, hour_branch="Tý", year_stem=ys, year_branch=yb, gender="nam")
            la = La(build_la_so_input(ls, "nam", birth_year=1984 + jz, age_mu=30))
            for mc in range(12):
                if "thien_hy" in la.cho[mc]:
                    tptc = set().union(*(la.cho[(mc + k) % 12] for k in (0, 4, 8, 6)))
                    need = {"hong_loan", "ta_phu", "huu_bat", "thien_rieu"}
                    inter = sorted(need & tptc)
                    if len(inter) > dead_30094_max_sub:
                        dead_30094_max_sub = len(inter)
                        dead_30094_best = {"year_branch": yb, "lunar_month": m, "thien_hy_chi": BRANCHES_TVI[mc], "matched": inter, "missing": sorted(need - tptc)}
                    if la.dung(dk_30094_dead, mc) is not None:
                        dead_30094_hits += 1

    # Kiểm chứng 0 nhánh con chết (trên các nhánh không nhạy lunar_day) cho 7 luật mục tiêu
    target_compare = []
    for ma, sao, dks, pre_khi in pre_rules:
        cur_row = next(r for r in rules if r[0] == ma)
        target_compare.append({
            "ma": ma,
            "sao": sao,
            "pre_m5_khi": pre_khi,
            "pre_m5_hits_17280": sum(pre_hits[ma]),
            "cur_khi": ";".join(cur_row[2]),
            "cur_hits_per_branch_17280": cur_hits[ma],
            "cur_total_hits_17280": sum(cur_hits[ma]),
        })

    # 5. Lập sổ định lượng toàn bộ 101 dị bản Toàn Thư
    db = json.loads((ROOT / "data" / "tu_vi" / "di_ban_toan_thu.json").read_text(encoding="utf-8"))
    ledger_rows = []
    cat_counts: Counter[str] = Counter()
    polarity_rows = []
    for q_label, key in (("Q1", "quyen_1"), ("Q2", "quyen_2")):
        for idx, rec in enumerate(db[key], 1):
            a, b = rec["ban_dang_dich"], rec["ban_in_khac"]
            cat, is_pol, note = _classify_variant(a, b)
            cat_counts[cat] += 1
            entry = {
                "uid": f"{q_label}-{idx:02d}",
                "quyen": q_label,
                "trang_tep": rec["trang_tep"],
                "trang_in": rec["trang_in"],
                "doan": rec["doan"],
                "ban_dang_dich": a,
                "ban_in_khac": b,
                "can_cu": rec["can_cu"],
                "loai_di_ban": cat,
                "dao_cuc_cat_hung": is_pol,
                "ghi_chu": note,
            }
            ledger_rows.append(entry)
            if is_pol:
                polarity_rows.append(entry)

    ledger = {
        "meta": {
            "total_variants": len(ledger_rows),
            "quyen_1_count": len(db["quyen_1"]),
            "quyen_2_count": len(db["quyen_2"]),
            "source_file": "data/tu_vi/di_ban_toan_thu.json",
            "category_counts": dict(cat_counts.most_common()),
            "polarity_reversal_count": len(polarity_rows),
            "can_cu_counts": dict(Counter(r["can_cu"] for r in ledger_rows)),
        },
        "polarity_reversals": polarity_rows,
        "entries": ledger_rows,
    }
    DI_BAN_OUT_JSON.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "ham_so_han_122_audit": {
            "total_rules": len(rules),
            "classes_scanned_day15": 17_280,
            "nonzero_on_day15": len(rules) - len(day15_zero),
            "day15_zero_rules_checked_day1_to_30": day30_hits,
            "rule_30055_exhaustive_720_states": {
                "states_checked": states_720,
                "hits": hits_30055_720,
                "hit_rate_pct": round(100.0 * hits_30055_720 / states_720, 4),
                "examples": hits_30055_examples,
            },
            "rule_30094_dead_branch_1_proof_144": {
                "dead_branch_pruned": _PRE_TN21_30094_BRANCH1,
                "states_checked": 144,
                "hits": dead_30094_hits,
                "max_subset_size": dead_30094_max_sub,
                "best_partial_case": dead_30094_best,
            },
            "all_122_satisfiable": (day30_hits.get(30055, 0) + hits_30055_720 > 0) and all(
                (v > 0 or k == 30055) for k, v in day30_hits.items()
            ),
            "seven_target_before_vs_after": target_compare,
        },
        "di_ban_toan_thu_101_ledger": {
            "output_file": "docs/nghien-cuu-tu-vi/so-di-ban-toan-thu-101.json",
            **ledger["meta"],
        },
    }


# ══════════════════════════════ TN22 ══════════════════════════════

@lru_cache(maxsize=1)
def run_tn22() -> dict[str, Any]:
    rng = random.Random(SEED)
    N = 10_000
    xs_tong: list[float] = []
    xs_hl: list[float] = []
    xs_tv: list[float] = []
    xs_bt: list[float] = []
    xs_cn: list[float] = []
    xs_cc: list[float] = []
    dual = 0
    muc_cnt: Counter[str] = Counter()

    def make_iso_person(g: str) -> tuple[str, int]:
        y = rng.randint(1960, 2005)
        m = rng.randint(1, 12)
        d = rng.randint(1, 28)
        h = rng.randint(0, 23)
        return f"{y:04d}-{m:02d}-{d:02d}T{h:02d}:30:00", y

    def build_chart(iso: str, y: int, g: str) -> tuple[dict, dict, dict]:
        ls = from_birth.cast_la_so_from_birth(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender=g)
        lsi = build_la_so_input(ls, g, birth_year=y)
        bt = cast_bat_tu(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender=g)["tu_tru"]
        hl = cast_ha_lac(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender=g)
        return lsi, bt, hl

    # Cache theo hồ sơ sinh để N=10.000 cực nhanh (pool 2.000 nam + 2.000 nữ ghép ngẫu nhiên 10.000 cặp)
    males = [build_chart(*make_iso_person("nam"), "nam") for _ in range(1000)]
    females = [build_chart(*make_iso_person("nữ"), "nữ") for _ in range(1000)]

    for _ in range(N):
        a = males[rng.randrange(1000)]
        b = females[rng.randrange(1000)]
        r = phan_tich_hop_hon(a[0], a[1], a[2], b[0], b[1], b[2])
        xs_tong.append(float(r["diem_tong"]))
        xs_hl.append(float(r["ha_lac"]["diem"]))
        xs_tv.append(float(r["tu_vi"]["diem"]))
        xs_bt.append(float(r["bat_tu"]["diem"]))
        xs_cn.append(float(r["truc_cuong_nhu"]["diem"]))
        xs_cc.append(float(r["con_cai"]["diem"]))
        if r["khoa_duyen"] and r["cho_phai_giu"]:
            dual += 1
        muc_cnt[r["muc"]] += 1

    # Kiểm độ nhạy lệch +1 canh giờ trên 1.000 cặp
    n_shift = 1000
    shift_muc_change = 0
    shift_ung_flip = 0
    for _ in range(n_shift):
        iso_a, ya = make_iso_person("nam")
        iso_b, yb = make_iso_person("nữ")
        dt_a = datetime.fromisoformat(iso_a)
        iso_a2 = (dt_a + timedelta(hours=2)).isoformat()
        a1 = build_chart(iso_a, ya, "nam")
        a2 = build_chart(iso_a2, (dt_a + timedelta(hours=2)).year, "nam")
        b1 = build_chart(iso_b, yb, "nữ")
        r1 = phan_tich_hop_hon(a1[0], a1[1], a1[2], b1[0], b1[1], b1[2])
        r2 = phan_tich_hop_hon(a2[0], a2[1], a2[2], b1[0], b1[1], b1[2])
        if r1["muc"] != r2["muc"]:
            shift_muc_change += 1
        if r1["truc_cuong_nhu"]["ung_nhau"] != r2["truc_cuong_nhu"]["ung_nhau"]:
            shift_ung_flip += 1

    # Kiểm tra dọn import thừa & đồng bộ tuổi mụ tại cdk_cung_analyzer.py
    cdk_src = (ROOT / "engine" / "tu_vi" / "cdk_cung_analyzer.py").read_text(encoding="utf-8")
    tree = ast.parse(cdk_src)
    ln_fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_compute_luu_nien_years")
    unused_dt_in_ln = any(
        isinstance(n, ast.ImportFrom) and n.module == "datetime" for n in ast.walk(ln_fn)
    )
    has_solar_year_diff = "datetime.now().year - born.year" in cdk_src

    orig_now = from_birth._bay_gio_vn
    orig_yr = from_birth.nam_am_lich_hien_tai
    try:
        from_birth._bay_gio_vn = lambda: datetime(2026, 6, 15, 12, 0)
        from_birth.nam_am_lich_hien_tai = lambda: 2026
        pre_tet = SimpleNamespace(name="Kiểm Thử", birth_datetime_local="1990-01-20T10:00:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
        chart_stub = {"menh_branch": "Dần", "dai_han_cycles": [], "stars": {}}
        ctx_td = cdk_cung_analyzer._build_tong_doan_context(pre_tet, chart_stub, {}, {"per_star_tong_doan": []})
        ctx_dh = cdk_cung_analyzer._build_dai_han_context(pre_tet, chart_stub, {}, {"per_star_tong_doan": []})
        pre_tet_38_ok = ("~38 tuổi mụ" in ctx_td) and ("~38 tuổi mụ" in ctx_dh)
    finally:
        from_birth._bay_gio_vn = orig_now
        from_birth.nam_am_lich_hien_tai = orig_yr

    hl_mean = sum(xs_hl) / N
    hl_std = math.sqrt(sum((x - hl_mean) ** 2 for x in xs_hl) / N)
    tong_mean = sum(xs_tong) / N
    tong_std = math.sqrt(sum((x - tong_mean) ** 2 for x in xs_tong) / N)

    return {
        "hop_hon_10000_after_fix": {
            "n_pairs": N,
            "before_dual_barnum_rate": DUAL_BARNUM_CALIBRATION["before_dual_barnum_rate"],
            "after_dual_barnum_count": dual,
            "after_dual_barnum_rate": round(dual / N, 5),
            "target_max_rate": DUAL_BARNUM_CALIBRATION["target_max_rate"],
            "diem_tong_mean": round(tong_mean, 3),
            "diem_tong_std": round(tong_std, 3),
            "ha_lac_mean": round(hl_mean, 3),
            "ha_lac_std": round(hl_std, 3),
            "pearson_r_vs_diem_tong": {
                "truc_cuong_nhu": _pearson(xs_cn, xs_tong),
                "tu_vi": _pearson(xs_tv, xs_tong),
                "bat_tu": _pearson(xs_bt, xs_tong),
                "ha_lac": _pearson(xs_hl, xs_tong),
                "con_cai": _pearson(xs_cc, xs_tong),
            },
            "tier_distribution_pct": {k: round(100.0 * v / N, 2) for k, v in sorted(muc_cnt.items())},
            "hour_plus_1_fragility_1000": {
                "n_pairs": n_shift,
                "tier_change_pct": round(100.0 * shift_muc_change / n_shift, 2),
                "ung_nhau_flip_pct": round(100.0 * shift_ung_flip / n_shift, 2),
            },
        },
        "cdk_cung_analyzer_cleanup": {
            "unused_datetime_import_in_compute_luu_nien_years": unused_dt_in_ln,
            "solar_year_diff_remaining": has_solar_year_diff,
            "pre_tet_1990_01_20_age_38_in_tong_doan_and_dai_han": pre_tet_38_ok,
        },
    }


def main() -> None:
    t0 = time.time()
    print("[Đợt 6] Đang chạy TN21 (122 luật ham_so_han + chứng minh 30055/30094 + sổ 101 dị bản Toàn Thư)...")
    t21 = run_tn21()
    print(f"  TN21: day15_zero={len(t21['ham_so_han_122_audit']['day15_zero_rules_checked_day1_to_30'])}, 30055={t21['ham_so_han_122_audit']['rule_30055_exhaustive_720_states']['hits']}/720, 30094_b1={t21['ham_so_han_122_audit']['rule_30094_dead_branch_1_proof_144']['hits']}/144, di_ban_pol={t21['di_ban_toan_thu_101_ledger']['polarity_reversal_count']}/101")

    print("[Đợt 6] Đang chạy TN22 (10.000 cặp Hop Hon + kiểm tra cdk_cung_analyzer)...")
    t22 = run_tn22()
    print(f"  TN22: dual_barnum={t22['hop_hon_10000_after_fix']['after_dual_barnum_rate']:.2%}, ha_lac_r={t22['hop_hon_10000_after_fix']['pearson_r_vs_diem_tong']['ha_lac']}, cdk_ok={t22['cdk_cung_analyzer_cleanup']['pre_tet_1990_01_20_age_38_in_tong_doan_and_dai_han']}")

    print("[Đợt 6] Đang chạy TN20 (N=600 Wikidata, 20.000 hoán vị + pillar ablation)...")
    t20 = run_tn20()
    print(f"  TN20: L1={t20['tests_6']['L1_domain_classic_tu_vi']['auroc']} | L5(TV)={t20['tests_6']['L5_loocv_ridge_tu_vi_25d']['loocv_auroc']} | L6(SP)={t20['tests_6']['L6_loocv_ridge_song_phai_50d']['loocv_auroc']} | YEAR_10={t20['pillar_ablation']['year_10']['loocv_auroc']} | p_Fisher={t20['pillar_ablation']['year_stem_kim_thuy_vs_moc_hoa']['fisher_p_two_sided']}")

    elapsed = round(time.time() - t0, 2)
    report = {
        "meta": {
            "wave": 6,
            "date": date.today().isoformat(),
            "seed": SEED,
            "mc_perms": MC_PERMS,
            "elapsed_sec": elapsed,
            "base_sha": "eb5b80cce",
        },
        "tn20": t20,
        "tn21": t21,
        "tn22": t22,
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[done] Đã xuất {OUT_JSON} ({elapsed}s).")


if __name__ == "__main__":
    main()
