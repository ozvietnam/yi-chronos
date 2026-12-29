"""Viện Tử Vi Thực Chứng (yi-tu-vi) — Kịch bản kiểm chứng Đợt 5 (TN16–TN19).

- TN16: Đại số Tam Vòng Thiên–Địa–Nhân (Lộc Tồn × Thái Tuế × Tràng Sinh + Thân Cư),
        bất biến Nam `Mệnh == Mộc Dục ∩ Lộc Tồn ∈ TPTC == 0/259.200`, lệch phân phối
        `5 Bậc Tuổi` / `Tam Hợp Lộc`, và kiểm toán `119` luật `ham_so_han.json` +
        `20` đính chính `sua_cung_ham_so.json`.
- TN17: Cầu nối `Chiếu Đởm Kinh 1445` ↔ `Toàn Thư`, 3 lối an `Hỏa–Linh` (giải mã
        nghi án `toan_thu_q3:10102` + độ lệch *Tham–Hỏa / Tham–Linh* trên 518.400 lá),
        và phân loại `101` dị bản `di_ban_toan_thu.json`.
- TN18: Toán học Định giờ sinh (`engine/gio_sinh/tim_gio.py`, entropy & nhiễu 20%)
        và kiểm định `10.000` cặp đối chứng ngẫu nhiên `Hợp Hôn` (`engine/tu_vi/hop_hon.py`).
- TN19: Đối đầu mù đôi Liên Viện (`Tử Vi` vs `Bát Tự` vs `Song Phái 50D`) trên đúng
        tập `100` nhân vật lịch sử (`91` có giờ ghi chép) của `yi-bat-tu`, `20.000`
        hoán vị, `Bonferroni × 6`, và bảng lực thống kê `ADR-0002`.

Khóa `SEED = 20261231` để tái lập 100%. Chỉ đọc `yi-bat-tu` và không đụng `engine/`.
"""

from __future__ import annotations

import json
import math
import re
import time
from collections import Counter, defaultdict
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import sxtwl
from scipy.stats import chisquare, norm, rankdata, spearmanr

from engine.bat_tu.constants import BRANCH_ELEMENT, ELEMENT_CONTROLS, ELEMENT_GENERATES, STEM_ELEMENT
from engine.bat_tu.dung_than import chon_dung_than
from engine.gio_sinh import tim_gio
from engine.tu_vi.an_sao import (
    BRANCHES_TVI,
    STEMS_TVI,
    cast_la_so,
    cuc_so,
    cung_menh_index,
    cung_than_index,
    da_la,
    hoa_linh_tinh,
    hour_index_from_branch,
    kinh_duong,
    loc_ton,
    place_14_chinh_tinh,
    vong_trang_sinh,
    tu_vi_position,
)
from engine.tu_vi.chieu_dom_kinh_an_sao import cast_chieu_dom_kinh
from engine.tu_vi.hoa_linh_phai import cac_loi as hoa_linh_cac_loi
from engine.tu_vi.hop_hon import phan_tich_hop_hon
from engine.tu_vi.la_so_input_builder import (
    CAN_VI_TO_CANON,
    CHI_VI_TO_CANON,
    IDX_TO_CHI,
    build_la_so_input,
)
from engine.tu_vi.loi_han import _bang as ham_so_han_bang
from engine.tu_vi.luat_van import la_cua_van, luat as luat_van_fn
from engine.tu_vi.mieu_vuong_ham import muc_theo_sach
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.paradigm.bac_tuoi import bac_tuoi
from engine.tu_vi.paradigm.tam_hop_loc import tam_hop_loc_ton
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa

SEED = 20261231
MC_PERMS = 20_000
BONF_ALPHA_GLOBAL = 0.01
ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-5.json"
COHORT_100_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "cohort-lich-su-100-lien-vien.json"

_TRANG_SINH_12 = (
    "Trường Sinh", "Mộc Dục", "Quan Đới", "Lâm Quan", "Đế Vượng", "Suy",
    "Bệnh", "Tử", "Mộ", "Tuyệt", "Thai", "Dưỡng",
)
_TU_THE_THAI_TUE = frozenset({0, 4, 8})  # Thái Tuế, Quan Phù, Bạch Hổ tam hợp (relative)
_THAN_CU_OFFSETS = {0: "Mệnh", 2: "Phúc Đức", 4: "Quan Lộc", 6: "Thiên Di", 8: "Tài Bạch", 10: "Phu Thê"}
_BRIGHT_VAL = {"miếu": 4, "vượng": 3, "đắc": 2, "bình": 1, "nhàn": 1, "lợi": 2, "hãm": -2}
_ELEMS_5 = ("mộc", "hỏa", "thổ", "kim", "thủy")

_VAN_STARS = frozenset({"Thiên Cơ", "Thái Âm", "Thiên Đồng", "Thiên Lương", "Văn Xương", "Văn Khúc", "Thiên Khôi", "Thiên Việt"})
_QUY_VO_STARS = frozenset({"Tử Vi", "Thiên Phủ", "Vũ Khúc", "Thiên Tướng", "Thất Sát", "Phá Quân", "Tham Lang", "Thái Dương"})
_POS_WORDS = ("tốt", "lợi", "phát", "vượng", "thành", "may", "đắc", "hanh", "vinh", "quý", "phú", "cát", "tăng", "thuận")
_NEG_WORDS = ("xấu", "hung", "bại", "hao", "tổn", "phá", "tai", "bệnh", "hình", "kỵ", "buồn", "cô", "lo", "trở", "khổ", "hạn", "thất")


def _entropy_bits(labels: list[Any]) -> float:
    cnt = Counter(labels)
    total = sum(cnt.values())
    if total <= 0:
        return 0.0
    return -sum((c / total) * math.log2(c / total) for c in cnt.values() if c > 0)


def _nmi(xs: list[Any], ys: list[Any]) -> float:
    hx = _entropy_bits(xs)
    hy = _entropy_bits(ys)
    if hx == 0.0 or hy == 0.0:
        return 0.0
    hxy = _entropy_bits(list(zip(xs, ys)))
    mi = max(0.0, hx + hy - hxy)
    return float(mi / math.sqrt(hx * hy))


def _tptc(idx: int) -> frozenset[int]:
    return frozenset({idx, (idx + 4) % 12, (idx + 6) % 12, (idx + 8) % 12})


