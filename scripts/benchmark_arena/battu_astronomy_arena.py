"""Đấu trường đối sánh tự động: Bát Tự / Lục Hào / Kỳ Môn ↔ `sxtwl` + `JPL DE440s` + chuẩn thị trường.

Bảo mật Zero-PII: chỉ sử dụng nhãn ca biên tổng hợp `case_early_zi_mang_chung_1988`
(`1988-06-05T23:30:00`, nam, múi giờ `Asia/Ho_Chi_Minh`). Không chứa tên thật hay email.

Chạy CLI in báo cáo JSON tái lập:
    PYTHONPATH=. .venv/bin/python3 scripts/benchmark_arena/battu_astronomy_arena.py
"""
from __future__ import annotations

import json
import math
import random
import sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

CASE_ID = "case_early_zi_mang_chung_1988"
CASE_ISO = "1988-06-05T23:30:00"
CASE_TZ = "Asia/Ho_Chi_Minh"
CASE_GENDER = "nam"

STEMS: tuple[str, ...] = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES: tuple[str, ...] = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
# Ngũ Thử Độn: can giờ Tý (0) suy từ can ngày (`day_stem_idx % 5 * 2`).
_ZI_HOUR_STEM_BY_DAY_STEM: dict[int, int] = {i: (i % 5) * 2 for i in range(10)}


def _gz_str(tg: int, dz: int) -> str:
    return f"{STEMS[tg % 10]} {BRANCHES[dz % 12]}"


def benchmark_jpl_de440s_vs_sxtwl(year: int = 1988) -> dict[str, Any]:
    """Đối chiếu trực tiếp thời điểm tiết khí `core.tiet_khi` với ephemeris thật `JPL DE440s`."""
    from core.tiet_khi import tiet_khi_trong_nam
    from skyfield.api import load
    from skyfield.framelib import ecliptic_frame

    eph_path = _ROOT / "data" / "ephemeris" / "de440s.bsp"
    if not eph_path.exists():
        return {"available": False, "reason": "Thiếu data/ephemeris/de440s.bsp"}

    ts = load.timescale()
    eph = load(str(eph_path))
    earth, sun = eph["earth"], eph["sun"]
    vn = timezone(timedelta(hours=7))

    rows: list[dict[str, Any]] = []
    max_abs_err_arcsec = 0.0
    for so_tiet, dt in tiet_khi_trong_nam(year):
        if so_tiet in (3, 10, 11, 12, 23):  # Lập Xuân, Tiểu Mãn, Mang Chủng, Hạ Chí, Đại Tuyết
            t = ts.from_datetime(dt.astimezone(timezone.utc))
            _lat, lon, _dist = earth.at(t).observe(sun).apparent().frame_latlon(ecliptic_frame)
            expected_lon = (270.0 + so_tiet * 15.0) % 360.0
            diff_deg = (lon.degrees - expected_lon + 180.0) % 360.0 - 180.0
            err_arcsec = round(abs(diff_deg) * 3600.0, 3)
            max_abs_err_arcsec = max(max_abs_err_arcsec, err_arcsec)
            rows.append({
                "so_tiet": so_tiet,
                "local_vn_iso": dt.astimezone(vn).isoformat(),
                "expected_ecliptic_lon_deg": expected_lon,
                "jpl_de440s_lon_deg": round(float(lon.degrees), 6),
                "abs_error_arcsec": err_arcsec,
            })
    return {
        "available": True,
        "year": year,
        "ephemeris_file": "de440s.bsp",
        "max_abs_error_arcsec": round(max_abs_err_arcsec, 3),
        "samples": rows,
    }


