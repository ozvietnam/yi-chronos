#!/usr/bin/env python3
"""Đợt 5 — Viện Bát Tự Thực Chứng (`yi-bat-tu`).

Giải phẫu toàn diện `Bát Tự Hà Lạc` (`24` tệp trong `engine/ha_lac/`) và quỹ đạo `384` hào:
- TN14: Giải phẫu toán học không gian `cast_ha_lac` (`20.000` lá lịch thật `1900–2049` × 2 giới tính):
  * Phân phối `tien_raw`, `dia_raw`, `tien_reduced` (ngưỡng 25), `dia_reduced` (ngưỡng 30).
  * Méo tổ hợp từ `NUMBER_TO_TRIGRAM` + `que_cua_so_5` (Thượng/Trung/Hạ Nguyên × Giới × Âm/Dương).
  * Độ bất bình đẳng `64` quẻ Tiên Thiên (`Gini`, `max/min`, `Shannon bits` vs `6.000 bits`)
    và `384` trạng thái `(Tiên Thiên, Nguyên Đường)` (`Shannon bits` vs `8.585 bits`).
  * Độ nhảy biên **Đông Chí / Hạ Chí** (`sau_dong_chi = so_tiet_khi < 12`): đo bán kính lật
    `Hào Nguyên Đường`, `Quẻ Hậu Thiên` và quỹ đạo `van_nam` khi 8 chữ Bát Tự KHÔNG đổi!
  * Tỷ lệ nền (`Base Rate`) của `TC1..TC10`, `4` hạng `menh_hop_cach`, `Hóa Công / Nguyên Khí`,
    và kiểm toán mã nguồn (`TC9` TODO=0, `TC3` seed coverage `/384`, `TC10` docstring vs code,
    `HAO_DANG_VI` 17/21, `GOOD_NAME_HEXAGRAMS` trùng lặp, `van_nam.CHO_SACH_LECH` 1969).
- TN15: Kiểm định bác bỏ `Bát Tự Hà Lạc` (`MC = 20.000`, `Bonferroni M = 5`, `α_Bonf = 0.002`)
  trên `100` danh nhân lịch sử đã mất (`<= 2015`, giữ nguyên từ Đợt 3, gồm cả 3 danh sĩ Việt Nam
  đã mất trong `danh_si_ha_lac.json`: `tan_da`, `nguyen_hien_le`, `to_hoai`):
  * `(HL1)` Phân phối điểm/hạng `menh_hop_cach` của 100 danh nhân vs nền lịch thật ghép tầng giới/tháng.
  * `(HL2)` Đối xứng nội nhân `van_nam` (`peak_year` − `adverse_year`) theo tên quẻ tốt/xấu & đáng vị.
  * `(HL3)` Hoán vị chéo quỹ đạo `100 × 100` (`Cross-Person Trajectory Swap`).
  * `(HL4)` Phân biệt lĩnh vực `van_nghe` (50) vs `quan_chinh_khoa` (50) bằng cấu trúc Hà Lạc.
  * `(HL5)` `Ridge Hat Matrix LOOCV` (`M_HL`, vector cấu trúc Hà Lạc) + `20.000` hoán vị nhãn.

Kỷ luật:
- TUYỆT ĐỐI chỉ đọc/xuất 3 danh sĩ có `nam_mat is not None and nam_mat <= 2015` từ `danh_si_ha_lac.json`.
- Không sửa mã trong `engine/`, `core/`, `api/`, `client/`.
- Hạt giống cố định `SEED = 20270101`, `MC_PERMS = 20_000`.
"""
from __future__ import annotations

import json
import math
import time
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy import stats

from core.tiet_khi import ngay_co_tiet_khi
from engine.bat_tu import extract_tu_tru
from engine.ha_lac.cast import cast_ha_lac
from engine.ha_lac.hoa_cong import TY_LE_PHAN_TRAM as HC_TY_LE_DECLARED
from engine.ha_lac.loi_hao import coverage as loi_hao_coverage
from engine.bat_tu.compatibility import NAP_AM_MAP
from engine.ha_lac.menh_hop_cach import (
    BAD_NAME_HEXAGRAMS,
    GOOD_NAME_HEXAGRAMS,
    HAO_DANG_VI,
    HAO_KHONG_DANG_VI,
    QUE_BI_GHET,
    QUE_QUAN_CHUNG_THEO,
    score_hanh_menh_vs_que,
)
from engine.ha_lac.van_nam import CHO_SACH_LECH, que_nam_cua_dai_van
from core.hexagram import get_hexagram_by_binary

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_2 import HISTORICAL_COHORT_40, _auroc, _sign_flip_perm_test
from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_3 import ADDITIONAL_COHORT_60

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-5.json"
HA_LAC_SEED_PATH = ROOT / "data" / "seeds" / "danh_si_ha_lac.json"

SEED = 20270101
MC_PERMS = 20_000
BONF_GLOBAL_ALPHA = 0.01
TRIGRAMS = ("Càn", "Đoài", "Ly", "Chấn", "Tốn", "Khảm", "Cấn", "Khôn")
SLOT_HOURS_12 = ("00:30", "02:00", "04:00", "06:00", "08:00", "10:00", "12:00", "14:00", "16:00", "18:00", "20:00", "22:00")


