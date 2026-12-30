# -*- coding: utf-8 -*-
"""Kiểm chứng thực chứng Đợt 7 (TN23–TN25): Song Lá Giờ Dạ Tý, Định Giờ Sinh & Khung SPRT Ẩn Danh.

Tái lập 100% (`seed=20261230`, `0-LLM`, `Zero-PII`):
- TN23: Quét trọn 365 ngày dương lịch 2023 (âm lịch Quý Mão nhuận tháng 2) × 2 giới = 730 cặp
        Song Lá Giờ Dạ Tý (23:30) qua `dung_song_la_da_ty` và mô phỏng Monte Carlo 6.000 lượt
        qua `cham_diem_hieu_chuan` (điều kiện: các ca đủ 3 câu phân biệt).
- TN24: Kiểm định mù `engine/gio_sinh/tim_gio.py` trên 120 cấu hình tổng hợp (1965–1995, Bắc/Nam)
        × 4 chế độ phản hồi (oracle, nhiễu 20%, bỏ qua 40%, biên hẹp kề giờ 2–3 khe kèm nhiễu 15%)
        + đo ECE / Brier / Entropy & kiểm toán chỉ-đọc `convergence_journal` cục bộ (`Wilson 95%`,
        fail-closed khi N < 30; lưu ý DB sản xuất nằm ở Postgres RLS).
- TN25: Bảng cỡ mẫu tối thiểu `N_min` (xấp xỉ chuẩn hai phía, Bonferroni 6 miền `alpha = 0.05/6`,
        power 0.80 & 0.90) và biên dừng sớm tuần tự Wald `SPRT` để chỉ công bố thống kê khi đủ ý nghĩa.

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_7.py
"""
from __future__ import annotations

import json
import math
import random
import sqlite3
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from engine.gio_sinh import tim_gio
from engine.tu_vi.song_la_gio_ty import (
    QUY_UOC_A,
    QUY_UOC_B,
    cham_diem_hieu_chuan,
    dung_song_la_da_ty,
)

SEED = 20261230
REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = REPO_ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-7.json"
CHI_LIST = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")


def wilson_95_fail_closed(hits: int, n: int, *, min_n: int = 30) -> dict[str, Any]:
    """Khoảng tin cậy Wilson 95%, tự động khóa (`fail-closed`) khi `n < min_n`."""
    if n < min_n:
        return {
            "ok": False,
            "error": "SAMPLE_SIZE_TOO_SMALL",
            "hits": hits,
            "n": n,
            "min_n": min_n,
        }
    p = hits / n
    z = 1.959963984540054
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    margin = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    return {
        "ok": True,
        "hits": hits,
        "n": n,
        "rate_pct": round(p * 100.0, 2),
        "ci95_low_pct": round(max(0.0, center - margin) * 100.0, 2),
        "ci95_high_pct": round(min(1.0, center + margin) * 100.0, 2),
    }


def _shannon_entropy_bits(probs: list[float]) -> float:
    return -sum(p * math.log2(p) for p in probs if p > 0.0)


def _compute_ece(confidences: list[float], corrects: list[int], n_bins: int = 10) -> float:
    if not confidences:
        return 0.0
    n = len(confidences)
    ece = 0.0
    for b in range(n_bins):
        lo = b / n_bins
        hi = (b + 1) / n_bins
        idxs = [i for i, c in enumerate(confidences) if (lo <= c < hi) or (b == n_bins - 1 and c == hi)]
        if not idxs:
            continue
        avg_c = sum(confidences[i] for i in idxs) / len(idxs)
        avg_acc = sum(corrects[i] for i in idxs) / len(idxs)
        ece += (len(idxs) / n) * abs(avg_acc - avg_c)
    return round(ece, 4)


