"""Giải phẫu thực chứng Kỳ Môn Độn Giáp (Mũi 2 — KM1, KM2, KM3).

Quét 10.000 thời điểm lịch thật (1900–2049), đối chiếu 拆補 (`chabu`) vs 置閏 (`zhirun`),
đo độ trôi tiết khí giữa `core/tiet_khi.py` (`sxtwl`) và **`JPL DE440s`** (`skyfield`),
định lượng lỗi phóng đại `~6×` `"Phi Điểu Trật Huyệt"` (`cast.py:227`) cùng rò rỉ dữ liệu
mẫu cố định `1988` trong `personal_reading.py`, và chạy kiểm định mù `N = 100` danh nhân
(`death_year <= 2015`, `Monte Carlo = 20.000`, `Bonferroni`).

Xuất số liệu: `docs/nghien-cuu-thiet-ban-ky-mon/so-lieu-ky-mon.json`.
"""
from __future__ import annotations

import json
import math
import random
import sys
import time
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import importlib
from _cohort_100 import HISTORICAL_COHORT_100
from core.tiet_khi import TEN_TIET_KHI, tiet_khi_trong_nam
km_cast = importlib.import_module("engine.ky_mon.cast")
from engine.ky_mon.constants import MON_CAT_HUNG, THAN_CAT_HUNG, TINH_CAT_HUNG
from engine.ky_mon.personal_reading import interpret_personal_chart
from engine.ky_mon.vendored.kinqimen import Qimen

SEED = 20270104
MC_PERMS = 20_000
OUT_PATH = _ROOT / "docs" / "nghien-cuu-thiet-ban-ky-mon" / "so-lieu-ky-mon.json"
DE440S_PATH = _ROOT / "data" / "ephemeris" / "de440s.bsp"

_VN_TZ = timezone(timedelta(hours=7))


def _entropy_bits(counts: Counter | dict) -> float:
    total = sum(counts.values())
    if total <= 0:
        return 0.0
    return round(-sum((c / total) * math.log2(c / total) for c in counts.values() if c > 0), 4)


def _gini(counts: Counter | dict) -> float:
    vals = sorted(c for c in counts.values() if c > 0)
    n = len(vals)
    if n == 0:
        return 0.0
    total = sum(vals)
    if total == 0:
        return 0.0
    cum = sum((2 * (i + 1) - n - 1) * v for i, v in enumerate(vals))
    return round(cum / (n * total), 4)


def _sign_flip_perm_test(diffs: list[float], n_perm: int, rng: random.Random) -> dict:
    n = len(diffs)
    if n == 0:
        return {"n": 0, "mean_diff": 0.0, "p_two_sided": 1.0, "cohens_d": 0.0}
    obs_mean = sum(diffs) / n
    var = sum((x - obs_mean) ** 2 for x in diffs) / max(1, n - 1)
    sd = math.sqrt(var) if var > 0 else 0.0
    cohens_d = obs_mean / sd if sd > 0 else 0.0
    abs_obs = abs(obs_mean)
    ge = 0
    for _ in range(n_perm):
        s = sum(x if rng.random() < 0.5 else -x for x in diffs)
        if abs(s / n) >= abs_obs - 1e-12:
            ge += 1
    p_val = (ge + 1) / (n_perm + 1)
    return {
        "n": n,
        "mean_diff": round(obs_mean, 4),
        "sd_diff": round(sd, 4),
        "cohens_d": round(cohens_d, 4),
        "p_two_sided": round(p_val, 6),
    }