def benchmark_early_zi_conventions() -> dict[str, Any]:
    """Đối sánh `case_early_zi_mang_chung_1988` (23:30) qua `sxtwl`, `yi-chronos`, Lục Hào, Kỳ Môn."""
    import sxtwl
    from engine.bat_tu import cast_bat_tu
    from engine.ky_mon.cast import cast as cast_ky_mon
    from engine.luc_hao.cast import cast_luc_hao
    from engine.luc_hao.casting import InteractionSignal

    d5 = sxtwl.fromSolar(1988, 6, 5)
    d6 = sxtwl.fromSolar(1988, 6, 6)
    d7 = sxtwl.fromSolar(1988, 6, 7)

    # 1. Động cơ yi-chronos (chuẩn sxtwl_zao_zi)
    bt = cast_bat_tu(birth_datetime_local=CASE_ISO, timezone=CASE_TZ, gender=CASE_GENDER)
    bt_pillars = {k: f"{v['stem']} {v['branch']}" for k, v in bt["tu_tru"]["pillars"].items()}

    # 2. So sánh 3 quy ước Dạ Tý / Sang ngày
    # - Dạ Tý giữ trụ ngày cũ (Tân Mão): Can giờ theo Ngũ Thử Độn Tân (Mậu Tý) hoặc cuộn sớm (Canh Tý)
    # - Chuẩn yi-chronos / sxtwl_zao_zi (06/06): Nhâm Thìn / Canh Tý (nhất quán Ngũ Thử Độn với Nhâm)
    # - Trượt cộng kép thị trường (07/06, lệch +24h): Quý Tỵ / Nhâm Tý
    conventions = {
        "da_ty_giu_ngay_cu": {
            "pillars": {
                "year": _gz_str(d5.getYearGZ().tg, d5.getYearGZ().dz),
                "month": _gz_str(d5.getMonthGZ().tg, d5.getMonthGZ().dz),
                "day": _gz_str(d5.getDayGZ().tg, d5.getDayGZ().dz),
                "hour_ngu_thu_don_tan": _gz_str(_ZI_HOUR_STEM_BY_DAY_STEM[d5.getDayGZ().tg], 0),
                "hour_cuon_som_nham": _gz_str(_ZI_HOUR_STEM_BY_DAY_STEM[d6.getDayGZ().tg], 0),
            },
            "note": "Trường phái Dạ Tý giữ ngày cũ (Tân Mão); nếu ghép Canh Tý là pha trộn Can ngày sau.",
        },
        "yi_chronos_sxtwl_zao_zi": {
            "pillars": bt_pillars,
            "matches_sxtwl_next_day": bt_pillars["day"] == _gz_str(d6.getDayGZ().tg, d6.getDayGZ().dz),
            "matches_ngu_thu_don": bt_pillars["hour"] == _gz_str(_ZI_HOUR_STEM_BY_DAY_STEM[d6.getDayGZ().tg], 0),
            "note": "Chuẩn duy nhất nội bộ yi-chronos: cuộn sang 1988-06-06 tại 23:00 → Nhâm Thìn / Canh Tý.",
        },
        "thi_truong_cong_kep_plus_24h": {
            "pillars": {
                "year": _gz_str(d7.getYearGZ().tg, d7.getYearGZ().dz),
                "month": _gz_str(d7.getMonthGZ().tg, d7.getMonthGZ().dz),
                "day": _gz_str(d7.getDayGZ().tg, d7.getDayGZ().dz),
                "hour": _gz_str(_ZI_HOUR_STEM_BY_DAY_STEM[d7.getDayGZ().tg], 0),
            },
            "note": "Biến thể Quý Tỵ / Nhâm Tý ứng với 1988-06-06T23:30:00 (cộng kép +24h so với Dạ Tý gốc).",
        },
    }

    # 3. Đối chiếu cùng khoảnh khắc sang Lục Hào & Kỳ Môn
    lh = cast_luc_hao(
        datetime_local=CASE_ISO,
        timezone=CASE_TZ,
        question_text="arena_check",
        interaction=InteractionSignal(
            hold_duration_ms=250,
            move_event_count=5,
            path_length_px=42.0,
            release_timestamp_ms=1700000000,
        ),
    )
    km = cast_ky_mon(year=1988, month=6, day=5, hour=23, minute=30, method="chabu")
    lh_cal = lh["calendar_checks"]
    km_tt = km["tu_tru"]
    km_pillars = {
        k: f"{km_tt[k]['can']['vn']} {km_tt[k]['chi']['vn']}"
        for k in ("year", "month", "day", "hour")
    }

    return {
        "case_id": CASE_ID,
        "input_iso": CASE_ISO,
        "timezone": CASE_TZ,
        "gender": CASE_GENDER,
        "conventions": conventions,
        "cross_engine_pillars": {
            "bat_tu_pillars": bt_pillars,
            "luc_hao_month_day": [lh_cal["month_ganzhi"], lh_cal["day_ganzhi"]],
            "ky_mon_pillars": km_pillars,
            "ky_mon_tiet_khi": km["tiet_khi_vn"],
        },
        "bat_tu_day_synced_with_luc_hao": bt_pillars["day"] == lh_cal["day_ganzhi"],
        "bat_tu_month_synced_with_luc_hao": bt_pillars["month"] == lh_cal["month_ganzhi"],
        "bat_tu_all_4_synced_with_ky_mon": bt_pillars == km_pillars,
    }