def run_tn23_song_la_da_ty(*, year: int = 2023, n_mc_trials: int = 6000) -> dict[str, Any]:
    """Quét trọn 365 × 2 = 730 cặp Song Lá Giờ Dạ Tý (23:30) + Monte Carlo 6.000 lượt."""
    start = date(year, 1, 1)
    n_days = 366 if (date(year + 1, 1, 1) - start).days == 366 else 365

    total_cases = 0
    khong_can_phan_biet = 0
    cuc_khac = 0
    menh_khac = 0
    than_khac = 0
    can_nam_khac = 0
    chinh_tinh_lech_hist: Counter[int] = Counter()
    distinguishable_q_hist: Counter[int] = Counter()
    special_dates: dict[str, list[str]] = {
        "doi_nam_giao_thua": [],
        "lech_0_sao_nhung_lech_menh_than": [],
        "chi_2_cau_phan_biet": [],
    }

    for offset in range(n_days):
        d = start + timedelta(days=offset)
        dt_str = f"{d.isoformat()}T23:30:00"
        for gender in ("nam", "nữ"):
            total_cases += 1
            res = dung_song_la_da_ty(
                birth_datetime_local=dt_str,
                gender=gender,
                timezone="Asia/Ho_Chi_Minh",
            )
            ss = res["so_sanh"]
            if res["khong_can_phan_biet"]:
                khong_can_phan_biet += 1
            if ss["cuc_khac_nhau"]:
                cuc_khac += 1
            if ss["menh_khac_nhau"]:
                menh_khac += 1
            if ss["than_khac_nhau"]:
                than_khac += 1
            # Đếm đổi năm âm lịch (Giao thừa Tết) qua chuỗi ngày âm
            na = res["la_a"]["ngay_am"].split("năm ")[-1]
            nb = res["la_b"]["ngay_am"].split("năm ")[-1]
            if na != nb:
                can_nam_khac += 1
                special_dates["doi_nam_giao_thua"].append(f"{d.isoformat()}:{gender}")
            n_lech = len(ss["chinh_tinh_lech"])
            chinh_tinh_lech_hist[n_lech] += 1
            if n_lech == 0 and not res["khong_can_phan_biet"]:
                special_dates["lech_0_sao_nhung_lech_menh_than"].append(f"{d.isoformat()}:{gender}")
            n_q_diff = sum(1 for q in res["cau_hoi_hieu_chuan"] if q.get("goi_y_a") != q.get("goi_y_b"))
            distinguishable_q_hist[n_q_diff] += 1
            if n_q_diff == 2:
                special_dates["chi_2_cau_phan_biet"].append(f"{d.isoformat()}:{gender}")

    rng = random.Random(SEED + 23)
    p_unknown = 0.20
    mc_results: list[dict[str, Any]] = []
    for p_err in (0.05, 0.15, 0.25, 0.35):
        right = 0
        wrong = 0
        tie = 0
        for _ in range(n_mc_trials):
            answers: list[str] = []
            for _q in range(3):
                u = rng.random()
                if u < p_unknown:
                    answers.append("khong_ro")
                elif u < p_unknown + (1.0 - p_unknown) * p_err:
                    answers.append("B")
                else:
                    answers.append("A")
            sc = cham_diem_hieu_chuan(answers)
            if sc["khuyen_nghi"] == QUY_UOC_A:
                right += 1
            elif sc["khuyen_nghi"] == QUY_UOC_B:
                wrong += 1
            else:
                tie += 1
        mc_results.append(
            {
                "p_err": p_err,
                "p_unknown": p_unknown,
                "n_trials": n_mc_trials,
                "correct_pct": round(100.0 * right / n_mc_trials, 2),
                "wrong_pct": round(100.0 * wrong / n_mc_trials, 2),
                "tie_insufficient_pct": round(100.0 * tie / n_mc_trials, 2),
            }
        )

    return {
        "year_scanned": year,
        "total_cases": total_cases,
        "khong_can_phan_biet_count": khong_can_phan_biet,
        "khong_can_phan_biet_pct": round(100.0 * khong_can_phan_biet / total_cases, 2),
        "cuc_khac_count": cuc_khac,
        "cuc_khac_pct": round(100.0 * cuc_khac / total_cases, 2),
        "menh_khac_count": menh_khac,
        "than_khac_count": than_khac,
        "doi_nam_giao_thua_count": can_nam_khac,
        "chinh_tinh_lech_hist": {str(k): v for k, v in sorted(chinh_tinh_lech_hist.items())},
        "distinguishable_questions_hist": {str(k): v for k, v in sorted(distinguishable_q_hist.items())},
        "special_cases_breakdown": special_dates,
        "mc_assumption_vi": "Áp dụng cho nhóm ca đủ 3 câu phân biệt (600/730 ca).",
        "monte_carlo_cham_diem": mc_results,
    }