def _measure_sxtwl_vs_de440s() -> dict:
    """So thời điểm 24 tiết khí giữa `core/tiet_khi.py` (`sxtwl`) và `JPL DE440s` (`skyfield`)."""
    from skyfield import almanac, api

    ts = api.load.timescale()
    eph = api.load(str(DE440S_PATH))
    earth = eph["earth"]
    sun = eph["sun"]

    def solar_lon_deg(t) -> float:
        _, lon, _ = earth.at(t).observe(sun).apparent().ecliptic_latlon("date")
        return lon.degrees % 360.0

    # So toàn bộ 24 tiết khí trên các năm đại diện trải 1900–2049
    sample_years = [1900, 1925, 1950, 1975, 1990, 2000, 2010, 2024, 2040, 2049]
    drifts_sec: list[float] = []
    max_drift = {"seconds": 0.0, "year": None, "term": None}

    for yr in sample_years:
        sx_terms = tiet_khi_trong_nam(yr)
        for so_tiet, dt_sx in sx_terms:
            # Trong sxtwl: 0 = Đông chí (270°), 3 = Lập xuân (315°), 6 = Xuân phân (0°)...
            target_lon = (270.0 + so_tiet * 15.0) % 360.0
            t_utc = dt_sx.astimezone(timezone.utc)
            # Bisect trong cửa sổ ±20 phút quanh dt_sx
            lo = t_utc - timedelta(minutes=20)
            hi = t_utc + timedelta(minutes=20)
            for _ in range(32):
                mid = lo + (hi - lo) / 2
                tm = ts.from_datetime(mid)
                lon = solar_lon_deg(tm)
                diff = (lon - target_lon + 180.0) % 360.0 - 180.0
                if diff < 0:
                    lo = mid
                else:
                    hi = mid
            t_jpl = lo + (hi - lo) / 2
            drift = (t_utc - t_jpl).total_seconds()
            drifts_sec.append(drift)
            if abs(drift) > abs(max_drift["seconds"]):
                max_drift = {
                    "seconds": round(drift, 2),
                    "minutes": round(drift / 60.0, 3),
                    "year": yr,
                    "term": TEN_TIET_KHI[so_tiet],
                }

    abs_drifts = [abs(x) for x in drifts_sec]
    mean_abs = sum(abs_drifts) / len(abs_drifts)
    return {
        "years_checked": sample_years,
        "n_solar_terms_checked": len(drifts_sec),
        "mean_abs_drift_seconds": round(mean_abs, 2),
        "mean_abs_drift_minutes": round(mean_abs / 60.0, 3),
        "max_abs_drift": max_drift,
        "within_1_minute_rate": round(sum(1 for x in abs_drifts if x <= 60.0) / len(abs_drifts), 4),
        "within_5_minutes_rate": round(sum(1 for x in abs_drifts if x <= 300.0) / len(abs_drifts), 4),
    }


def _phi_dieu_bug_check(thien_raw: dict, dia_raw: dict) -> tuple[int, int, Counter]:
    """So lỗi `cast.py:227` (丙 + 6 Lục Nghi) vs quy tắc gốc `丙 + 戊`."""
    bug_hits = 0
    true_hits = 0
    by_dia = Counter()
    for cung, t in thien_raw.items():
        d = dia_raw.get(cung)
        if t == "丙" and d in {"戊", "己", "庚", "辛", "壬", "癸"}:
            bug_hits += 1
            by_dia[d] += 1
            if d == "戊":
                true_hits += 1
    return bug_hits, true_hits, by_dia