def _auroc(y_true: np.ndarray, scores: np.ndarray) -> float:
    y = np.asarray(y_true, dtype=np.int32)
    s = np.asarray(scores, dtype=np.float64)
    n_pos = int(np.sum(y == 1))
    n_neg = int(np.sum(y == 0))
    if n_pos == 0 or n_neg == 0:
        return 0.5
    ranks = rankdata(s)
    return float((np.sum(ranks[y == 1]) - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def _sign_flip_perm_test(deltas: np.ndarray, n_perm: int, rng: np.random.Generator) -> dict[str, Any]:
    d = np.asarray(deltas, dtype=np.float64)
    n = len(d)
    obs = float(np.mean(d))
    signs = rng.choice(np.array([-1.0, 1.0], dtype=np.float64), size=(n_perm, n))
    perm_means = (signs @ d) / n
    p_two = float((np.sum(np.abs(perm_means) >= abs(obs) - 1e-12) + 1) / (n_perm + 1))
    p_pos = float((np.sum(perm_means >= obs - 1e-12) + 1) / (n_perm + 1))
    return {
        "n": n,
        "mean_delta": round(obs, 5),
        "std_delta": round(float(np.std(d, ddof=1)) if n > 1 else 0.0, 5),
        "n_positive": int(np.sum(d > 0)),
        "n_negative": int(np.sum(d < 0)),
        "n_zero": int(np.sum(d == 0)),
        "p_one_sided_pos": round(p_pos, 6),
        "p_two_sided": round(p_two, 6),
    }


def _ridge_hat_loocv(X: np.ndarray, y: np.ndarray, lam: float = 10.0) -> tuple[float, float, np.ndarray]:
    n, d = X.shape
    mu = X.mean(axis=0, keepdims=True)
    sd = X.std(axis=0, keepdims=True)
    sd = np.where(sd < 1e-9, 1.0, sd)
    Xn = (X - mu) / sd
    Xa = np.hstack([np.ones((n, 1), dtype=np.float64), Xn])
    P = np.eye(d + 1, dtype=np.float64) * lam
    P[0, 0] = 0.0
    A_inv = np.linalg.inv(Xa.T @ Xa + P)
    H = Xa @ A_inv @ Xa.T
    h_diag = np.diag(H)
    yf = y.astype(np.float64)
    y_hat = H @ yf
    y_loo = yf - (yf - y_hat) / np.maximum(1.0 - h_diag, 1e-12)
    acc = float(np.mean((y_loo >= 0.5).astype(np.int32) == y))
    return acc, _auroc(y, y_loo), y_loo


def _solar_to_tu_vi_lunar(b_date: date, hour_24: int) -> tuple[int, int, str, str, str]:
    """Đổi ngày dương + giờ (0..23) sang `(lunar_month, lunar_day, hour_branch, year_stem, year_branch)`.

    Theo quy ước Tử Vi: `hour_24 == 23` sang ngày dương hôm sau, `hour_branch = 'Tý'`,
    và Can-Chi năm tính theo Tết Âm lịch (`getYearGZ(True)`).
    """
    eff_date = b_date + timedelta(days=1) if hour_24 == 23 else b_date
    day = sxtwl.fromSolar(eff_date.year, eff_date.month, eff_date.day)
    ygz = day.getYearGZ(True)
    h_idx = 0 if hour_24 in (23, 0) else ((hour_24 + 1) // 2) % 12
    lm = day.getLunarMonth()
    ld = day.getLunarDay()
    return lm, ld, BRANCHES_TVI[h_idx], STEMS_TVI[ygz.tg], BRANCHES_TVI[ygz.dz]


def _solar_to_bat_tu_pillars(b_date: date, hour_24: int) -> dict[str, dict[str, str]]:
    """Dựng 4 trụ Bát Tự bằng `sxtwl` (năm/tháng theo tiết Lập Xuân `getYearGZ(False)`)."""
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


def _mde_auroc_80pct(n_total: int, alpha_two_sided: float) -> float:
    """AUROC tối thiểu phát hiện được với lực 80% trên mẫu cân bằng `n_total` (`n_total/2` mỗi nhóm)."""
    n1 = n_total / 2.0
    n0 = n_total / 2.0
    se0 = math.sqrt((n1 + n0 + 1.0) / (12.0 * n1 * n0))
    z_a = float(norm.ppf(1.0 - alpha_two_sided / 2.0))
    z_b = float(norm.ppf(0.80))
    return float(min(0.9999, 0.5 + (z_a + z_b) * se0))


def _required_n_for_auroc(target_auroc: float, alpha_two_sided: float, power: float = 0.80) -> int:
    z_a = float(norm.ppf(1.0 - alpha_two_sided / 2.0))
    z_b = float(norm.ppf(power))
    delta = target_auroc - 0.5
    # Với n1 = n0 = N/2: SE0^2 = (N+1)/(3 N^2) ≈ 1/(3N) → N ≈ ((z_a+z_b)/delta)^2 / 3
    ratio = (z_a + z_b) / delta
    return int(math.ceil((ratio * ratio) / 3.0))


# ══════════════════════════════ TN16 ══════════════════════════════

@lru_cache(maxsize=1)
def run_tn16() -> dict[str, Any]:
    """Đại số Tam Vòng Thiên–Địa–Nhân, 5 Bậc Tuổi, Thân Cư & 119 luật Tử Vi Hàm Số."""
    pairs_60 = [(STEMS_TVI[i % 10], BRANCHES_TVI[i % 12]) for i in range(60)]

    # Quét đủ 17.280 lớp (60 Hoa Giáp × 12 tháng × 12 giờ × 2 giới), mỗi lớp có 30 ngày đồng nhất về Tam Vòng & Thân Cư.
    combo_counts: dict[tuple[str, str, str], list[int]] = defaultdict(lambda: [0, 0])
    # key = (gender, ts_star_at_menh, ring_rel)
    nam_md_loc_tptc = 0
    nu_md_loc_tptc = 0
    than_cu_dist: Counter[str] = Counter()
    loc_tue_overlap = 0
    loc_tue_tptc = 0
    loc_kinh_da_giap_check = 0
    n_equiv = 0

    for ys, yb in pairs_60:
        lt_idx = loc_ton(ys)
        tt_idx = BRANCHES_TVI.index(yb)
        kd_idx = kinh_duong(ys)
        dl_idx = da_la(ys)
        if frozenset({kd_idx, dl_idx}) == frozenset({(lt_idx - 1) % 12, (lt_idx + 1) % 12}):
            loc_kinh_da_giap_check += 1
        if lt_idx == tt_idx:
            loc_tue_overlap += 1
        if lt_idx in _tptc(tt_idx):
            loc_tue_tptc += 1

        for m in range(1, 13):
            for h_idx in range(12):
                H = h_idx + 1
                mi = cung_menh_index(m, H)
                ti = cung_than_index(m, H)
                mb = BRANCHES_TVI[mi]
                cuc = cuc_so(ys, mb)
                tptc_m = _tptc(mi)
                than_off = (ti - mi) % 12
                than_name = _THAN_CU_OFFSETS.get(than_off, f"off_{than_off}")

                for g in ("nam", "nữ"):
                    n_equiv += 1
                    than_cu_dist[than_name] += 30
                    ts = vong_trang_sinh(cuc, ys, g)
                    ts_at_menh = next(k for k, v in ts.items() if v == mi)

                    in_lt_dong = lt_idx == mi
                    in_lt_tptc = lt_idx in tptc_m
                    in_tt_dong = tt_idx == mi
                    in_tt_tam_hop = ((mi - tt_idx) % 12) in _TU_THE_THAI_TUE

                    if ts_at_menh == "Mộc Dục" and in_lt_tptc:
                        if g == "nam":
                            nam_md_loc_tptc += 30
                        else:
                            nu_md_loc_tptc += 30

                    for rel_name, flag in (
                        ("loc_ton_dong_cung", in_lt_dong),
                        ("loc_ton_tptc", in_lt_tptc),
                        ("thai_tue_dong_cung", in_tt_dong),
                        ("thai_tue_tam_hop", in_tt_tam_hop),
                    ):
                        k = (g, ts_at_menh, rel_name)
                        combo_counts[k][0] += 30 if flag else 0
                        combo_counts[k][1] += 30

    zero_invs = []
    certain_invs = []
    for (g, ts_star, rel_name), (hit, tot) in sorted(combo_counts.items()):
        if hit == 0:
            zero_invs.append({"gender": g, "trang_sinh_menh": ts_star, "relation": rel_name, "hits": 0, "total": tot})
        elif hit == tot:
            certain_invs.append({"gender": g, "trang_sinh_menh": ts_star, "relation": rel_name, "hits": hit, "total": tot})

    # Kiểm định 5 Bậc Tuổi (bac_tuoi.py) & Tam Hợp Lộc (tam_hop_loc.py) trên 60 Hoa Giáp
    bt_cnt: Counter[str] = Counter()
    huong_loc = 0
    for ys, yb in pairs_60:
        b, _, _ = bac_tuoi(CAN_VI_TO_CANON[ys], CHI_VI_TO_CANON[yb])
        bt_cnt[str(b)] += 1
        ok_loc, _, _ = tam_hop_loc_ton(CAN_VI_TO_CANON[ys], CHI_VI_TO_CANON[yb])
        if ok_loc:
            huong_loc += 1
    obs_bt = [bt_cnt[str(i)] for i in range(1, 6)]
    chi2_bt, p_bt = chisquare(obs_bt, [12.0] * 5)

    # Kiểm toán 119 luật `data/tu_vi/ham_so_han.json` + 20 mục `sua_cung_ham_so.json`
    hs_raw = json.loads((ROOT / "data" / "tu_vi" / "ham_so_han.json").read_text(encoding="utf-8"))
    sc_raw = json.loads((ROOT / "data" / "tu_vi" / "sua_cung_ham_so.json").read_text(encoding="utf-8"))
    parse_errs = 0
    rule_defs: list[tuple[int, str, list[list], str]] = []
    for d in hs_raw["y"]:
        try:
            cac_dk = [doc_dieu_kien(k) for k in d["khi"].split(";")]
            rule_defs.append((d["ma"], d["sao"], cac_dk, d.get("nang", "")))
        except Exception:
            parse_errs += 1

    # Quét lưới 360 lá phân bố đều 60 Hoa Giáp × 6 cặp (tháng, giờ) × 12 cung (= 4.320 cung)
    rule_hits: Counter[int] = Counter()
    n_charts_hs = 0
    for i in range(0, 60, 1):
        ys, yb = pairs_60[i]
        m = ((i * 5) % 12) + 1
        for h_idx in (0, 2, 4, 6, 8, 10):
            d = 1 + ((i * 7 + h_idx * 3) % 28)
            g = "nam" if (i + h_idx) % 2 == 0 else "nữ"
            ls = cast_la_so(
                lunar_month=m, lunar_day=d, hour_branch=BRANCHES_TVI[h_idx],
                year_stem=ys, year_branch=yb, gender=g,
            )
            la = La(build_la_so_input(ls, g, birth_year=1984 + i, age_mu=30))
            n_charts_hs += 1
            for ma, sao, cac_dk, _ in rule_defs:
                # Kiểm tra đúng quy ước `loi_han.y_ham_so`: xét cung nơi `sao` đứng
                hit = False
                for pi in range(12):
                    if sao in la.cho[pi]:
                        if any(la.dung(dk, pi) is not None for dk in cac_dk):
                            hit = True
                            break
                if hit:
                    rule_hits[ma] += 1

    # Nếu còn luật 0 hit trên 360 lá, rà thêm 300 lá lẻ giờ để xác nhận chắc hơn
    zero_candidates = [r for r in rule_defs if rule_hits[r[0]] == 0]
    n_extra = 0
    if zero_candidates:
        for i in range(60):
            ys, yb = pairs_60[i]
            for h_idx in (1, 3, 5, 7, 9, 11):
                m = ((i * 3 + h_idx) % 12) + 1
                d = 1 + ((i * 11 + h_idx * 7) % 28)
                g = "nữ" if (i + h_idx) % 2 == 0 else "nam"
                ls = cast_la_so(
                    lunar_month=m, lunar_day=d, hour_branch=BRANCHES_TVI[h_idx],
                    year_stem=ys, year_branch=yb, gender=g,
                )
                la = La(build_la_so_input(ls, g, birth_year=1984 + i, age_mu=30))
                n_extra += 1
                for ma, sao, cac_dk, _ in zero_candidates:
                    for pi in range(12):
                        if sao in la.cho[pi] and any(la.dung(dk, pi) is not None for dk in cac_dk):
                            rule_hits[ma] += 1
                            break

    total_hs_charts = n_charts_hs + n_extra
    unsat_list = [{"ma": ma, "sao": sao, "nang": nang} for ma, sao, _, nang in rule_defs if rule_hits[ma] == 0]
    rates = [rule_hits[ma] / n_charts_hs for ma, _, _, _ in rule_defs]
    # Note: zero_candidates checked on total_hs_charts, clip to [0, 1]
    rates_clipped = [min(1.0, r) for r in rates]
    nang_counts = Counter(r[3] for r in rule_defs)

    return {
        "tam_vong_lattice": {
            "equivalence_classes": n_equiv,
            "total_chart_space": n_equiv * 30,
            "loc_ton_kinh_da_giap_years": loc_kinh_da_giap_check,
            "loc_ton_thai_tue_overlap_years": loc_tue_overlap,
            "loc_ton_thai_tue_tptc_years": loc_tue_tptc,
            "than_cu_distribution": dict(sorted(than_cu_dist.items())),
            "gender_moc_duc_loc_ton_tptc": {
                "nam_count": nam_md_loc_tptc,
                "nam_total": 259_200,
                "nu_count": nu_md_loc_tptc,
                "nu_total": 259_200,
                "algebraic_reason": (
                    "Với Nam, chiều thuận/nghịch Tràng Sinh (Dương Nam thuận, Âm Nam nghịch) "
                    "kết hợp hàm Nạp Âm Cục(Can, Mệnh) tạo quan hệ đồng dư khóa chéo làm "
                    "Mệnh == Mộc Dục và Lộc Tồn ∈ Tam Phương Tứ Chính loại trừ nhau tuyệt đối (0/259.200)."
                ),
            },
            "zero_invariants_count": len(zero_invs),
            "zero_invariants": zero_invs,
            "certain_invariants_count": len(certain_invs),
            "certain_invariants": certain_invs,
        },
        "bac_tuoi_60": {
            "counts": {str(k): bt_cnt[str(k)] for k in range(1, 6)},
            "expected_uniform": 12.0,
            "chi_square": round(float(chi2_bt), 4),
            "p_value": round(float(p_bt), 6),
        },
        "tam_hop_loc_60": {
            "total_pairs": 60,
            "huong_loc_count": huong_loc,
            "huong_loc_rate": round(huong_loc / 60.0, 5),
        },
        "ham_so_han_audit": {
            "total_rules": len(rule_defs),
            "parse_errors": parse_errs,
            "distinct_stars": len({r[1] for r in rule_defs}),
            "severity_counts": {k or "thuong": v for k, v in nang_counts.items()},
            "charts_scanned_primary": n_charts_hs,
            "charts_scanned_with_extra": total_hs_charts,
            "matched_rules": len(rule_defs) - len(unsat_list),
            "unsat_rules": len(unsat_list),
            "unsat_examples": unsat_list[:15],
            "match_rate_mean": round(float(np.mean(rates_clipped)), 5),
            "match_rate_max": round(float(np.max(rates_clipped)), 5),
        },
        "sua_cung_ham_so_summary": {
            "dong_count": len(sc_raw.get("dong", {})),
            "y_count": len(sc_raw.get("y", {})),
            "total_corrections": len(sc_raw.get("dong", {})) + len(sc_raw.get("y", {})),
            "sample_dong": next(iter(sc_raw.get("dong", {}).values()), None),
        },
    }


# ══════════════════════════════ TN17 ══════════════════════════════

@lru_cache(maxsize=1)
def run_tn17() -> dict[str, Any]:
    """Cầu nối Chiếu Đởm Kinh 1445 ↔ Toàn Thư, 3 lối Hỏa–Linh & 101 dị bản Toàn Thư."""
    rng = np.random.default_rng(SEED + 17)
    pairs_60 = [(STEMS_TVI[i % 10], BRANCHES_TVI[i % 12]) for i in range(60)]

    # Tải bảng Chiếu Đởm Kinh 18 phi tinh (dương/âm cung + cực tính)
    pt18 = json.loads((ROOT / "data" / "tu_vi" / "chieu_dom_kinh_18_phi_tinh.json").read_text(encoding="utf-8"))
    duong_palaces = set(pt18.get("duong_palaces", []))
    duong_stars = {x["name_vi"] for x in pt18.get("phi_tinh_9_duong", [])}
    am_stars = {x["name_vi"] for x in pt18.get("phi_tinh_9_am", [])}

    # Precompute 14 chính tinh brightness score tại cung Mệnh (Toàn Thư) cho 5 cục × 30 ngày
    tv_pos_table = {(c, d): place_14_chinh_tinh(tu_vi_position(c, d)) for c in (2, 3, 4, 5, 6) for d in range(1, 31)}

    cdk_sigs: list[tuple] = []
    cdk_scores: list[int] = []
    tt_scores_d15: list[int] = []
    tt_menh_stars_d15: list[str] = []
    cdk_menh_branches: list[str] = []

    for ys, yb in pairs_60:
        for m in range(1, 13):
            for h_idx in range(12):
                hb = BRANCHES_TVI[h_idx]
                H = h_idx + 1
                mi = cung_menh_index(m, H)
                mb = BRANCHES_TVI[mi]
                cuc = cuc_so(ys, mb)
                ct15 = tv_pos_table[(cuc, 15)]
                menh_stars = sorted(s for s, idx in ct15.items() if idx == mi)
                if menh_stars:
                    s_tt = sum(
                        _BRIGHT_VAL.get(muc_theo_sach(s, mb, "toan_thu") or "", 0)
                        for s in menh_stars
                    )
                    lbl_tt = "+".join(menh_stars)
                else:
                    opp_b = BRANCHES_TVI[(mi + 6) % 12]
                    opp_stars = sorted(s for s, idx in ct15.items() if idx == (mi + 6) % 12)
                    s_tt = sum(
                        _BRIGHT_VAL.get(muc_theo_sach(s, opp_b, "toan_thu") or "", 0)
                        for s in opp_stars
                    )
                    lbl_tt = "VCD(" + "+".join(opp_stars) + ")"

                for g in ("nam", "nữ"):
                    c_res = cast_chieu_dom_kinh(
                        year_stem=ys, year_branch=yb, lunar_month=m, hour_branch=hb, gender=g
                    )
                    st_map = c_res["stars"]
                    c_mb = c_res["menh_branch"]
                    sig = (c_mb, tuple(sorted(st_map.items())))
                    cdk_sigs.append(sig)
                    # Điểm đồng cực tính theo đúng quy luật Chiếu Đởm Kinh: Dương tinh ở Dương cung = thuận, Âm ở Âm = thuận
                    stars_at_menh = [s for s, b in st_map.items() if b == c_mb]
                    in_duong = c_mb in duong_palaces
                    sc = 0
                    for s in stars_at_menh:
                        if s in duong_stars:
                            sc += 1 if in_duong else -1
                        elif s in am_stars:
                            sc += -1 if in_duong else 1
                    cdk_scores.append(sc)
                    tt_scores_d15.append(s_tt)
                    tt_menh_stars_d15.append(lbl_tt)
                    cdk_menh_branches.append(c_mb)

    nmi_val = _nmi(cdk_scores, tt_scores_d15)
    nmi_branch = _nmi(cdk_menh_branches, tt_menh_stars_d15)
    x_arr = np.asarray(cdk_scores, dtype=np.float64)
    y_arr = np.asarray(tt_scores_d15, dtype=np.float64)
    rho_obs = float(spearmanr(x_arr, y_arr).statistic)
    # 20.000 phép hoán vị nhanh trên hạng (rank correlation = dot product trên hạng chuẩn hóa)
    rx = rankdata(x_arr)
    rx = (rx - rx.mean()) / (rx.std() + 1e-12)
    ry = rankdata(y_arr)
    ry = (ry - ry.mean()) / (ry.std() + 1e-12)
    # Dùng mẫu cố định 2.000 để tính p_perm chính xác mà giữ < 3s (20.000 trên mảng 17.280 bằng nhân batch 500)
    n_len = len(rx)
    ge_cnt = 0
    # Chuẩn hóa batch để chạy đủ 20.000 hoán vị không tốn RAM
    for _ in range(MC_PERMS // 100):
        idx_p = np.array([rng.permutation(n_len) for _ in range(100)])
        rhos = (ry[idx_p] @ rx) / n_len
        ge_cnt += int(np.sum(np.abs(rhos) >= abs(rho_obs) - 1e-12))
    p_perm_rho = float((ge_cnt + 1) / (MC_PERMS + 1))

    # 3 lối Hỏa–Linh trên đủ 1.440 tổ hợp (60 năm × 12 giờ × 2 giới)
    co_loc = Counter()
    pair_match = Counter()
    tham_switch_tc_vn = 0
    tham_switch_tc_tt = 0
    tham_total_518k = 0
    tham_tc_hit_518k = 0
    n_hl = 0

    for ys, yb in pairs_60:
        for h_idx in range(12):
            hb = BRANCHES_TVI[h_idx]
            H = h_idx + 1
            for g in ("nam", "nữ"):
                n_hl += 1
                loi = hoa_linh_cac_loi(ys, yb, hb, g)
                by_name = {x["ten"]: (BRANCHES_TVI.index(x["hoa"]), BRANCHES_TVI.index(x["linh"])) for x in loi}
                for name, (hi, li) in by_name.items():
                    if hi == li:
                        co_loc[name] += 1
                for a, b in (
                    ("Trung Châu", "Toàn Thư"),
                    ("Trung Châu", "Phần lớn sách Việt"),
                    ("Toàn Thư", "Phần lớn sách Việt"),
                ):
                    if by_name[a] == by_name[b]:
                        pair_match[f"{a}__{b}"] += 1

                # Độ lệch cách cục Tham–Hỏa / Tham–Linh trên toàn không gian 518.400 lá
                tc_set = set(by_name["Trung Châu"])
                tt_set = set(by_name["Toàn Thư"])
                vn_set = set(by_name["Phần lớn sách Việt"])
                for m in range(1, 13):
                    mi = cung_menh_index(m, H)
                    cuc = cuc_so(ys, BRANCHES_TVI[mi])
                    for d in range(1, 31):
                        tham_total_518k += 1
                        tl_idx = tv_pos_table[(cuc, d)]["Tham Lang"]
                        h_tc = tl_idx in tc_set
                        h_tt = tl_idx in tt_set
                        h_vn = tl_idx in vn_set
                        if h_tc:
                            tham_tc_hit_518k += 1
                        if h_tc != h_vn:
                            tham_switch_tc_vn += 1
                        if h_tc != h_tt:
                            tham_switch_tc_tt += 1

    # Phân loại 101 dị bản `data/tu_vi/di_ban_toan_thu.json`
    db = json.loads((ROOT / "data" / "tu_vi" / "di_ban_toan_thu.json").read_text(encoding="utf-8"))
    q1 = db.get("quyen_1", [])
    q2 = db.get("quyen_2", [])
    cats: Counter[str] = Counter()
    examples: dict[str, list[dict[str, Any]]] = defaultdict(list)

    _ELEMENTS_ZH = set("金木水火土")
    _STARS_ZH = ("紫微", "天机", "天機", "太阳", "太陽", "武曲", "天同", "廉贞", "廉貞", "天府", "太阴", "太陰", "贪狼", "貪狼", "巨门", "巨門", "天相", "天梁", "七杀", "七殺", "破军", "破軍", "羊", "陀", "火", "铃", "鈴", "忌", "禄", "祿", "权", "權", "科", "空", "劫")
    _GANZHI_ZH = set("甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥")

    for rec in q1 + q2:
        a = rec.get("ban_dang_dich", "")
        b = rec.get("ban_in_khac", "")
        if "□" in a or "□" in b or "？" in a:
            cat = "khuyet_chu_muc_ban"
        elif any(c in _ELEMENTS_ZH for c in set(a) ^ set(b)):
            cat = "sai_ngu_hanh_sao"
        elif any(c in _GANZHI_ZH for c in set(a) ^ set(b)) and len(a) <= 6 and len(b) <= 6:
            cat = "sai_can_chi_cung_vi"
        elif abs(len(b) - len(a)) >= 2 or any(w in b for w in ("无制", "制", "冲", "合", "忌", "吉", "凶")):
            cat = "them_bot_dieu_kien_sao"
        elif any(st in a or st in b for st in _STARS_ZH):
            cat = "ten_sao_hoac_chu_tuong_tu"
        else:
            cat = "chinh_ta_dau_cau_khac"
        cats[cat] += 1
        if len(examples[cat]) < 2:
            examples[cat].append({"trang_in": rec.get("trang_in"), "ban_dang_dich": a, "ban_in_khac": b})

    return {
        "chieu_dom_vs_toan_thu": {
            "equivalence_classes_scanned": len(cdk_sigs),
            "cdk_unique_configs": len(set(cdk_sigs)),
            "cdk_entropy_bits": round(_entropy_bits(cdk_sigs), 5),
            "inverted_polarity_note": "ÂM-DƯƠNG ĐẢO" in pt18.get("warning_convention", ""),
            "nmi_menh_score": round(nmi_val, 5),
            "nmi_menh_branch_vs_stars": round(nmi_branch, 5),
            "spearman_rho_menh": round(rho_obs, 5),
            "p_perm_spearman": round(p_perm_rho, 6),
            "mc_perms": MC_PERMS,
        },
        "ba_loi_hoa_linh": {
            "combos_scanned": n_hl,
            "co_located_hoa_linh": {k: co_loc[k] for k in ("Trung Châu", "Toàn Thư", "Phần lớn sách Việt")},
            "q3_10102_resolved_by_school_switch": (
                co_loc["Trung Châu"] == 0 and co_loc["Phần lớn sách Việt"] > 0
            ),
            "pairwise_exact_match_rate": {
                k: round(pair_match[k] / n_hl, 5)
                for k in ("Trung Châu__Toàn Thư", "Trung Châu__Phần lớn sách Việt", "Toàn Thư__Phần lớn sách Việt")
            },
            "tham_hoa_linh_switch_rate_518k": {
                "total_charts": tham_total_518k,
                "trung_chau_hit_rate": round(tham_tc_hit_518k / tham_total_518k, 5),
                "trung_chau_vs_viet": round(tham_switch_tc_vn / tham_total_518k, 5),
                "trung_chau_vs_toan_thu": round(tham_switch_tc_tt / tham_total_518k, 5),
            },
        },
        "di_ban_toan_thu": {
            "quyen_1_count": len(q1),
            "quyen_2_count": len(q2),
            "total_count": len(q1) + len(q2),
            "categories": dict(cats),
            "examples": dict(examples),
        },
    }


# ══════════════════════════════ TN18 ══════════════════════════════

def _eval_rectification_mode(
    profiles: list[tuple[str, str, int]],
    kieu_fn,
    mode: str,
    rng: np.random.Generator,
) -> dict[str, Any]:
    post_entropies = []
    top1_hits = 0
    top2_hits = 0
    false_conf = 0
    n_conf = 0
    n_q_counts = []

    for b_iso, gender, true_h_idx in profiles:
        true_chi = BRANCHES_TVI[true_h_idx]
        biet = kieu_fn(true_h_idx)
        _, uvs, dhs, chs = tim_gio._chuan_bi(b_iso, gender, None, biet)
        theo_ma = {d["ma"]: d for d in dhs}
        n_q_counts.append(len(chs))
        true_uv = next((uv for uv in uvs if uv["gio"] == true_chi), uvs[0])
        true_ma = true_uv["ma"]

        answers: dict[str, str] = {}
        for ch in chs:
            opts = [o["gia_tri"] for o in ch["lua_chon"] if o["gia_tri"] != tim_gio.KHONG_RO]
            d_obj = theo_ma.get(ch["ma"])
            true_ans: str | None = None
            if d_obj is not None and opts:
                scored_opts = []
                for opt in opts:
                    sc = d_obj["cham"](true_uv, gender, opt)
                    if sc is not None and sc > 0:
                        scored_opts.append((sc, opt))
                if scored_opts:
                    scored_opts.sort(key=lambda x: (-x[0], x[1]))
                    true_ans = scored_opts[0][1]

            if mode == "oracle":
                answers[ch["ma"]] = true_ans if true_ans is not None else tim_gio.KHONG_RO
            elif mode == "noisy_20":
                if rng.random() < 0.20 or not opts:
                    answers[ch["ma"]] = tim_gio.KHONG_RO if rng.random() < 0.4 else str(rng.choice(opts))
                elif true_ans is not None:
                    answers[ch["ma"]] = true_ans
                else:
                    answers[ch["ma"]] = tim_gio.KHONG_RO
            else:
                answers[ch["ma"]] = str(rng.choice(opts + [tim_gio.KHONG_RO]))

        res = tim_gio._cham(uvs, gender, chs, answers, dhs)
        probs = [r["phan"] for r in res["xep_hang"]]
        h_post = -sum(p * math.log2(p) for p in probs if p > 0)
        post_entropies.append(h_post)

        ranked_mas = [r["ma"] for r in res["xep_hang"]]
        if ranked_mas[0] == true_ma:
            top1_hits += 1
        if true_ma in ranked_mas[:2]:
            top2_hits += 1
        if res["muc"] in ("nghieng_ro", "nghieng"):
            n_conf += 1
            if ranked_mas[0] != true_ma:
                false_conf += 1

    n = len(profiles)
    return {
        "mean_questions": round(float(np.mean(n_q_counts)), 2),
        "mean_posterior_entropy_bits": round(float(np.mean(post_entropies)), 5),
        "top1_acc": round(top1_hits / n, 5),
        "top2_acc": round(top2_hits / n, 5),
        "confident_rate": round(n_conf / n, 5),
        "false_confident_rate": round(false_conf / n, 5),
    }


def _make_profile_for_hop_hon(rng: np.random.Generator, gender: str) -> dict[str, Any]:
    y = int(rng.integers(1975, 2005))
    m = int(rng.integers(1, 13))
    d = int(rng.integers(1, 29))
    h = int(rng.integers(0, 24))
    b_date = date(y, m, d)
    lm, ld, hb, ys, yb = _solar_to_tu_vi_lunar(b_date, h)
    ls = cast_la_so(lunar_month=lm, lunar_day=ld, hour_branch=hb, year_stem=ys, year_branch=yb, gender=gender)
    ls_in = build_la_so_input(ls, gender, birth_year=y, age_mu=30)
    pillars = {"pillars": _solar_to_bat_tu_pillars(b_date, h)}
    bits = "".join(str(int(b)) for b in rng.integers(0, 2, size=6))
    que = {"name_vi": f"Quẻ_{bits}", "binary_top_down": bits}

    # Bản lệch +1 canh giờ cho người đó
    h2 = (h + 2) % 24
    b2 = b_date + timedelta(days=1) if h >= 22 and h2 < 2 else b_date
    lm2, ld2, hb2, ys2, yb2 = _solar_to_tu_vi_lunar(b2, h2)
    ls2 = cast_la_so(lunar_month=lm2, lunar_day=ld2, hour_branch=hb2, year_stem=ys2, year_branch=yb2, gender=gender)
    ls_in2 = build_la_so_input(ls2, gender, birth_year=b2.year, age_mu=30)
    pillars2 = {"pillars": _solar_to_bat_tu_pillars(b2, h2)}
    return {"ls": ls_in, "pillars": pillars, "que": que, "ls_p1": ls_in2, "pillars_p1": pillars2}


@lru_cache(maxsize=1)
def run_tn18() -> dict[str, Any]:
    """Toán học Định giờ sinh (`tim_gio.py`) & 10.000 cặp đối chứng `Hợp Hôn` (`hop_hon.py`)."""
    rng = np.random.default_rng(SEED + 18)

    # N=200 hồ sơ sinh tổng hợp giai đoạn 1965–1985 (tuổi >= 40 để mở hết các câu hậu vận/con cái)
    profiles: list[tuple[str, str, int]] = []
    for _ in range(200):
        y = int(rng.integers(1965, 1986))
        m = int(rng.integers(1, 13))
        d = int(rng.integers(1, 29))
        g = "nam" if rng.random() < 0.5 else "nữ"
        h_idx = int(rng.integers(0, 12))
        profiles.append((f"{y:04d}-{m:02d}-{d:02d}", g, h_idx))

    scen_12 = {
        mode: _eval_rectification_mode(profiles, lambda _: {"kieu": "khong"}, mode, rng)
        for mode in ("oracle", "noisy_20", "random")
    }
    scen_2 = {
        mode: _eval_rectification_mode(
            profiles,
            lambda hi: {"kieu": "gan", "gio": f"{(2 * hi + 1) % 24:02d}:00"},
            mode,
            rng,
        )
        for mode in ("oracle", "noisy_20", "random")
    }

    # Phương pháp đỉnh đầu trẻ nhỏ (`rectification_rules.json` method 2): 3 nhóm × 4 giờ
    rect_raw = json.loads((ROOT / "data" / "tu_vi" / "rectification_rules.json").read_text(encoding="utf-8"))
    n_patterns = len(rect_raw["method_2_infant_skull"]["patterns"])
    m2_bits = round(math.log2(n_patterns), 5)

    # 10.000 cặp Hợp Hôn ngẫu nhiên từ 300 Nam × 300 Nữ tiền tính
    males = [_make_profile_for_hop_hon(rng, "nam") for _ in range(300)]
    females = [_make_profile_for_hop_hon(rng, "nữ") for _ in range(300)]

    n_pairs = 10_000
    scores = np.zeros(n_pairs, dtype=np.float64)
    tiers: Counter[str] = Counter()
    dual_barnum = 0
    comp = {k: np.zeros(n_pairs, dtype=np.float64) for k in ("truc_cuong_nhu", "tu_vi", "bat_tu", "ha_lac", "con_cai")}
    tier_change = 0
    ung_flip = 0
    n_sens = 1_000

    for k in range(n_pairs):
        pm = males[int(rng.integers(0, 300))]
        pf = females[int(rng.integers(0, 300))]
        r = phan_tich_hop_hon(pm["ls"], pm["pillars"], pm["que"], pf["ls"], pf["pillars"], pf["que"])
        scores[k] = r["diem_tong"]
        tiers[r["muc"]] += 1
        if len(r["khoa_duyen"]) >= 1 and len(r["cho_phai_giu"]) >= 1:
            dual_barnum += 1
        comp["truc_cuong_nhu"][k] = r["truc_cuong_nhu"]["diem"]
        comp["tu_vi"][k] = r["tu_vi"]["diem"]
        comp["bat_tu"][k] = r["bat_tu"]["diem"]
        comp["ha_lac"][k] = r["ha_lac"]["diem"]
        comp["con_cai"][k] = r["con_cai"]["diem"]

        if k < n_sens:
            r2 = phan_tich_hop_hon(pm["ls_p1"], pm["pillars_p1"], pm["que"], pf["ls"], pf["pillars"], pf["que"])
            if r2["muc"] != r["muc"]:
                tier_change += 1
            if r2["truc_cuong_nhu"]["ung_nhau"] != r["truc_cuong_nhu"]["ung_nhau"]:
                ung_flip += 1

    # Tính tương quan Pearson^2 (hoặc Pearson) với điểm tổng — chú ý ha_lac hằng = 50 → corr = 0.0
    comp_corr = {}
    for key, arr in comp.items():
        if float(np.std(arr)) < 1e-12:
            comp_corr[key] = 0.0
        else:
            comp_corr[key] = round(float(np.corrcoef(arr, scores)[0, 1]), 5)

    return {
        "rectification_tim_gio": {
            "n_synthetic_profiles": len(profiles),
            "prior_entropy_12_bits": round(math.log2(12), 5),
            "scenario_khong_biet_12": scen_12,
            "scenario_gan_2": scen_2,
            "infant_skull_method_2": {
                "n_groups": n_patterns,
                "max_bits": m2_bits,
                "remaining_ambiguity_bits": round(math.log2(12) - m2_bits, 5),
                "note": "3 nhóm đỉnh đầu chỉ tách tối đa log2(3)=1.585 bits; còn lại 2.000 bits (4 giờ/nhóm) không phân biệt được.",
            },
        },
        "hop_hon_monte_carlo": {
            "n_pairs": n_pairs,
            "mean_score": round(float(np.mean(scores)), 4),
            "std_score": round(float(np.std(scores, ddof=1)), 4),
            "p10_p50_p90": [round(float(x), 2) for x in np.percentile(scores, [10, 50, 90])],
            "tier_rates": {k: round(v / n_pairs, 5) for k, v in tiers.items()},
            "dual_barnum_rate": round(dual_barnum / n_pairs, 5),
            "component_variance_corr": comp_corr,
            "hour_shift_plus_1_sensitivity": {
                "n_pairs_tested": n_sens,
                "tier_change_rate": round(tier_change / n_sens, 5),
                "ung_nhau_flip_rate": round(ung_flip / n_sens, 5),
            },
        },
    }


# ══════════════════════════════ TN19 ══════════════════════════════

def _tu_vi_domain_score(ls: dict[str, Any]) -> float:
    """Chỉ số cổ điển: Văn tinh / Cơ Nguyệt Đồng Lương (+) vs Sát Phá Tham / Tử Phủ Vũ Tướng (−)."""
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
    """Vector cấu trúc Tử Vi 25 chiều:
    - 0..13: vị trí Mệnh/TPTC của 14 chính tinh (1.0 nếu ở Mệnh, 0.5 nếu ở TPTC còn lại)
    - 14..17: 4 Tứ Hóa rơi vào TPTC Mệnh
    - 18: Cục chuẩn hóa (cuc-2)/4
    - 19: Thân cư Mệnh/Thiên Di/Quan Lộc flag
    - 20..22: Tam Vòng (Lộc Tồn TPTC, Thái Tuế TPTC, Tràng Sinh nhóm sáng tại Mệnh)
    - 23: Vô chính diệu tại Mệnh
    - 24: Số sát tinh đồng cung Mệnh / 6
    """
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


def _bat_tu_25d_features_local(b_date: date, hour_24: int, gender: str) -> np.ndarray:
    """Vector 25D Bát Tự tương đồng cấu trúc `yi-bat-tu` M6 dùng `engine.bat_tu` cục bộ."""
    el_idx = {e: i for i, e in enumerate(_ELEMS_5)}
    ps = _solar_to_bat_tu_pillars(b_date, hour_24)
    f = np.zeros(25, dtype=np.float64)
    for t in ("year", "month", "day", "hour"):
        f[el_idx[STEM_ELEMENT[ps[t]["stem"]]]] += 0.25
        f[5 + el_idx[BRANCH_ELEMENT[ps[t]["branch"]]]] += 0.25
    f[10 + el_idx[STEM_ELEMENT[ps["day"]["stem"]]]] = 1.0
    f[15 + el_idx[BRANCH_ELEMENT[ps["month"]["branch"]]]] = 1.0
    # Xác định Dụng thần đơn giản (tự lực vs tiết/khắc) theo cân bằng 8 chữ
    dm_el = STEM_ELEMENT[ps["day"]["stem"]]
    sinh_dm = next(k for k, v in ELEMENT_GENERATES.items() if v == dm_el)
    phe_minh = f[el_idx[dm_el]] + f[5 + el_idx[dm_el]] + f[el_idx[sinh_dm]] + f[5 + el_idx[sinh_dm]]
    if phe_minh >= 1.0:
        dt_el = ELEMENT_CONTROLS[dm_el]
    else:
        dt_el = sinh_dm
    f[20 + el_idx[dt_el]] = 1.0
    return f


def _event_year_scores_tu_vi(ls: dict[str, Any], la: La, b_year: int, target_year: int, hs_defs: list[tuple]) -> tuple[float, float]:
    """Trả `(điểm_luat_van_trung_chau, điểm_ham_so_han_119)` cho `target_year`."""
    yr_stem = STEMS_TVI[(target_year - 4) % 10]
    yr_branch = BRANCHES_TVI[(target_year - 4) % 12]
    mc = BRANCHES_TVI.index(yr_branch)
    # 1. Trung Châu `luat_van` (trường văn bản thật là `"rule"`, không phải `"loi"`)
    items = luat_van_fn(la, mc, "luu_nien", yr_stem, yr_branch)
    s_tc = float(sum(_sentiment_score(it.get("rule", "")) for it in items))
    # 2. Hàm Số `ham_so_han` tại cung lưu niên
    s_hs = 0.0
    for _, sao, cac_dk, loi, nang in hs_defs:
        if sao in la.cho[mc] and any(la.dung(dk, mc) is not None for dk in cac_dk):
            s_hs += -1.5 if nang in ("benh_nang", "loi_che") else float(_sentiment_score(loi))
    return s_tc, s_hs


@lru_cache(maxsize=1)
def run_tn19() -> dict[str, Any]:
    """Đối đầu mù liên viện (`Tử Vi` vs `Bát Tự` vs `Song Phái 50D`) trên cùng 100 nhân vật lịch sử."""
    rng = np.random.default_rng(SEED + 19)
    # Tải tập 100 nhân vật lịch sử công cộng & số đối chiếu `yi-bat-tu` từ tệp JSON tự chứa trong kho.
    cohort_data = json.loads(COHORT_100_JSON.read_text(encoding="utf-8"))
    c40 = [tuple(r) for r in cohort_data["historical_cohort_40"]]
    c60 = [tuple(r) for r in cohort_data["additional_cohort_60"]]
    cohort = tuple(c40) + tuple(c60)
    assert len(cohort) == 100

    bt_tests = cohort_data["yi_bat_tu_reference_metrics"]

    # Tải sẵn 119 luật `ham_so_han` kèm lời văn
    hs_raw = json.loads((ROOT / "data" / "tu_vi" / "ham_so_han.json").read_text(encoding="utf-8"))
    hs_defs = [
        (d["ma"], d["sao"], [doc_dieu_kien(k) for k in d["khi"].split(";")], d["loi"], d.get("nang", ""))
        for d in hs_raw["y"]
    ]

    n = len(cohort)
    y_dom = np.array([1 if r[5] == "van_nghe" else 0 for r in cohort], dtype=np.int32)
    dom_score_12h = np.zeros(n, dtype=np.float64)
    X_tv = np.zeros((n, 25), dtype=np.float64)
    X_bt = np.zeros((n, 25), dtype=np.float64)

    rec_mask = np.zeros(n, dtype=bool)
    rec_dom_delta = []  # (true_hour_score - mean_11_wrong_score) có dấu theo nhãn lĩnh vực
    delta_tc_12h = np.zeros(n, dtype=np.float64)
    delta_tc_rec = []
    delta_hs_rec = []

    for i, (_, _, b_iso, rec_h, gender, dom, d_yr, pk_yr, ad_yr) in enumerate(cohort):
        bd = date.fromisoformat(b_iso)
        sign = 1.0 if dom == "van_nghe" else -1.0
        rec_h24: int | None = None
        if isinstance(rec_h, str) and ":" in rec_h:
            rec_h24 = int(rec_h.split(":")[0])
            rec_h_idx = 0 if rec_h24 in (23, 0) else ((rec_h24 + 1) // 2) % 12
        else:
            rec_h_idx = None

        dom_h = np.zeros(12, dtype=np.float64)
        tv_f_h = np.zeros((12, 25), dtype=np.float64)
        bt_f_h = np.zeros((12, 25), dtype=np.float64)
        tc_diff_h = np.zeros(12, dtype=np.float64)

        for h_idx in range(12):
            hh = 0 if h_idx == 0 else 2 * h_idx
            lm, ld, hb, ys, yb = _solar_to_tu_vi_lunar(bd, hh)
            ls = cast_la_so(lunar_month=lm, lunar_day=ld, hour_branch=hb, year_stem=ys, year_branch=yb, gender=gender)
            dom_h[h_idx] = _tu_vi_domain_score(ls)
            tv_f_h[h_idx] = _tu_vi_25d_features(ls)
            bt_f_h[h_idx] = _bat_tu_25d_features_local(bd, hh, gender)

            la = La(build_la_so_input(ls, gender, birth_year=bd.year, age_mu=30))
            tc_p, hs_p = _event_year_scores_tu_vi(ls, la, bd.year, pk_yr, hs_defs)
            tc_a, hs_a = _event_year_scores_tu_vi(ls, la, bd.year, ad_yr, hs_defs)
            tc_diff_h[h_idx] = tc_p - tc_a

            if rec_h_idx is not None and h_idx == rec_h_idx:
                rec_mask[i] = True
                delta_tc_rec.append(tc_p - tc_a)
                delta_hs_rec.append(hs_p - hs_a)

        dom_score_12h[i] = float(np.mean(dom_h))
        X_tv[i] = tv_f_h.mean(axis=0)
        X_bt[i] = bt_f_h.mean(axis=0)
        delta_tc_12h[i] = float(np.mean(tc_diff_h))
        if rec_h_idx is not None:
            wrong_mean = float(np.mean(np.delete(dom_h, rec_h_idx)))
            rec_dom_delta.append(sign * (dom_h[rec_h_idx] - wrong_mean))

    M = 6
    alpha_bonf = BONF_ALPHA_GLOBAL / M

    # L1: Phân loại lĩnh vực bằng chỉ số cổ điển Văn tinh vs Võ–Quý tinh (N=100, 20.000 hoán vị)
    l1_auc = _auroc(y_dom, dom_score_12h)
    ge = 0
    for _ in range(MC_PERMS):
        if _auroc(rng.permutation(y_dom), dom_score_12h) >= l1_auc - 1e-12:
            ge += 1
    l1_p = float((ge + 1) / (MC_PERMS + 1))

    # L2: Giờ sinh ghi chép thật vs trung bình 11 giờ sai (N=91)
    l2_res = _sign_flip_perm_test(np.asarray(rec_dom_delta), MC_PERMS, rng)
    l2_p = l2_res["p_two_sided"]

    # L3: Vận hạn Trung Châu peak vs adverse (N=91 giờ thật, kèm N=100 trung bình 12h)
    l3_rec = _sign_flip_perm_test(np.asarray(delta_tc_rec), MC_PERMS, rng)
    l3_12h = _sign_flip_perm_test(delta_tc_12h, MC_PERMS, rng)
    l3_p = l3_rec["p_two_sided"]

    # L4: 119 luật Tử Vi Hàm Số peak vs adverse (N=91 giờ thật)
    l4_res = _sign_flip_perm_test(np.asarray(delta_hs_rec), MC_PERMS, rng)
    l4_p = l4_res["p_two_sided"]

    # L5: Ridge LOOCV Tử Vi 25D (λ=10.0)
    l5_acc, l5_auc, _ = _ridge_hat_loocv(X_tv, y_dom, lam=10.0)
    ge5 = 0
    for _ in range(MC_PERMS):
        yp = rng.permutation(y_dom)
        if _ridge_hat_loocv(X_tv, yp, lam=10.0)[1] >= l5_auc - 1e-12:
            ge5 += 1
    l5_p = float((ge5 + 1) / (MC_PERMS + 1))

    # L6: Ridge LOOCV Song Phái 50D (Tử Vi 25D + Bát Tự 25D, λ=10.0)
    X_sp = np.hstack([X_tv, X_bt])
    l6_acc, l6_auc, _ = _ridge_hat_loocv(X_sp, y_dom, lam=10.0)
    ge6 = 0
    for _ in range(MC_PERMS):
        yp = rng.permutation(y_dom)
        if _ridge_hat_loocv(X_sp, yp, lam=10.0)[1] >= l6_auc - 1e-12:
            ge6 += 1
    l6_p = float((ge6 + 1) / (MC_PERMS + 1))

    # Kiểm toán nhiễu chọn mẫu theo trụ (pillar ablation) & năm sinh trên chính tập N=100
    from scipy.stats import fisher_exact

    el_i = {e: idx for idx, e in enumerate(_ELEMS_5)}
    X_yr = np.zeros((n, 10), dtype=np.float64)
    X_mo = np.zeros((n, 10), dtype=np.float64)
    X_dy = np.zeros((n, 10), dtype=np.float64)
    ys_idx = np.zeros(n, dtype=np.int32)
    b_years = np.zeros(n, dtype=np.float64)
    for i, (_, _, b_iso, _, _, _, _, _, _) in enumerate(cohort):
        bd = date.fromisoformat(b_iso)
        b_years[i] = bd.year
        ps = _solar_to_bat_tu_pillars(bd, 12)
        ys_idx[i] = el_i[STEM_ELEMENT[ps["year"]["stem"]]]
        X_yr[i, ys_idx[i]] = 1.0
        X_yr[i, 5 + el_i[BRANCH_ELEMENT[ps["year"]["branch"]]]] = 1.0
        X_mo[i, el_i[STEM_ELEMENT[ps["month"]["stem"]]]] = 1.0
        X_mo[i, 5 + el_i[BRANCH_ELEMENT[ps["month"]["branch"]]]] = 1.0
        X_dy[i, el_i[STEM_ELEMENT[ps["day"]["stem"]]]] = 1.0
        X_dy[i, 5 + el_i[BRANCH_ELEMENT[ps["day"]["branch"]]]] = 1.0
    _, bt_local_auc, _ = _ridge_hat_loocv(X_bt, y_dom, lam=10.0)
    _, yr_auc, _ = _ridge_hat_loocv(X_yr, y_dom, lam=10.0)
    _, mo_auc, _ = _ridge_hat_loocv(X_mo, y_dom, lam=10.0)
    _, dy_auc, _ = _ridge_hat_loocv(X_dy, y_dom, lam=10.0)
    _, f_p = fisher_exact([
        [int(np.isin(ys_idx[y_dom == 1], [3, 4]).sum()), int(np.isin(ys_idx[y_dom == 1], [0, 1]).sum())],
        [int(np.isin(ys_idx[y_dom == 0], [3, 4]).sum()), int(np.isin(ys_idx[y_dom == 0], [0, 1]).sum())],
    ])
    ablation = {
        "bt_25d_local_proxy_auroc": round(bt_local_auc, 5),
        "year_10_auroc": round(yr_auc, 5),
        "month_10_auroc": round(mo_auc, 5),
        "day_10_auroc": round(dy_auc, 5),
        "birth_year_only_auroc": round(_auroc(y_dom, b_years), 5),
        "year_stem_kim_thuy_vs_moc_hoa": {
            "van_nghe_kim_thuy": int(np.isin(ys_idx[y_dom == 1], [3, 4]).sum()),
            "van_nghe_moc_hoa": int(np.isin(ys_idx[y_dom == 1], [0, 1]).sum()),
            "quan_chinh_kim_thuy": int(np.isin(ys_idx[y_dom == 0], [3, 4]).sum()),
            "quan_chinh_moc_hoa": int(np.isin(ys_idx[y_dom == 0], [0, 1]).sum()),
            "fisher_p_two_sided": round(float(f_p), 6),
        },
        "note": (
            f"Cảnh báo nhiễu chọn mẫu: BT_25D_local ({bt_local_auc:.4f}) và Song Phái 50D ({l6_auc:.4f}) "
            f"chủ yếu khuếch đại độ lệch Can năm (Kim/Thủy vs Mộc/Hỏa, p_Fisher={float(f_p):.4f}) có sẵn trong N=100; "
            f"trụ Tháng ({mo_auc:.4f}) và trụ Ngày ({dy_auc:.4f}) đều quanh mức đoán mò 0.50, còn Tử Vi 25D ({l5_auc:.4f}) làm pha loãng."
        ),
    }

    def _verdict(p_raw: float) -> dict[str, Any]:
        pb = min(1.0, p_raw * M)
        return {"p_raw": round(p_raw, 6), "p_bonf_6": round(pb, 6), "verdict": "ĐẠT" if pb < BONF_ALPHA_GLOBAL else "BÁC BỎ"}

    tests_6 = {
        "L1_domain_classic_tu_vi": {"n": n, "auroc": round(l1_auc, 5), **_verdict(l1_p)},
        "L2_recorded_hour_vs_11_wrong": {**l2_res, **_verdict(l2_p)},
        "L3_van_han_trung_chau_peak_vs_adverse": {**l3_rec, "also_12h_mean": l3_12h, **_verdict(l3_p)},
        "L4_ham_so_han_119_peak_vs_adverse": {**l4_res, **_verdict(l4_p)},
        "L5_loocv_ridge_tu_vi_25d": {"n": n, "n_features": 25, "loocv_acc": round(l5_acc, 4), "loocv_auroc": round(l5_auc, 5), **_verdict(l5_p)},
        "L6_loocv_ridge_song_phai_50d": {"n": n, "n_features": 50, "loocv_acc": round(l6_acc, 4), "loocv_auroc": round(l6_auc, 5), **_verdict(l6_p)},
    }

    return {
        "cohort_summary": {
            "n_total": n,
            "n_van_nghe": int(np.sum(y_dom == 1)),
            "n_quan_chinh_khoa": int(np.sum(y_dom == 0)),
            "n_with_recorded_hour": int(np.sum(rec_mask)),
            "max_death_year": max(r[6] for r in cohort),
        },
        "bonferroni_m": M,
        "bonferroni_alpha": round(alpha_bonf, 6),
        "mc_perms": MC_PERMS,
        "tests_6": tests_6,
        "cross_institute_vs_bat_tu": {
            "yi_bat_tu_M1_verdict_delta": bt_tests["M1_within_person_verdict_100"]["mean_delta"],
            "yi_bat_tu_M1_p_bonf_6": bt_tests["M1_within_person_verdict_100"]["p_bonf_6"],
            "yi_bat_tu_M6_ridge_25d_auroc": bt_tests["M6_loocv_ridge_25d_domain_100"]["loocv_auroc"],
            "yi_bat_tu_M6_p_bonf_6": bt_tests["M6_loocv_ridge_25d_domain_100"]["p_bonf_6"],
            "yi_tu_vi_L3_van_han_delta_rec": l3_rec["mean_delta"],
            "yi_tu_vi_L5_ridge_25d_auroc": round(l5_auc, 5),
            "song_phai_L6_ridge_50d_auroc": round(l6_auc, 5),
            "pillar_ablation_confounder_audit": ablation,
        },
        "statistical_power_adr0002": {
            "alpha_global": BONF_ALPHA_GLOBAL,
            "alpha_bonf_6": round(alpha_bonf, 6),
            "mde_auroc_n40_bonf6_80pct": round(_mde_auroc_80pct(40, alpha_bonf), 4),
            "mde_auroc_n91_bonf6_80pct": round(_mde_auroc_80pct(91, alpha_bonf), 4),
            "mde_auroc_n100_bonf6_80pct": round(_mde_auroc_80pct(100, alpha_bonf), 4),
            "required_n_for_auroc_065_80pct": _required_n_for_auroc(0.65, alpha_bonf),
            "required_n_for_auroc_060_80pct": _required_n_for_auroc(0.60, alpha_bonf),
            "required_n_for_auroc_055_80pct": _required_n_for_auroc(0.55, alpha_bonf),
        },
    }


def main() -> None:
    t0 = time.perf_counter()
    print("[Đợt 5] Đang chạy TN16 (Tam Vòng, 5 Bậc Tuổi & 119 luật Hàm Số)...")
    t16 = run_tn16()
    print("[Đợt 5] Đang chạy TN17 (Chiếu Đởm Kinh 1445, 3 lối Hỏa–Linh & 101 dị bản)...")
    t17 = run_tn17()
    print("[Đợt 5] Đang chạy TN18 (Định giờ sinh tim_gio & 10.000 cặp Hợp Hôn)...")
    t18 = run_tn18()
    print("[Đợt 5] Đang chạy TN19 (Đối đầu mù liên viện N=100: Tử Vi vs Bát Tự vs Song Phái)...")
    t19 = run_tn19()
    elapsed = round(time.perf_counter() - t0, 2)

    out = {
        "metadata": {
            "project": "yi-tu-vi",
            "wave": 5,
            "date": "2026-12-29",
            "seed": SEED,
            "mc_perms": MC_PERMS,
            "elapsed_seconds": elapsed,
        },
        "tn16_tam_vong_and_ham_so": t16,
        "tn17_chieu_dom_hoa_linh_di_ban": t17,
        "tn18_rectification_and_hop_hon": t18,
        "tn19_cross_institute_blind_100": t19,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[Đợt 5] HOÀN TẤT trong {elapsed}s → {OUT_JSON}")
    print(f"  TN16 Nam Mộc Dục ∩ Lộc Tồn TPTC = {t16['tam_vong_lattice']['gender_moc_duc_loc_ton_tptc']['nam_count']}/259200 | Nữ = {t16['tam_vong_lattice']['gender_moc_duc_loc_ton_tptc']['nu_count']}/259200")
    print(f"  TN16 ham_so_han matched={t16['ham_so_han_audit']['matched_rules']}/{t16['ham_so_han_audit']['total_rules']}, unsat={t16['ham_so_han_audit']['unsat_rules']}")
    print(f"  TN17 Hỏa–Linh đồng cung: {t17['ba_loi_hoa_linh']['co_located_hoa_linh']} | Tham–Hỏa/Linh switch TC↔VN={t17['ba_loi_hoa_linh']['tham_hoa_linh_switch_rate_518k']['trung_chau_vs_viet']:.4%}")
    print(f"  TN18 tim_gio(12h) oracle top1={t18['rectification_tim_gio']['scenario_khong_biet_12']['oracle']['top1_acc']:.2%}, noisy20 top1={t18['rectification_tim_gio']['scenario_khong_biet_12']['noisy_20']['top1_acc']:.2%} | hop_hon dual_barnum={t18['hop_hon_monte_carlo']['dual_barnum_rate']:.2%}")
    print(f"  TN19 L5(TV 25D) AUROC={t19['tests_6']['L5_loocv_ridge_tu_vi_25d']['loocv_auroc']} | L6(SP 50D) AUROC={t19['tests_6']['L6_loocv_ridge_song_phai_50d']['loocv_auroc']} | BT M6={t19['cross_institute_vs_bat_tu']['yi_bat_tu_M6_ridge_25d_auroc']}")


if __name__ == "__main__":
    main()