def _audit_local_convergence_journal_zero_pii() -> dict[str, Any]:
    """Kiểm toán chỉ-đọc `convergence_journal` (Zero-PII: chỉ SELECT COUNT(*) theo nhóm)."""
    db_path = REPO_ROOT / "data" / "yi_chronos.sqlite3"
    if not db_path.exists():
        return {
            "db_present": False,
            "table_present": False,
            "scope_note_vi": "Kiểm toán SQLite cục bộ; bảng sản xuất thực tế chạy trên Postgres RLS (db/postgres/schema.sql).",
            "total_rows": 0,
            "resolved_total": 0,
            "pending_dang_theo_doi": 0,
            "wilson_95": wilson_95_fail_closed(0, 0),
        }
    uri = f"file:{db_path}?mode=ro"
    try:
        conn = sqlite3.connect(uri, uri=True)
    except sqlite3.Error as exc:
        return {"db_present": True, "table_present": False, "error": type(exc).__name__, "total_rows": 0}
    try:
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='convergence_journal'"
        ).fetchone()
        if not row:
            return {
                "db_present": True,
                "table_present": False,
                "total_rows": 0,
                "wilson_95": wilson_95_fail_closed(0, 0),
            }
        # CHỈ truy vấn tổng hợp ẩn danh — tuyệt đối không đọc user_id / person_key / note.
        # Lọc riêng các ca đã có kết quả ('dung', 'chua_khop'), tách riêng 'dang_theo_doi'.
        groups = conn.execute(
            "SELECT outcome, zi_convention, COUNT(*) FROM convergence_journal GROUP BY outcome, zi_convention"
        ).fetchall()
        hits = sum(int(g[2]) for g in groups if str(g[0]) == "dung")
        misses = sum(int(g[2]) for g in groups if str(g[0]) == "chua_khop")
        pending = sum(int(g[2]) for g in groups if str(g[0]) == "dang_theo_doi")
        resolved_total = hits + misses
        return {
            "db_present": True,
            "table_present": True,
            "scope_note_vi": "Kiểm toán SQLite cục bộ; bảng sản xuất thực tế chạy trên Postgres RLS (db/postgres/schema.sql).",
            "total_rows": resolved_total + pending,
            "resolved_total": resolved_total,
            "pending_dang_theo_doi": pending,
            "by_outcome_zi": [{"outcome": str(g[0]), "zi_convention": str(g[1]), "count": int(g[2])} for g in groups],
            "wilson_95": wilson_95_fail_closed(hits, resolved_total),
        }
    finally:
        conn.close()


def _slot_label_hhmm(chi_idx: int) -> str:
    """Giờ đại diện theo Địa Chi (`Tý` -> `00:30`, `Sửu` -> `02:00`, ..., `Hợi` -> `22:00`)."""
    if chi_idx == 0:
        return "00:30"
    return f"{2 * chi_idx:02d}:00"


def _oracle_answer(dh: dict[str, Any], uv_true: dict[str, Any], gioi: str, ch: dict[str, Any]) -> str | None:
    """Tìm đáp án đúng nhất với lá thật theo đúng hàm chấm `dh['cham']`."""
    choices = [opt["gia_tri"] for opt in ch["lua_chon"] if opt["gia_tri"] != "khong_ro"]
    scored = [(dh["cham"](uv_true, gioi, val), val) for val in choices]
    valid = [(sc, val) for sc, val in scored if sc is not None]
    positives = [val for sc, val in valid if sc > 0]
    if positives:
        return positives[0]
    zeros = [val for sc, val in valid if sc == 0]
    if zeros:
        return zeros[0]
    return None