def _board_quality_score(state: dict) -> dict:
    """Tính điểm cấu trúc cát/hung của 1 bàn Kỳ Môn để kiểm định mù."""
    cat_mon = sum(1 for c in state["mon"] if c.get("cat_hung") in ("cát", "đại cát"))
    dai_cat_mon = sum(1 for c in state["mon"] if c.get("cat_hung") == "đại cát")
    cat_tinh = sum(1 for c in state["tinh"] if c.get("cat_hung") in ("cát", "đại cát"))
    cat_than = sum(1 for c in state["than"] if c.get("cat_hung") in ("cát", "đại cát"))
    # Điểm theo cung có Trị Phù (cung đầu bàn)
    tri_phu_cung = next((c["cung_vn"] for c in state["than"] if c.get("than_zh") == "符"), None)
    tp_mon_val = {"đại cát": 2, "cát": 1, "trung bình": 0, "hung": -1, "đại hung": -2}
    mon_map = {c["cung_vn"]: c.get("cat_hung", "") for c in state["mon"]}
    tinh_map = {c["cung_vn"]: c.get("cat_hung", "") for c in state["tinh"]}
    tp_mon_score = tp_mon_val.get(mon_map.get(tri_phu_cung or "", ""), 0)
    tp_tinh_score = tp_mon_val.get(tinh_map.get(tri_phu_cung or "", ""), 0)
    # Điểm Tam Kỳ ở 3 cát môn (Khai/Hưu/Sinh)
    thien_map = {c["cung_vn"]: c.get("can_zh", "") for c in state["thien_ban"]}
    ky_at_cat_mon = sum(
        1 for c_vn, m_ch in mon_map.items()
        if m_ch in ("cát", "đại cát") and thien_map.get(c_vn) in ("乙", "丙", "丁")
    )
    # Điểm cách cục thực (loại bỏ lỗi Phi Điểu phóng đại)
    cc_score = 0
    for cc in state.get("cach_cuc_detected", []):
        nm = cc.get("name", "")
        if nm == "Phi Điểu Trật Huyệt":
            if "Địa=戊" in cc.get("chi_tiet", ""):
                cc_score += 2
            continue
        if cc.get("type") in ("đại cát", "cát"):
            cc_score += 1
        elif cc.get("type") in ("đại hung", "hung"):
            cc_score -= 1
    return {
        "tri_phu_mon_score": float(tp_mon_score),
        "tri_phu_tinh_score": float(tp_tinh_score),
        "ky_at_cat_mon": float(ky_at_cat_mon),
        "cach_cuc_clean_score": float(cc_score),
        "composite_score": float(tp_mon_score + tp_tinh_score + ky_at_cat_mon + cc_score),
        "cat_mon_count": cat_mon,
        "dai_cat_mon_count": dai_cat_mon,
        "cat_tinh_count": cat_tinh,
        "cat_than_count": cat_than,
    }