# ─── Utilities ───────────────────────────────────────────────────────────────

def _entropy_bits(counts: list[int] | np.ndarray) -> float:
    arr = np.asarray(counts, dtype=np.float64)
    arr = arr[arr > 0]
    if arr.size == 0:
        return 0.0
    p = arr / arr.sum()
    return float(-np.sum(p * np.log2(p)))


def _gini(counts: list[int] | np.ndarray) -> float:
    arr = np.sort(np.asarray(counts, dtype=np.float64))
    n = arr.size
    if n == 0 or arr.sum() == 0:
        return 0.0
    idx = np.arange(1, n + 1, dtype=np.float64)
    return float((2.0 * np.sum(idx * arr) / (n * arr.sum())) - (n + 1.0) / n)


def _ridge_hat_loocv_auroc(X: np.ndarray, y: np.ndarray, lam: float = 10.0) -> tuple[float, np.ndarray]:
    """Closed-form Ridge LOOCV với chuẩn hóa nội tại và không phạt hệ số chặn."""
    n, p = X.shape
    mu = X.mean(axis=0, keepdims=True)
    sd = X.std(axis=0, keepdims=True)
    sd[sd < 1e-12] = 1.0
    Xs = (X - mu) / sd
    Xa = np.hstack([np.ones((n, 1)), Xs])
    P = np.eye(p + 1, dtype=np.float64) * lam
    P[0, 0] = 0.0
    A_inv = np.linalg.inv(Xa.T @ Xa + P)
    H = Xa @ A_inv @ Xa.T
    h_diag = np.clip(np.diag(H), 0.0, 1.0 - 1e-9)
    y_hat = H @ y
    loo_pred = y - (y - y_hat) / (1.0 - h_diag)
    return float(_auroc(y, loo_pred)), loo_pred


# ─── TN14: Full Anatomy of Bát Tự Hà Lạc (20,000 charts) ────────────────────