def run_tn24_tim_gio_blind_eval(*, n_configs: int = 120) -> dict[str, Any]:
    """Kiểm định mù `tim_gio.tim()` trên 120 cấu hình tổng hợp × 4 chế độ phản hồi khách hàng."""
    rng = random.Random(SEED + 24)
    configs: list[tuple[str, str, str, int]] = []
    for _ in range(n_configs):
        yr = rng.randint(1965, 1995)
        mo = rng.randint(1, 12)
        dy = rng.randint(1, 28)
        gender = rng.choice(["nam", "nữ"])
        mien = rng.choice(["bac", "nam"])
        chi_idx = rng.randint(0, 11)
        configs.append((f"{yr:04d}-{mo:02d}-{dy:02d}", gender, mien, chi_idx))

    modes = ("oracle_clean", "noisy_20pct", "abstaining_40pct", "adjacent_boundary")
    summary: dict[str, Any] = {}

    for mode in modes:
        top1 = 0
        top2 = 0
        top3 = 0
        confs: list[float] = []
        corrects: list[int] = []
        brier_terms: list[float] = []
        entropies: list[float] = []
        muc_counts: Counter[str] = Counter()
        evaluated = 0

        for ngay, gender, mien, chi_idx in configs:
            biet_full = {"kieu": "khong"}
            _, uvs_all, _, _ = tim_gio._chuan_bi(ngay, gender, mien, biet_full)
            true_chi = CHI_LIST[chi_idx]
            uv_target_list = [u for u in uvs_all if u["gio"] == true_chi]
            if not uv_target_list:
                continue
            uv_true = uv_target_list[0]
            true_ma = uv_true["ma"]

            if mode == "adjacent_boundary":
                biet = {"kieu": "gan", "gio": _slot_label_hhmm(chi_idx)}
            else:
                biet = {"kieu": "khong"}

            _, uvs, dhs, chs = tim_gio._chuan_bi(ngay, gender, mien, biet)
            if len(uvs) < 2:
                continue
            uv_match = [u for u in uvs if u["ma"] == true_ma or u["gio"] == true_chi]
            if not uv_match:
                continue
            true_local_ma = uv_match[0]["ma"]
            dh_by_ma = {d["ma"]: d for d in dhs}

            tra_loi: dict[str, str] = {}
            for ch in chs:
                dh = dh_by_ma.get(ch["ma"])
                if not dh:
                    continue
                if mode == "abstaining_40pct" and rng.random() < 0.40:
                    continue
                best = _oracle_answer(dh, uv_match[0], gender, ch)
                if best is None:
                    continue
                p_flip = 0.20 if mode == "noisy_20pct" else (0.15 if mode == "adjacent_boundary" else 0.0)
                if p_flip > 0.0 and rng.random() < p_flip:
                    wrongs = [opt["gia_tri"] for opt in ch["lua_chon"] if opt["gia_tri"] not in (best, "khong_ro")]
                    tra_loi[ch["ma"]] = rng.choice(wrongs) if wrongs else best
                else:
                    tra_loi[ch["ma"]] = best

            out = tim_gio.tim(ngay=ngay, gioi=gender, mien=mien, biet=biet, tra_loi=tra_loi)
            kq = out["ket_qua"]
            if not kq:
                continue
            evaluated += 1
            muc_counts[kq["muc"]] += 1
            ranked = kq["xep_hang"]
            ranked_mas = [r["ma"] for r in ranked]
            probs = [float(r["phan"]) for r in ranked]
            entropies.append(_shannon_entropy_bits(probs))

            is_top1 = 1 if ranked_mas[0] == true_local_ma else 0
            top1 += is_top1
            top2 += 1 if true_local_ma in ranked_mas[:2] else 0
            top3 += 1 if true_local_ma in ranked_mas[:3] else 0

            confs.append(float(ranked[0]["phan"]))
            corrects.append(is_top1)
            brier_terms.append(sum(((1.0 if r["ma"] == true_local_ma else 0.0) - float(r["phan"])) ** 2 for r in ranked))

        summary[mode] = {
            "evaluated": evaluated,
            "top1_recall_pct": round(100.0 * top1 / max(evaluated, 1), 2),
            "top2_recall_pct": round(100.0 * top2 / max(evaluated, 1), 2),
            "top3_recall_pct": round(100.0 * top3 / max(evaluated, 1), 2),
            "ece": _compute_ece(confs, corrects),
            "brier_score": round(sum(brier_terms) / max(evaluated, 1), 4),
            "mean_entropy_bits": round(sum(entropies) / max(evaluated, 1), 4),
            "muc_distribution": dict(muc_counts),
        }

    return {
        "n_configs_requested": n_configs,
        "modes": summary,
        "convergence_journal_audit": _audit_local_convergence_journal_zero_pii(),
    }