def main() -> None:
    t0 = time.perf_counter()
    rng = random.Random(SEED)

    # ─── KM1: Quét 10.000 thời điểm (1900–2049), chabu vs zhirun & DE440s ───
    start_d = date(1900, 1, 2)
    span_days = (date(2049, 12, 30) - start_d).days
    n_scan = 10_000
    cuc_counts = Counter()
    cuc_hour_counts = Counter()
    chabu_zhirun_diff = 0
    chabu_zhirun_solstice_total = 0
    chabu_zhirun_solstice_diff = 0
    gangzhi_end_month_errors = 0

    cc_bug_board_hits = Counter()
    cc_true_phi_dieu_boards = 0
    phi_dieu_by_dia = Counter()
    personal_insight_hits = Counter()
    personal_sample_n = 1000

    for i in range(n_scan):
        day_offset = int((i * span_days) / n_scan)
        d = start_d + timedelta(days=day_offset)
        # Tránh hour == 23 để đo sạch phân bố trước, riêng test lỗi end-of-month phía dưới
        hour = (i * 2 + 1) % 22
        try:
            qm = Qimen(d.year, d.month, d.day, hour, 30)
            p1 = qm.pan(1)
            p2 = qm.pan(2)
        except Exception:
            gangzhi_end_month_errors += 1
            continue

        c1 = p1.get("排局", "")
        c2 = p2.get("排局", "")
        gz = p1.get("干支", "")
        hour_gz = gz[-3:-1] if len(gz) >= 3 else ""
        cuc_counts[c1] += 1
        cuc_hour_counts[f"{c1}|{hour_gz}"] += 1

        if c1 != c2:
            chabu_zhirun_diff += 1
        jq_zh = p1.get("節氣", "")
        if jq_zh in ("冬至", "夏至", "大雪", "芒種"):
            chabu_zhirun_solstice_total += 1
            if c1 != c2:
                chabu_zhirun_solstice_diff += 1

        thien_raw = p1.get("天盤", {})
        dia_raw = p1.get("地盤", {})
        mon_raw = p1.get("門", {})
        detected = km_cast.detect_cach_cuc(thien_raw, dia_raw, mon_raw)
        seen_names = {c["name"] for c in detected}
        for nm in seen_names:
            cc_bug_board_hits[nm] += 1

        b_hit, t_hit, dia_cnt = _phi_dieu_bug_check(thien_raw, dia_raw)
        phi_dieu_by_dia.update(dia_cnt)
        if t_hit > 0:
            cc_true_phi_dieu_boards += 1

        # KM2b: Rò rỉ mẫu cố định 1988 trong personal_reading.py (trên 1.000 bàn)
        if i < personal_sample_n:
            st = {
                "method": "chabu",
                "tiet_khi_zh": jq_zh,
                "tiet_khi_vn": jq_zh,
                "bai_cuc": km_cast._parse_cuc(c1),
                "thien_ban": km_cast._translate_cung_map(thien_raw, "can"),
                "dia_ban": km_cast._translate_cung_map(dia_raw, "can"),
                "mon": km_cast._translate_cung_map(mon_raw, "mon"),
                "tinh": km_cast._translate_cung_map(p1.get("星", {}), "tinh"),
                "than": km_cast._translate_cung_map(p1.get("神", {}), "than"),
                "cach_cuc_detected": detected,
            }
            for ins in interpret_personal_chart(st):
                personal_insight_hits[ins["id"]] += 1

    # Kiểm riêng lỗi `hour == 23` cuối tháng trong kinqimen/config.py (day+1 -> ngày 32!)
    eom_23_checked = 0
    eom_23_failed = 0
    for yr, mo, dy in ((2024, 1, 31), (2024, 2, 29), (2024, 4, 30), (2023, 2, 28), (2024, 12, 31)):
        eom_23_checked += 1
        try:
            Qimen(yr, mo, dy, 23, 15).pan(1)
        except Exception:
            eom_23_failed += 1

    de440s_drift = _measure_sxtwl_vs_de440s()

    # ─── KM3: Kiểm định mù N = 100 danh nhân (peak_year vs adverse_year) ───
    diffs_composite: list[float] = []
    diffs_tp_mon: list[float] = []
    diffs_ky_cat: list[float] = []
    diffs_cc_clean: list[float] = []
    for _cid, bday, _gender, peak_y, adv_y, _dy in HISTORICAL_COHORT_100:
        mm, dd = int(bday[5:7]), int(bday[8:10])
        if mm == 2 and dd == 29:
            dd = 28
        sp = km_cast.cast(peak_y, mm, dd, 12, 0, method="chabu")
        sa = km_cast.cast(adv_y, mm, dd, 12, 0, method="chabu")
        qp = _board_quality_score(sp)
        qa = _board_quality_score(sa)
        diffs_composite.append(qp["composite_score"] - qa["composite_score"])
        diffs_tp_mon.append(qp["tri_phu_mon_score"] - qa["tri_phu_mon_score"])
        diffs_ky_cat.append(qp["ky_at_cat_mon"] - qa["ky_at_cat_mon"])
        diffs_cc_clean.append(qp["cach_cuc_clean_score"] - qa["cach_cuc_clean_score"])

    bonf_alpha = 0.05 / 4  # 4 chỉ số KM3
    km3_tests = {
        "composite_score": _sign_flip_perm_test(diffs_composite, MC_PERMS, rng),
        "tri_phu_mon_score": _sign_flip_perm_test(diffs_tp_mon, MC_PERMS, rng),
        "ky_at_cat_mon": _sign_flip_perm_test(diffs_ky_cat, MC_PERMS, rng),
        "cach_cuc_clean_score": _sign_flip_perm_test(diffs_cc_clean, MC_PERMS, rng),
    }
    for v in km3_tests.values():
        v["rejected_H0"] = (v["p_two_sided"] < bonf_alpha and v["mean_diff"] > 0)

    # Phân rã insights luôn bắn 100% trong personal_reading.py
    always_on_insights = sorted(k for k, v in personal_insight_hits.items() if v == personal_sample_n)

    elapsed = round(time.perf_counter() - t0, 2)
    payload = {
        "seed": SEED,
        "mc_perms": MC_PERMS,
        "elapsed_seconds": elapsed,
        "km1_space_and_astronomy": {
            "n_timestamps_scanned": n_scan,
            "cuc_distinct_observed": len(cuc_counts),
            "cuc_entropy_bits": _entropy_bits(cuc_counts),
            "cuc_gini": _gini(cuc_counts),
            "theoretical_cuc_hour_space": 18 * 60,
            "cuc_hour_theoretical_bits": round(math.log2(1080), 4),
            "cuc_hour_observed_distinct": len(cuc_hour_counts),
            "cuc_hour_entropy_bits": _entropy_bits(cuc_hour_counts),
            "cuc_hour_gini": _gini(cuc_hour_counts),
            "chabu_vs_zhirun": {
                "disagreement_count": chabu_zhirun_diff,
                "disagreement_rate": round(chabu_zhirun_diff / n_scan, 4),
                "solstice_window_total": chabu_zhirun_solstice_total,
                "solstice_window_diff": chabu_zhirun_solstice_diff,
                "solstice_window_diff_rate": round(chabu_zhirun_solstice_diff / max(1, chabu_zhirun_solstice_total), 4),
            },
            "end_of_month_hour23_bug": {
                "checked": eom_23_checked,
                "failed": eom_23_failed,
            },
            "sxtwl_vs_jpl_de440s": de440s_drift,
        },
        "km2_base_rates_and_bugs": {
            "cach_cuc_board_rates": {
                k: {"count": v, "rate": round(v / n_scan, 4)}
                for k, v in cc_bug_board_hits.most_common()
            },
            "phi_dieu_trat_huyet_bug": {
                "bug_board_count": cc_bug_board_hits.get("Phi Điểu Trật Huyệt", 0),
                "bug_board_rate": round(cc_bug_board_hits.get("Phi Điểu Trật Huyệt", 0) / n_scan, 4),
                "true_mau_only_board_count": cc_true_phi_dieu_boards,
                "true_mau_only_board_rate": round(cc_true_phi_dieu_boards / n_scan, 4),
                "inflation_factor": round(
                    cc_bug_board_hits.get("Phi Điểu Trật Huyệt", 0) / max(1, cc_true_phi_dieu_boards), 2
                ),
                "breakdown_by_dia_can": dict(phi_dieu_by_dia.most_common()),
            },
            "personal_reading_hardcoded_leakage": {
                "sample_size": personal_sample_n,
                "always_100pct_insights": always_on_insights,
                "always_100pct_count": len(always_on_insights),
                "all_insight_rates": {
                    k: round(v / personal_sample_n, 4)
                    for k, v in personal_insight_hits.most_common()
                },
            },
        },
        "km3_historical_n100_blind_test": {
            "cohort_size": len(HISTORICAL_COHORT_100),
            "mc_perms": MC_PERMS,
            "bonferroni_alpha": bonf_alpha,
            "tests": km3_tests,
        },
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {elapsed}s -> {OUT_PATH}")
    print("KM1 distinct cuc_hour:", len(cuc_hour_counts), "H=", payload["km1_space_and_astronomy"]["cuc_hour_entropy_bits"],
          "chabu!=zhirun:", payload["km1_space_and_astronomy"]["chabu_vs_zhirun"]["disagreement_rate"],
          "eom_23_failed:", eom_23_failed, "/", eom_23_checked)
    print("KM1 sxtwl vs DE440s mean_abs_sec:", de440s_drift["mean_abs_drift_seconds"],
          "max:", de440s_drift["max_abs_drift"])
    print("KM2 Phi Dieu bug:", payload["km2_base_rates_and_bugs"]["phi_dieu_trat_huyet_bug"]["bug_board_rate"],
          "true:", payload["km2_base_rates_and_bugs"]["phi_dieu_trat_huyet_bug"]["true_mau_only_board_rate"],
          "factor:", payload["km2_base_rates_and_bugs"]["phi_dieu_trat_huyet_bug"]["inflation_factor"])
    print("KM2 always-on insights:", always_on_insights)
    print("KM3 composite p:", km3_tests["composite_score"]["p_two_sided"])


if __name__ == "__main__":
    main()