def _audit_solstice_flips() -> dict:
    """Quét sát giờ giao tiết Đông Chí & Hạ Chí (2020–2025): đo bán kính lật Hà Lạc khi Tứ Trụ không đổi."""
    from core.tiet_khi import tiet_khi_hien_tai
    from core.chronos import gio_lap_la
    from engine.ha_lac.nguyen_duong import nguyen_duong_line

    # Tìm phút giao tiết Đông Chí & Hạ Chí qua nhị phân trên cửa sổ ngày
    solstice_events = []
    for yr in range(2020, 2026):
        for target_idx, label, month in ((0, "dong_chi", 12), (12, "ha_chi", 6)):
            d0 = datetime(yr, month, 19, 0, 0)
            d1 = datetime(yr, month, 24, 0, 0)
            # Tìm giờ có chuyển tiết
            t = d0
            prev = tiet_khi_hien_tai(gio_lap_la(t.strftime("%Y-%m-%dT%H:%M"), "Asia/Ho_Chi_Minh"))[0]
            cross_t = None
            while t < d1:
                t_next = t + timedelta(minutes=15)
                cur = tiet_khi_hien_tai(gio_lap_la(t_next.strftime("%Y-%m-%dT%H:%M"), "Asia/Ho_Chi_Minh"))[0]
                if cur == target_idx and prev != target_idx:
                    cross_t = (t, t_next)
                    break
                prev = cur
                t = t_next
            if cross_t is None:
                continue
            before_s = (cross_t[0] - timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M")
            after_s = (cross_t[1] + timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M")
            tt_b = extract_tu_tru(before_s, "Asia/Ho_Chi_Minh")["pillars"]
            tt_a = extract_tu_tru(after_s, "Asia/Ho_Chi_Minh")["pillars"]
            battu_same = all(
                tt_b[k]["stem"] == tt_a[k]["stem"] and tt_b[k]["branch"] == tt_a[k]["branch"]
                for k in ("year", "month", "day", "hour")
            )
            hl_b = cast_ha_lac(birth_datetime_local=before_s, gender="nam")
            hl_a = cast_ha_lac(birth_datetime_local=after_s, gender="nam")
            # Đo trên cả 2 quẻ Thuần Càn & Thuần Khôn qua 12 canh giờ × 2 giới
            pure_flips = 0
            pure_total = 0
            branches = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
            for bbin in ("111111", "000000"):
                for g in ("nam", "nữ"):
                    for br in branches:
                        pure_total += 1
                        h1, _ = nguyen_duong_line(bbin, br, gender=g, sau_dong_chi=True)
                        h2, _ = nguyen_duong_line(bbin, br, gender=g, sau_dong_chi=False)
                        if h1 != h2:
                            pure_flips += 1
            solstice_events.append({
                "year": yr,
                "solstice": label,
                "before_local": before_s,
                "after_local": after_s,
                "battu_4_pillars_identical": battu_same,
                "actual_tien_thien": hl_b["tien_thien_quai"]["name_vi"],
                "actual_nd_changed": hl_b["tien_thien_quai"]["nguyen_duong_line"] != hl_a["tien_thien_quai"]["nguyen_duong_line"],
                "pure_can_khon_nd_flip_rate": round(pure_flips / pure_total, 4),
            })

    # Tính xác suất biên toàn cục (tỉ lệ quẻ Thuần Càn / Thuần Khôn trên mẫu sẽ nhân ở run_tn14)
    return {
        "n_events_checked": len(solstice_events),
        "all_battu_unchanged_across_solstice": all(e["battu_4_pillars_identical"] for e in solstice_events),
        "pure_can_khon_nd_flip_rate_theory": solstice_events[0]["pure_can_khon_nd_flip_rate"] if solstice_events else 0.0,
        "events": solstice_events,
    }


def _audit_code_discrepancies() -> dict:
    """Kiểm toán trực tiếp mã nguồn menh_hop_cach.py, loi_hao.py và van_nam.py."""
    from engine.ha_lac.menh_hop_cach import score_quan_chung
    # 1. Xác nhận TC10 trả 1 cho cả NĐ trùng lẫn không trùng hào chủ
    tc10_match, _ = score_quan_chung("Phục", 1)
    tc10_mismatch, _ = score_quan_chung("Phục", 2)
    # 2. Độ phủ seed loi_hao
    cov = loi_hao_coverage()
    # 3. Kiểm tra trùng lặp nguồn GOOD_NAME_HEXAGRAMS (đếm từ literal file)
    mhc_src = (ROOT / "engine" / "ha_lac" / "menh_hop_cach.py").read_text(encoding="utf-8")
    good_block = mhc_src.split("GOOD_NAME_HEXAGRAMS")[1].split("})")[0]
    import re
    good_literals = re.findall(r'"([^"]+)"', good_block)
    dups = [k for k, v in Counter(good_literals).items() if v > 1]
    # 4. Kiểm chứng CHO_SACH_LECH trong van_nam.py (1968/1969 của Hoàng Hoa Cúc)
    # Hình tr. 43: Đại vận hào 6 âm hoặc hào dương? Kiểm trực tiếp quy tắc b1..b5 (1955+13-1=1967?)
    return {
        "tc9_hardcoded_zero": ("TODO: cross-ref TNK từ hoa_cong" in mhc_src),
        "tc7_always_missing_nap_am": (cast_ha_lac(birth_datetime_local="1990-05-15T12:00", gender="nam")["menh_hop_cach"]["breakdown"]["tc7_hanh_menh"]["reason"] == "Thiếu nạp âm"),
        "tc3_loi_hao_coverage": cov,
        "tc3_missing_count": 384 - cov["n_hao"],
        "tc10_docstring_vs_code_bug": (tc10_match == 1 and tc10_mismatch == 1),
        "tc10_phuc_hao1_score": tc10_match,
        "tc10_phuc_hao2_score": tc10_mismatch,
        "hao_dang_vi_count": len(HAO_DANG_VI),
        "hao_dang_vi_claimed_in_comment": 21,
        "hao_khong_dang_vi_count": len(HAO_KHONG_DANG_VI),
        "good_name_hex_distinct": len(GOOD_NAME_HEXAGRAMS),
        "good_name_hex_duplicates_in_literal": dups,
        "bad_name_hex_distinct": len(BAD_NAME_HEXAGRAMS),
        "van_nam_cho_sach_lech_note": CHO_SACH_LECH,
    }


def run_tn14_anatomy(rng: np.random.Generator) -> tuple[dict, list[dict]]:
    """Quét 20,000 lá Hà Lạc lịch thật (1900–2049, 10,000 Nam + 10,000 Nữ)."""
    n_total = 20_000
    d_start = date(1900, 1, 1)
    d_end = date(2049, 12, 31)
    span_days = (d_end - d_start).days
    offsets = rng.integers(0, span_days + 1, size=n_total)
    slot_idxs = rng.integers(0, 12, size=n_total)
    genders = ["nam" if i < n_total // 2 else "nữ" for i in range(n_total)]
    rng.shuffle(genders)

    tien_raw_vals = []
    dia_raw_vals = []
    tien_red_c = Counter()
    dia_red_c = Counter()
    upper_c = Counter()
    lower_c = Counter()
    hex64_c = Counter()
    state384_c = Counter()
    nd_c = Counter()
    so5_count = 0
    pure_can_khon_count = 0
    grade_c = Counter()
    score_vals = []
    tc_fire: dict[str, int] = Counter()
    tc_neg: dict[str, int] = Counter()
    tc7_fixed_pos = 0
    tc7_fixed_grades = Counter()
    hc_flags = Counter()
    bg_records = []  # Lưu gọn cho HL1 so sánh ghép tầng

    for i in range(n_total):
        d_obj = d_start + timedelta(days=int(offsets[i]))
        hm = SLOT_HOURS_12[int(slot_idxs[i])]
        g = genders[i]
        b_str = f"{d_obj.isoformat()}T{hm}"
        hl = cast_ha_lac(birth_datetime_local=b_str, timezone="Asia/Ho_Chi_Minh", gender=g)
        pools = hl["number_pools"]
        tien_raw_vals.append(pools["tien_raw"])
        dia_raw_vals.append(pools["dia_raw"])
        tr = pools["tien_reduced"]
        dr = pools["dia_reduced"]
        tien_red_c[tr] += 1
        dia_red_c[dr] += 1
        if tr == 5 or dr == 5:
            so5_count += 1
        ttq = hl["tien_thien_quai"]
        qname = ttq["name_vi"]
        nd = ttq["nguyen_duong_line"]
        upper_c[ttq["upper_trigram"]] += 1
        lower_c[ttq["lower_trigram"]] += 1
        hex64_c[qname] += 1
        state384_c[(qname, nd)] += 1
        nd_c[nd] += 1
        if qname in ("Càn", "Khôn"):
            pure_can_khon_count += 1

        mhc = hl.get("menh_hop_cach") or {}
        sc = int(mhc.get("score", 0))
        gr = mhc.get("grade", "none")
        score_vals.append(sc)
        grade_c[gr] += 1
        for tck, tcv in (mhc.get("breakdown") or {}).items():
            s = int(tcv.get("score", 0))
            if s > 0:
                tc_fire[tck] += 1
            elif s < 0:
                tc_neg[tck] += 1

        hcnk = hl.get("hoa_cong_nguyen_khi") or {}
        co_hc = bool((hcnk.get("hoa_cong") or {}).get("present"))
        co_tnk = bool((hcnk.get("thien_nguyen_khi") or {}).get("present"))
        co_dnk = bool((hcnk.get("dia_nguyen_khi") or {}).get("present"))
        if co_hc:
            hc_flags["hoa_cong"] += 1
        if co_tnk:
            hc_flags["thien_nguyen_khi"] += 1
        if co_dnk:
            hc_flags["dia_nguyen_khi"] += 1
        if co_tnk and co_dnk:
            hc_flags["ca_hai"] += 1
        if not (co_hc or co_tnk or co_dnk):
            hc_flags["khong_co_gi"] += 1

        # Đối chứng phòng lab cho TC7: truyền đúng nạp âm từ NAP_AM_MAP (không sửa engine/)
        yp_raw = extract_tu_tru(b_str, "Asia/Ho_Chi_Minh")["pillars"]["year"]
        mang_el = NAP_AM_MAP[(yp_raw["stem"], yp_raw["branch"])].capitalize()
        s7_fix, _ = score_hanh_menh_vs_que(mang_el, ttq["upper_trigram"], ttq["lower_trigram"])
        tc7_fixed_pos += int(s7_fix > 0)
        sc_fix = sc + s7_fix
        gr_fix = "khanh_tuong" if sc_fix >= 8 else ("phu_quy" if sc_fix >= 5 else ("trung_binh" if sc_fix >= 3 else "khong_hop_cach"))
        tc7_fixed_grades[gr_fix] += 1

        bg_records.append({"gender": g, "month": d_obj.month, "score": sc, "grade": gr})

    hex_counts_64 = [hex64_c[q] for q in hex64_c]
    all_64_names = {get_hexagram_by_binary(f"{i:06b}").name_vi for i in range(64)}
    missing_hexagrams = sorted(all_64_names - set(hex64_c.keys()))
    hex_min = min(hex_counts_64)
    hex_max = max(hex_counts_64)
    hex_top5 = hex64_c.most_common(5)
    hex_bot5 = hex64_c.most_common()[-5:]
    s384_counts = list(state384_c.values())

    tc_keys = sorted(set(tc_fire.keys()) | set(tc_neg.keys()) | {
        "tc1_ten_que", "tc2_vi_tri_nd", "tc3_loi_hao_nd", "tc4_nguyet_lenh", "tc5_yem_tro",
        "tc6_so_am_duong", "tc7_hanh_menh", "tc8_dang_vi", "tc9_can_nam", "tc10_quan_chung",
    })
    tc_rates = {
        k: {
            "pos_rate": round(tc_fire[k] / n_total, 4),
            "neg_rate": round(tc_neg[k] / n_total, 4),
        }
        for k in tc_keys
    }

    solstice_audit = _audit_solstice_flips()
    solstice_audit["pure_can_khon_base_rate"] = round(pure_can_khon_count / n_total, 4)
    code_audit = _audit_code_discrepancies()

    res = {
        "n_charts": n_total,
        "period": "1900-2049",
        "tien_raw_stats": {
            "min": int(min(tien_raw_vals)), "max": int(max(tien_raw_vals)),
            "mean": round(float(np.mean(tien_raw_vals)), 3), "std": round(float(np.std(tien_raw_vals)), 3),
        },
        "dia_raw_stats": {
            "min": int(min(dia_raw_vals)), "max": int(max(dia_raw_vals)),
            "mean": round(float(np.mean(dia_raw_vals)), 3), "std": round(float(np.std(dia_raw_vals)), 3),
        },
        "tien_reduced_rates": {str(k): round(tien_red_c[k] / n_total, 4) for k in range(1, 10)},
        "dia_reduced_rates": {str(k): round(dia_red_c[k] / n_total, 4) for k in range(1, 10)},
        "triggers_so_5_rate": round(so5_count / n_total, 4),
        "upper_trigram_rates": {t: round(upper_c[t] / n_total, 4) for t in TRIGRAMS},
        "lower_trigram_rates": {t: round(lower_c[t] / n_total, 4) for t in TRIGRAMS},
        "hexagram_64_distribution": {
            "n_observed_of_64": len(hex64_c),
            "missing_hexagrams": missing_hexagrams,
            "parity_impossibility_theorem": (
                "dia_raw luôn chẵn và DIA_THRESHOLD=30 chẵn → dia_reduced ∈ {1,2,3,4,6,8} "
                "(0% tại {5,7,9}). Quái Địa không bao giờ là Đoài(7) hoặc Ly(9) → 4 quẻ "
                "được tạo bởi cặp (Đoài/Ly × Đoài/Ly) có xác suất 0% tuyệt đối."
            ),
            "entropy_bits": round(_entropy_bits(hex_counts_64), 4),
            "max_possible_bits": round(math.log2(64), 4),
            "efficiency_ratio": round(_entropy_bits(hex_counts_64) / math.log2(64), 4),
            "gini": round(_gini(hex_counts_64 + [0] * (64 - len(hex64_c))), 4),
            "min_count": int(hex_min),
            "max_count": int(hex_max),
            "max_over_min_ratio": round(hex_max / max(1, hex_min), 2),
            "top5": [{"quai": q, "count": c, "pct": round(100 * c / n_total, 3)} for q, c in hex_top5],
            "bottom5": [{"quai": q, "count": c, "pct": round(100 * c / n_total, 3)} for q, c in hex_bot5],
        },
        "state_384_distribution": {
            "n_observed_of_384": len(state384_c),
            "n_missing_of_384": 384 - len(state384_c),
            "entropy_bits": round(_entropy_bits(s384_counts), 4),
            "max_possible_bits": round(math.log2(384), 4),
            "efficiency_ratio": round(_entropy_bits(s384_counts) / math.log2(384), 4),
            "gini": round(_gini(s384_counts + [0] * (384 - len(s384_counts))), 4),
        },
        "nguyen_duong_line_rates": {str(k): round(nd_c[k] / n_total, 4) for k in range(1, 7)},
        "menh_hop_cach_base_rates": {
            "score_min": int(min(score_vals)),
            "score_max": int(max(score_vals)),
            "score_mean": round(float(np.mean(score_vals)), 4),
            "score_std": round(float(np.std(score_vals)), 4),
            "grades": {k: round(grade_c[k] / n_total, 4) for k in ("khanh_tuong", "phu_quy", "trung_binh", "khong_hop_cach")},
            "tc7_lab_fixed_control": {
                "tc7_pos_rate_when_fixed": round(tc7_fixed_pos / n_total, 4),
                "grades_when_fixed": {k: round(tc7_fixed_grades[k] / n_total, 4) for k in ("khanh_tuong", "phu_quy", "trung_binh", "khong_hop_cach")},
            },
            "criteria": tc_rates,
        },
        "hoa_cong_nguyen_khi_rates": {
            "measured": {k: round(hc_flags[k] / n_total, 4) for k in ("hoa_cong", "thien_nguyen_khi", "dia_nguyen_khi", "ca_hai", "khong_co_gi")},
            "declared_in_code": {k: round(v / 100.0, 4) for k, v in HC_TY_LE_DECLARED.items()},
        },
        "solstice_boundary_audit": solstice_audit,
        "code_discrepancy_audit": code_audit,
    }
    return res, bg_records


# ─── TN15: Falsification of Hà Lạc on 100 Deceased Historical Figures ────────

def _hex_polarity_score(qname: str | None) -> float:
    if not qname:
        return 0.0
    if qname in GOOD_NAME_HEXAGRAMS:
        return 1.0
    if qname in BAD_NAME_HEXAGRAMS:
        return -1.0
    return 0.0


def _hao_dang_vi_score(qname: str | None, hao: int | None) -> float:
    if not qname or hao is None:
        return 0.0
    if (qname, hao) in HAO_DANG_VI:
        return 1.0
    if (qname, hao) in HAO_KHONG_DANG_VI:
        return -1.0
    return 0.0


def _load_deceased_danh_si() -> list[dict]:
    """CHỈ nạp các danh sĩ có nam_mat is not None and nam_mat <= 2015 (tuyệt đối không xuất người sống)."""
    raw = json.loads(HA_LAC_SEED_PATH.read_text(encoding="utf-8"))
    allowed_ids = {
        rec["id"]: int(rec["nam_mat"])
        for rec in raw.get("danh_si", [])
        if rec.get("nam_mat") is not None and int(rec["nam_mat"]) <= 2015
    }
    out = []
    for row in HISTORICAL_COHORT_40:
        pid, name, b_iso, hm_opt, gioi, _domain, death_y, _py, _ay = row
        if pid in allowed_ids and death_y <= 2015:
            out.append({
                "id": pid,
                "ten": name,
                "nam_mat": allowed_ids[pid],
                "birth_datetime_local": f"{b_iso}T{hm_opt or '12:00'}",
                "gender": gioi,
            })
    return out


def run_tn15_falsification(rng: np.random.Generator, bg_records: list[dict]) -> dict:
    cohort_100 = list(HISTORICAL_COHORT_40) + list(ADDITIONAL_COHORT_60)
    assert len(cohort_100) == 100
    assert all(r[6] <= 2015 for r in cohort_100)

    deceased_ds = _load_deceased_danh_si()
    assert all(d["nam_mat"] <= 2015 for d in deceased_ds)

    # Nhóm nền ghép phân tầng (gender, month)
    bg_by_gm: dict[tuple[str, int], list[float]] = defaultdict(list)
    for rec in bg_records:
        bg_by_gm[(rec["gender"], rec["month"])].append(float(rec["score"]))

    scores_100 = []
    grades_100 = Counter()
    scores_known_hr = []
    domains = []
    year_maps = []
    peaks = []
    advs = []
    tc10_vals = []
    hcnk_scores = []
    X_hl_rows = []
    vn_deceased_summaries = []

    for row in cohort_100:
        pid, name, b_iso, hm_opt, gioi, domain, death_y, peak_y, adv_y = row
        hm = hm_opt if hm_opt else "12:00"
        b_str = f"{b_iso}T{hm}"
        hl = cast_ha_lac(birth_datetime_local=b_str, timezone="Asia/Ho_Chi_Minh", gender=gioi)
        mhc = hl.get("menh_hop_cach") or {}
        sc = float(mhc.get("score", 0))
        gr = mhc.get("grade", "none")
        scores_100.append(sc)
        grades_100[gr] += 1
        if hm_opt is not None:
            scores_known_hr.append(sc)
        domains.append(1 if domain == "van_nghe" else 0)
        peaks.append(peak_y)
        advs.append(adv_y)

        ymap = {}
        for st in hl.get("decade_trajectory", []):
            for vn in st.get("van_nam", []):
                ymap[vn["nam"]] = (vn["que"], vn["hao_chu"])
        year_maps.append(ymap)

        bd = mhc.get("breakdown") or {}
        tc10 = float((bd.get("tc10_quan_chung") or {}).get("score", 0))
        tc10_vals.append(tc10)
        hcnk = hl.get("hoa_cong_nguyen_khi") or {}
        hc_cnt = (
            int(bool((hcnk.get("hoa_cong") or {}).get("present")))
            + int(bool((hcnk.get("thien_nguyen_khi") or {}).get("present")))
            + int(bool((hcnk.get("dia_nguyen_khi") or {}).get("present")))
        )
        hcnk_scores.append(hc_cnt)

        # Feature vector cho HL5 (Ridge Hat Matrix LOOCV):
        # 8 upper + 8 lower + 6 ND + 10 TC + 3 HCNK = 35 chiều
        ttq = hl["tien_thien_quai"]
        feat = [1.0 if ttq["upper_trigram"] == t else 0.0 for t in TRIGRAMS]
        feat += [1.0 if ttq["lower_trigram"] == t else 0.0 for t in TRIGRAMS]
        feat += [1.0 if ttq["nguyen_duong_line"] == k else 0.0 for k in range(1, 7)]
        for tck in ("tc1_ten_que", "tc2_vi_tri_nd", "tc3_loi_hao_nd", "tc4_nguyet_lenh", "tc5_yem_tro",
                    "tc6_so_am_duong", "tc7_hanh_menh", "tc8_dang_vi", "tc9_can_nam", "tc10_quan_chung"):
            feat.append(float((bd.get(tck) or {}).get("score", 0)))
        feat += [
            float(bool((hcnk.get("hoa_cong") or {}).get("present"))),
            float(bool((hcnk.get("thien_nguyen_khi") or {}).get("present"))),
            float(bool((hcnk.get("dia_nguyen_khi") or {}).get("present"))),
        ]
        X_hl_rows.append(feat)

    # Tóm tắt 3 danh sĩ Việt Nam đã mất <= 2015
    for ds in deceased_ds:
        hl_ds = cast_ha_lac(birth_datetime_local=ds["birth_datetime_local"], gender=ds["gender"])
        mhc_ds = hl_ds.get("menh_hop_cach") or {}
        vn_deceased_summaries.append({
            "id": ds["id"],
            "nam_mat": ds["nam_mat"],
            "tien_thien": hl_ds["tien_thien_quai"]["name_vi"],
            "nguyen_duong": hl_ds["tien_thien_quai"]["nguyen_duong_line"],
            "hau_thien": hl_ds["hau_thien_quai"]["name_vi"],
            "menh_hop_cach_score": int(mhc_ds.get("score", 0)),
            "menh_hop_cach_grade": mhc_ds.get("grade"),
        })

    alpha_bonf_5 = BONF_GLOBAL_ALPHA / 5.0
    scores_arr = np.asarray(scores_100, dtype=np.float64)
    y_dom = np.asarray(domains, dtype=np.int32)

    # HL1: 100 danh nhân vs nền ghép tầng (gender, month) bằng 20,000 bootstrap/permutation draws
    cohort_strata = [(r[4], int(r[2].split("-")[1])) for r in cohort_100]
    strata_arrays = [np.asarray(bg_by_gm[gm], dtype=np.float64) for gm in cohort_strata]
    obs_mhc_mean = float(scores_arr.mean())
    null_means = np.empty(MC_PERMS, dtype=np.float64)
    for m_idx, arr in enumerate(strata_arrays):
        idx = rng.integers(0, len(arr), size=MC_PERMS)
        if m_idx == 0:
            null_means = arr[idx]
        else:
            null_means = null_means + arr[idx]
    null_means /= len(strata_arrays)
    bg_expected_mean = float(np.mean([a.mean() for a in strata_arrays]))
    hl1_p_two = float((np.sum(np.abs(null_means - bg_expected_mean) >= abs(obs_mhc_mean - bg_expected_mean) - 1e-12) + 1) / (MC_PERMS + 1))
    hl1_known_hr_mean = float(np.mean(scores_known_hr))
    _, hl1_known_hr_p = stats.ttest_1samp(scores_known_hr, popmean=bg_expected_mean)

    # HL2: Đối xứng nội nhân van_nam (peak_year - adverse_year)
    diffs_hex = np.empty(100, dtype=np.float64)
    diffs_dv = np.empty(100, dtype=np.float64)
    for i in range(100):
        pq, ph = year_maps[i].get(peaks[i], (None, None))
        aq, ah = year_maps[i].get(advs[i], (None, None))
        diffs_hex[i] = _hex_polarity_score(pq) - _hex_polarity_score(aq)
        diffs_dv[i] = _hao_dang_vi_score(pq, ph) - _hao_dang_vi_score(aq, ah)
    hl2_hex_perm = _sign_flip_perm_test(diffs_hex, MC_PERMS, rng)
    hl2_dv_perm = _sign_flip_perm_test(diffs_dv, MC_PERMS, rng)

    # HL3: Hoán vị chéo quỹ đạo 100 x 100
    cross_mat = np.zeros((100, 100), dtype=np.float64)
    for i in range(100):
        for j in range(100):
            pq, _ = year_maps[i].get(peaks[j], (None, None))
            aq, _ = year_maps[i].get(advs[j], (None, None))
            cross_mat[i, j] = _hex_polarity_score(pq) - _hex_polarity_score(aq)
    diag_mean = float(np.diag(cross_mat).mean())
    off_mask = ~np.eye(100, dtype=bool)
    off_mean = float(cross_mat[off_mask].mean())
    # Hoán vị cột (gán ngẫu nhiên cặp năm cho người khác)
    mc_swap_ge = 0
    for _ in range(MC_PERMS):
        perm = rng.permutation(100)
        if float(cross_mat[np.arange(100), perm].mean()) >= diag_mean - 1e-12:
            mc_swap_ge += 1
    hl3_p = float((mc_swap_ge + 1) / (MC_PERMS + 1))

    # HL4: Phân biệt lĩnh vực van_nghe vs quan_chinh_khoa
    auroc_mhc_dom = float(_auroc(y_dom, scores_arr))
    tc10_arr = np.asarray(tc10_vals, dtype=np.float64)
    hcnk_arr = np.asarray(hcnk_scores, dtype=np.float64)
    auroc_tc10_dom = float(_auroc(y_dom, tc10_arr))
    auroc_hcnk_dom = float(_auroc(y_dom, hcnk_arr))
    # MC p cho chênh lệch điểm MHC giữa 2 nhóm
    obs_diff_dom = abs(float(scores_arr[y_dom == 1].mean() - scores_arr[y_dom == 0].mean()))
    mc_dom_ge = 0
    for _ in range(MC_PERMS):
        yp = rng.permutation(y_dom)
        if abs(float(scores_arr[yp == 1].mean() - scores_arr[yp == 0].mean())) >= obs_diff_dom - 1e-12:
            mc_dom_ge += 1
    hl4_p = float((mc_dom_ge + 1) / (MC_PERMS + 1))

    # HL5: Ridge Hat Matrix LOOCV (M_HL)
    X_hl = np.asarray(X_hl_rows, dtype=np.float64)
    # Bỏ cột phương sai 0 (như tc9_can_nam!)
    active_cols = X_hl.std(axis=0) > 1e-12
    X_hl_act = X_hl[:, active_cols]
    hl5_auroc, _ = _ridge_hat_loocv_auroc(X_hl_act, y_dom.astype(np.float64), lam=10.0)
    # Permutation nhanh bằng Hat matrix tái sử dụng H cố định!
    n_h, p_h = X_hl_act.shape
    Xs = (X_hl_act - X_hl_act.mean(axis=0, keepdims=True)) / X_hl_act.std(axis=0, keepdims=True)
    Xa = np.hstack([np.ones((n_h, 1)), Xs])
    P = np.eye(p_h + 1, dtype=np.float64) * 10.0
    P[0, 0] = 0.0
    H = Xa @ np.linalg.inv(Xa.T @ Xa + P) @ Xa.T
    h_diag = np.clip(np.diag(H), 0.0, 1.0 - 1e-9)
    # Vectorized LOOCV matrix: loo = y - (y - H@y)/(1 - h_diag)
    mc_hl5_ge = 0
    y_float = y_dom.astype(np.float64)
    n1 = int(y_dom.sum())
    n0 = n_h - n1
    for _ in range(MC_PERMS):
        yp = rng.permutation(y_float)
        yh = H @ yp
        lp = yp - (yp - yh) / (1.0 - h_diag)
        # Fast Mann-Whitney AUROC
        order = np.argsort(lp)
        ranks = np.empty(n_h, dtype=np.float64)
        ranks[order] = np.arange(1, n_h + 1, dtype=np.float64)
        auc_p = (ranks[yp == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0)
        if auc_p >= hl5_auroc - 1e-12:
            mc_hl5_ge += 1
    hl5_p = float((mc_hl5_ge + 1) / (MC_PERMS + 1))

    return {
        "n_cohort": 100,
        "all_deceased_le_2015": True,
        "bonf_m": 5,
        "bonf_alpha": round(alpha_bonf_5, 5),
        "deceased_danh_si_viet_nam": vn_deceased_summaries,
        "hl1_menh_hop_cach_vs_bg": {
            "cohort_mean_score": round(obs_mhc_mean, 4),
            "stratified_bg_mean_score": round(bg_expected_mean, 4),
            "delta": round(obs_mhc_mean - bg_expected_mean, 4),
            "cohort_grades": dict(grades_100),
            "known_hour_n": len(scores_known_hr),
            "known_hour_mean_score": round(hl1_known_hr_mean, 4),
            "known_hour_ttest_p": round(float(hl1_known_hr_p), 5),
            "mc_p_two_sided": round(hl1_p_two, 5),
            "verdict": "BÁC BỎ H0" if hl1_p_two < alpha_bonf_5 else "CHƯA BÁC BỎ H0 (không vượt nền)",
        },
        "hl2_van_nam_within_person": {
            "hex_polarity_mean_diff": round(float(diffs_hex.mean()), 4),
            "hex_polarity_nonzero_n": int(np.sum(diffs_hex != 0)),
            "hex_polarity_mc_p": round(float(hl2_hex_perm["mc_p_two_sided"]), 5),
            "hao_dang_vi_mean_diff": round(float(diffs_dv.mean()), 4),
            "hao_dang_vi_nonzero_n": int(np.sum(diffs_dv != 0)),
            "hao_dang_vi_mc_p": round(float(hl2_dv_perm["mc_p_two_sided"]), 5),
            "verdict": "BÁC BỎ H0" if min(hl2_hex_perm["mc_p_two_sided"], hl2_dv_perm["mc_p_two_sided"]) < alpha_bonf_5 else "CHƯA BÁC BỎ H0 (nhiễu)",
        },
        "hl3_cross_person_swap_100x100": {
            "diag_mean": round(diag_mean, 4),
            "off_diag_mean": round(off_mean, 4),
            "delta": round(diag_mean - off_mean, 4),
            "mc_p_one_sided": round(hl3_p, 5),
            "verdict": "BÁC BỎ H0" if hl3_p < alpha_bonf_5 else "CHƯA BÁC BỎ H0 (không tách được)",
        },
        "hl4_domain_van_nghe_vs_quan_chinh_khoa": {
            "van_nghe_mean_mhc": round(float(scores_arr[y_dom == 1].mean()), 4),
            "quan_chinh_khoa_mean_mhc": round(float(scores_arr[y_dom == 0].mean()), 4),
            "auroc_mhc": round(auroc_mhc_dom, 4),
            "auroc_tc10_quan_chung": round(auroc_tc10_dom, 4),
            "auroc_hoa_cong_nguyen_khi": round(auroc_hcnk_dom, 4),
            "mc_p_two_sided": round(hl4_p, 5),
            "verdict": "BÁC BỎ H0" if hl4_p < alpha_bonf_5 else "CHƯA BÁC BỎ H0 (không phân biệt)",
        },
        "hl5_ridge_loocv_m_hl": {
            "n_active_features": int(X_hl_act.shape[1]),
            "n_total_features": int(X_hl.shape[1]),
            "lambda": 10.0,
            "loocv_auroc": round(hl5_auroc, 4),
            "mc_p_one_sided": round(hl5_p, 5),
            "verdict": "BÁC BỎ H0" if hl5_p < alpha_bonf_5 else "CHƯA BÁC BỎ H0 (không vượt ngẫu nhiên)",
        },
    }


def main() -> None:
    t0 = time.perf_counter()
    rng = np.random.default_rng(SEED)
    print("[Dot 5] Running TN14 (Full Hà Lạc anatomy, 20,000 charts)...")
    tn14, bg_records = run_tn14_anatomy(rng)
    print(f"  done in {time.perf_counter() - t0:.2f}s | hex64 entropy={tn14['hexagram_64_distribution']['entropy_bits']}/6.0 | max/min={tn14['hexagram_64_distribution']['max_over_min_ratio']}")

    t1 = time.perf_counter()
    print("[Dot 5] Running TN15 (Hà Lạc falsification on 100 deceased figures, MC=20,000)...")
    tn15 = run_tn15_falsification(rng, bg_records)
    elapsed = time.perf_counter() - t0
    print(f"  done in {time.perf_counter() - t1:.2f}s | total={elapsed:.2f}s | HL5 AUROC={tn15['hl5_ridge_loocv_m_hl']['loocv_auroc']}")

    payload = {
        "meta": {
            "batch": "dot-5",
            "experiments": ["TN14", "TN15"],
            "seed": SEED,
            "mc_perms": MC_PERMS,
            "bonf_global_alpha": BONF_GLOBAL_ALPHA,
            "elapsed_sec": round(elapsed, 2),
        },
        "tn14_ha_lac_anatomy": tn14,
        "tn15_ha_lac_falsification_100": tn15,
    }
    OUT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[Dot 5] Wrote {OUT_JSON_PATH}")


if __name__ == "__main__":
    main()