def _binom_two_sided_pvalue(k: int, n: int, p0: float = 0.5) -> float:
    """Tính chính xác p-value hai phía cho phân phối nhị thức B(n, p0) quanh p0=0.5."""
    log_half = -n * math.log(2.0)
    log_fac_n = math.lgamma(n + 1)

    def pmf(x: int) -> float:
        return math.exp(log_fac_n - math.lgamma(x + 1) - math.lgamma(n - x + 1) + log_half)

    p_obs = pmf(k)
    return min(1.0, sum(pmf(x) for x in range(n + 1) if pmf(x) <= p_obs * (1.0 + 1e-12)))


def _normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _power_two_sided_normal_approx(n: int, p0: float, p1: float, alpha: float) -> float:
    # Two-sided z_crit = Phi^-1(1 - alpha/2) via binary search (0 external deps)
    target = 1.0 - alpha / 2.0
    lo, hi = 0.0, 6.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if _normal_cdf(mid) < target:
            lo = mid
        else:
            hi = mid
    z_crit = 0.5 * (lo + hi)
    se0 = math.sqrt(p0 * (1.0 - p0) / n)
    se1 = math.sqrt(p1 * (1.0 - p1) / n)
    upper_crit = p0 + z_crit * se0
    lower_crit = p0 - z_crit * se0
    return (1.0 - _normal_cdf((upper_crit - p1) / se1)) + _normal_cdf((lower_crit - p1) / se1)