def _extract_feature_tokens(bt_state: dict[str, Any]) -> set[str]:
    """Trích tập đặc trưng rời rạc thật của lá Bát Tự để đo độ đặc hiệu (Specificity)."""
    p = bt_state["tu_tru"]["pillars"]
    dm = bt_state["tu_tru"]["day_master"]
    nh = bt_state["ngu_hanh"]["day_master_assessment"]
    pct = float(nh.get("ty_le_phe_minh") or 0.0)
    pct_bucket = "cuc_nhuoc" if pct < 25 else ("nhuoc" if pct < 40 else ("can" if pct <= 55 else ("vuong" if pct < 80 else "cuc_vuong")))
    tokens = {
        f"dm:{dm['stem']}",
        f"month:{p['month']['branch']}",
        f"day:{p['day']['stem']}_{p['day']['branch']}",
        f"hour:{p['hour']['branch']}",
        f"strength:{pct_bucket}",
        f"dung_than:{bt_state.get('dung_than', {}).get('dung_than_element', 'none')}",
        f"cach_cuc:{(bt_state.get('cach_cuc') or {}).get('cach_name') or 'none'}",
    }
    return tokens


def measure_specificity_vs_barnum(n_random: int = 100, seed: int = 20270301) -> dict[str, Any]:
    """Đo `Specificity Score` (0..100) của `case_early_zi_mang_chung_1988` so với 100 lá ngẫu nhiên + văn mẫu Barnum."""
    from engine.bat_tu import cast_bat_tu

    rng = random.Random(seed)
    base_bt = cast_bat_tu(birth_datetime_local=CASE_ISO, timezone=CASE_TZ, gender=CASE_GENDER)
    base_tokens = _extract_feature_tokens(base_bt)

    d0 = date(1955, 1, 1)
    all_sets: list[set[str]] = []
    df: Counter[str] = Counter()
    for _ in range(n_random):
        d = d0 + timedelta(days=rng.randint(0, 22_000))
        hr = rng.randint(0, 23)
        g = rng.choice(("nam", "nữ"))
        bt = cast_bat_tu(birth_datetime_local=f"{d.isoformat()}T{hr:02d}:30:00", timezone=CASE_TZ, gender=g)
        toks = _extract_feature_tokens(bt)
        all_sets.append(toks)
        for t in toks:
            df[t] += 1

    # IDF chuẩn hóa: token xuất hiện ở 100% lá (Barnum) → idf = 0; token hiếm → idf cao.
    def _specificity(toks: set[str]) -> float:
        if not toks:
            return 0.0
        denom = math.log(n_random + 1)
        vals = [math.log((n_random + 1) / (df[t] + 1)) / denom for t in toks]
        return round(100.0 * sum(vals) / len(vals), 2)

    # Văn mẫu Barnum giả định: 1 câu chung chung đúng cho 100/100 lá → df = n_random → Specificity = 0.0
    barnum_score = 0.0
    case_spec = _specificity(base_tokens)
    rand_specs = [_specificity(s) for s in all_sets]
    mean_rand_spec = round(sum(rand_specs) / len(rand_specs), 2)

    # Jaccard khác biệt trung bình giữa ca biên và 100 lá ngẫu nhiên (càng cao = càng ít na ná)
    jacc_dists = [
        1.0 - (len(base_tokens & s) / max(1, len(base_tokens | s)))
        for s in all_sets
    ]
    mean_jaccard_dist = round(sum(jacc_dists) / len(jacc_dists), 4)

    return {
        "case_id": CASE_ID,
        "n_random_baseline": n_random,
        "seed": seed,
        "barnum_generic_score": barnum_score,
        "case_specificity_score": case_spec,
        "random_baseline_mean_specificity": mean_rand_spec,
        "specificity_gain_over_barnum": round(case_spec - barnum_score, 2),
        "mean_jaccard_distance_vs_random_100": mean_jaccard_dist,
        "case_feature_count": len(base_tokens),
        "case_features": sorted(base_tokens),
    }


def run_arena(n_random: int = 100) -> dict[str, Any]:
    return {
        "case_id": CASE_ID,
        "zero_pii": True,
        "jpl_de440s_vs_sxtwl": benchmark_jpl_de440s_vs_sxtwl(1988),
        "early_zi_conventions": benchmark_early_zi_conventions(),
        "specificity_vs_barnum": measure_specificity_vs_barnum(n_random=n_random),
    }


def main() -> None:
    report = run_arena(n_random=100)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