def run_tn25_power_and_sprt() -> dict[str, Any]:
    """Bảng cỡ mẫu tối thiểu `N_min` (Bonferroni 6 miền) & biên dừng sớm Wald `SPRT`."""
    n_domains = 6
    alpha_raw = 0.05
    alpha_bonf = alpha_raw / n_domains
    p0 = 0.50

    n_min_table: list[dict[str, Any]] = []
    for delta in (0.10, 0.15, 0.20, 0.25):
        p1 = p0 + delta
        row: dict[str, Any] = {"delta_above_chance": delta, "p1_target": round(p1, 2)}
        for power_target, key in ((0.80, "n_min_power_80"), (0.90, "n_min_power_90")):
            n_val = 30
            while n_val <= 2000:
                if _power_two_sided_normal_approx(n_val, p0, p1, alpha_bonf) >= power_target:
                    break
                n_val += 1
            row[key] = n_val
        n_min_table.append(row)

    # Wald SPRT thresholds for H0: p=0.50 vs H1: p=0.65 (alpha=alpha_bonf, beta=0.10 -> power=0.90)
    beta = 0.10
    p1_sprt = 0.65
    a_upper = round(math.log((1.0 - beta) / alpha_bonf), 4)
    b_lower = round(math.log(beta / (1.0 - alpha_bonf)), 4)
    llr_hit_exact = math.log(p1_sprt / p0)
    llr_miss_exact = math.log((1.0 - p1_sprt) / (1.0 - p0))
    llr_hit = round(llr_hit_exact, 4)
    llr_miss = round(llr_miss_exact, 4)
    llr_k26_n35 = round(26 * llr_hit_exact + 9 * llr_miss_exact, 4)

    return {
        "n_domains": n_domains,
        "alpha_raw": alpha_raw,
        "alpha_bonferroni": round(alpha_bonf, 6),
        "baseline_p0": p0,
        "n_min_table": n_min_table,
        "sprt_wald": {
            "h0_p": p0,
            "h1_p": p1_sprt,
            "alpha": round(alpha_bonf, 6),
            "beta": beta,
            "upper_reject_h0_llr": a_upper,
            "lower_accept_h0_llr": b_lower,
            "llr_per_dung": llr_hit,
            "llr_per_chua_khop": llr_miss,
            "sprt_llr_at_k26_n35": llr_k26_n35,
        },
        "fixed_sample_check": {
            "method": "exact_two_sided_binomial_vs_0.5",
            "k": 26,
            "n": 35,
            "p_value": round(_binom_two_sided_pvalue(26, 35, 0.5), 6),
            "note_vi": "Mẫu cố định k=26/n=35 vượt ngưỡng Bonferroni 0,008333 (p=0,005988), trong khi LLR tuần tự SPRT mới đạt +3,6114 < +4,6821.",
        },
        "n_min_method_vi": "Xấp xỉ chuẩn hai phía (không hiệu chỉnh liên tục); thấp hơn nhị thức chính xác khoảng 1–5 mẫu.",
        "ui_publish_rule_vi": (
            "Chỉ công bố tỷ lệ thực nghiệm trên giao diện khi N >= 30 cho từng nhóm (chốt Wilson 95%), "
            "và chỉ gắn nhãn 'vượt nền ngẫu nhiên có ý nghĩa' khi vượt biên Bonferroni 6 miền "
            "(alpha = 0,008333) hoặc biên dừng sớm SPRT."
        ),
    }


def main() -> None:
    payload = {
        "wave": "dot-7",
        "experiments": ["TN23", "TN24", "TN25"],
        "seed": SEED,
        "zero_pii": True,
        "zero_llm": True,
        "tn23_song_la_da_ty": run_tn23_song_la_da_ty(year=2023, n_mc_trials=6000),
        "tn24_tim_gio_blind_eval": run_tn24_tim_gio_blind_eval(n_configs=120),
        "tn25_power_and_sprt": run_tn25_power_and_sprt(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    t23 = payload["tn23_song_la_da_ty"]
    print(
        f"TN23: n={t23['total_cases']}, khong_can_phan_biet={t23['khong_can_phan_biet_count']} ({t23['khong_can_phan_biet_pct']}%), "
        f"cuc_khac={t23['cuc_khac_count']} ({t23['cuc_khac_pct']}%), doi_nam={t23['doi_nam_giao_thua_count']}"
    )
    for row in t23["monte_carlo_cham_diem"]:
        print(f"  MC p_err={row['p_err']}: dung={row['correct_pct']}%, nham={row['wrong_pct']}%, hoa={row['tie_insufficient_pct']}%")
    t24 = payload["tn24_tim_gio_blind_eval"]
    for mode, m in t24["modes"].items():
        print(
            f"TN24 [{mode}]: n={m['evaluated']} top1={m['top1_recall_pct']}% top2={m['top2_recall_pct']}% "
            f"top3={m['top3_recall_pct']}% ECE={m['ece']} Brier={m['brier_score']} H={m['mean_entropy_bits']}"
        )
    print(f"TN24 journal: {t24['convergence_journal_audit']}")
    t25 = payload["tn25_power_and_sprt"]
    print(f"TN25 alpha_bonf={t25['alpha_bonferroni']} SPRT=[{t25['sprt_wald']['lower_accept_h0_llr']}, {t25['sprt_wald']['upper_reject_h0_llr']}]")
    for r in t25["n_min_table"]:
        print(f"  delta=+{r['delta_above_chance']:.2f}: N80={r['n_min_power_80']}, N90={r['n_min_power_90']}")


if __name__ == "__main__":
    main()
