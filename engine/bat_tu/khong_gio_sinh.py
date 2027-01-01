"""Bộ đánh giá Lõi Bất Biến 12 Canh Giờ cho trường hợp không nhớ giờ sinh.

Thay vì gán mặc định `12:00 Ngọ` (khiến sai ~50,06% Dụng thần Bát Tự và ~89,80%
quẻ Tiên Thiên Hà Lạc trên lịch 150 năm 1900–2049), mô-đun này quét trọn 12 canh giờ
(`Tý..Hợi`) của ngày sinh dương lịch để tách rõ:
  1. **Lõi bất biến**: các trụ Năm/Tháng/Ngày (tự cảnh báo nếu ngày sinh rơi đúng
     ngày giao tiết khí), Nạp Âm năm/ngày, hành Điều hầu đầu bảng, Thần sát giao chung.
  2. **Phân bố & độ bất định (`entropy_bits`)**: xác suất xuất hiện, giá trị chiếm đa số
     và entropy Shannon cho Dụng thần, Vượng/Nhược, quẻ Tiên Thiên / Hậu Thiên Hà Lạc,
     hào Nguyên Đường và bậc Mệnh Hợp Cách.

Paradigm guard (Iron Rule #4/#6/#8): đọc đồng dạng cấu trúc, không gán nhãn tĩnh khi
giờ sinh chưa xác định.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .cast import cast_bat_tu
from .chi_gio_plain import chi_gio_plain_pair
from .compatibility import NAP_AM_MAP
from .ngu_hanh_plain import ngu_hanh_plain_pair

CANH_GIO_12: tuple[tuple[str, str], ...] = (
    ("Tý", "00:30"),
    ("Sửu", "02:00"),
    ("Dần", "04:00"),
    ("Mão", "06:00"),
    ("Thìn", "08:00"),
    ("Tỵ", "10:00"),
    ("Ngọ", "12:00"),
    ("Mùi", "14:00"),
    ("Thân", "16:00"),
    ("Dậu", "18:00"),
    ("Tuất", "20:00"),
    ("Hợi", "22:00"),
)

LATE_TY_SLOT: tuple[str, str] = ("Tý_đêm", "23:30")

NAIVE_NOON_ERROR_BENCHMARK = {
    "dung_than_error_rate": 0.5006,
    "ha_lac_tien_thien_error_rate": 0.8980,
    "ha_lac_hau_thien_error_rate": 0.9067,
    "source": "Quét lịch JPL DE440s 150 năm (1900–2049), Đợt 4 TN12–TN13",
}


def _shannon_entropy_bits(counts: Counter[str] | dict[str, int]) -> float:
    """Tính entropy Shannon theo đơn vị bit: -Σ p_i log2(p_i)."""
    total = sum(counts.values())
    if total <= 0:
        return 0.0
    h = 0.0
    for c in counts.values():
        if c > 0:
            p = c / total
            h -= p * math.log2(p)
    return round(h, 4)


def _summarize_distribution(values: list[str]) -> dict:
    """Tóm tắt phân bố rời rạc: counts, probabilities, modal_value, modal_share, entropy_bits."""
    counts = Counter(values)
    total = len(values) or 1
    modal_value, modal_count = counts.most_common(1)[0] if counts else ("", 0)
    probs = {k: round(v / total, 4) for k, v in counts.most_common()}
    return {
        "counts": dict(counts.most_common()),
        "probabilities": probs,
        "modal_value": modal_value,
        "modal_share": round(modal_count / total, 4),
        "n_unique": len(counts),
        "is_invariant": len(counts) == 1,
        "entropy_bits": _shannon_entropy_bits(counts),
    }


def _pillar_str(pillar: dict) -> str:
    return f"{pillar['stem']} {pillar['branch']}"


def _pillar_nap_am(pillar: dict) -> str:
    return NAP_AM_MAP.get((pillar["stem"], pillar["branch"]), "unknown")


def _clock_to_aware(dt_iso: str, tz_str: str) -> datetime:
    """Quy đổi giờ đồng hồ sang `datetime` có múi giờ khớp tuyệt đối `doi_gio.gio_chuan` (ADR-0040)."""
    from core import doi_gio

    adj = doi_gio.gio_chuan(dt_iso, tz_str)
    dt = datetime.fromisoformat(adj.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZoneInfo(doi_gio.mui_dung(dt, tz_str)))
    return dt


def danh_gia_khong_gio_sinh(
    birth_date_iso: str,
    *,
    gender: str = "nam",
    timezone: str = "Asia/Ho_Chi_Minh",
    include_late_ty_2330: bool = False,
    include_ha_lac: bool = True,
) -> dict:
    """Quét 12 canh giờ (`Tý..Hợi`) để rút Lõi Bất Biến & phân bố độ bất định."""
    if not isinstance(gender, str):
        raise ValueError("gender must be 'nam' or 'nữ'")
    gender = unicodedata.normalize("NFC", gender).strip().casefold()
    if gender not in ("nam", "nữ"):
        raise ValueError("gender must be 'nam' or 'nữ'")
    day_str = birth_date_iso.strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day_str):
        raise ValueError(f"birth_date_iso phải dạng YYYY-MM-DD, nhận: {birth_date_iso!r}")
    parsed_day = date.fromisoformat(day_str)
    if parsed_day.year < 2 or parsed_day.year > 9998:
        raise ValueError(f"Năm sinh ngoài phạm vi hỗ trợ (0002–9998): {parsed_day.year}")
    try:
        day_start = _clock_to_aware(f"{day_str}T00:00:00", timezone)
        day_end = _clock_to_aware(f"{day_str}T23:59:59", timezone) + timedelta(seconds=1)
    except (ZoneInfoNotFoundError, ValueError, KeyError, OverflowError) as exc:
        raise ValueError(f"Múi giờ không hợp lệ: {timezone!r}") from exc

    slots = list(CANH_GIO_12)
    if include_late_ty_2330:
        slots.append(LATE_TY_SLOT)

    ha_lac_cast = None
    if include_ha_lac:
        from engine.ha_lac.cast import cast_ha_lac as _cast_ha_lac
        ha_lac_cast = _cast_ha_lac

    year_vals: list[str] = []
    month_vals: list[str] = []
    day_vals: list[str] = []
    year_na_vals: list[str] = []
    day_na_vals: list[str] = []
    dieu_hau_vals: list[str] = []
    than_sat_sets: list[set[str]] = []

    dung_than_vals: list[str] = []
    vuong_nhuoc_vals: list[str] = []
    cach_cuc_vals: list[str] = []

    tt_quai_vals: list[str] = []
    ht_quai_vals: list[str] = []
    nd_tien_vals: list[str] = []
    mhc_grade_vals: list[str] = []

    hourly_details: list[dict] = []
    noon_ngo_dt: str | None = None

    for chi_gio, time_local in slots:
        dt_iso = f"{day_str}T{time_local}:00"
        bt = cast_bat_tu(birth_datetime_local=dt_iso, timezone=timezone, gender=gender)
        pillars = bt["tu_tru"]["pillars"]

        y_s = _pillar_str(pillars["year"])
        m_s = _pillar_str(pillars["month"])
        d_s = _pillar_str(pillars["day"])
        h_s = _pillar_str(pillars["hour"])
        year_vals.append(y_s)
        month_vals.append(m_s)
        day_vals.append(d_s)
        year_na_vals.append(_pillar_nap_am(pillars["year"]))
        day_na_vals.append(_pillar_nap_am(pillars["day"]))

        dh_el = ((bt["dung_than"].get("dieu_hau") or {}).get("hanh_dau")) or "unknown"
        dieu_hau_vals.append(dh_el)

        ts_names = {item["name"] for item in (bt.get("than_sat") or []) if item.get("name")}
        than_sat_sets.append(ts_names)

        dt_el = bt["dung_than"]["dung_than_element"]
        vn_tag = bt["ngu_hanh"]["day_master_assessment"]["strength_tag"]
        cc_name = bt["cach_cuc"].get("cach_name") or bt["cach_cuc"].get("cach_cuc_label") or "unknown"
        dung_than_vals.append(dt_el)
        vuong_nhuoc_vals.append(vn_tag)
        cach_cuc_vals.append(cc_name)
        if chi_gio == "Ngọ":
            noon_ngo_dt = dt_el

        row: dict = {
            "chi_gio": chi_gio,
            "time_local": time_local,
            "hour_pillar": h_s,
            "strength_tag": vn_tag,
            "dung_than_element": dt_el,
            "dieu_hau_hanh_dau": dh_el,
            "cach_cuc": cc_name,
        }
        cg_lookup = "Tý" if chi_gio == "Tý_đêm" else chi_gio
        cg_plain = chi_gio_plain_pair(cg_lookup)
        if cg_plain is not None:
            row["chi_gio_plain"] = cg_plain
        if ha_lac_cast is not None:
            hl = ha_lac_cast(
                birth_datetime_local=dt_iso,
                timezone=timezone,
                gender=gender,
                birth_hour_known=False,
            )
            tt_name = hl["tien_thien_quai"]["name_vi"]
            ht_name = hl["hau_thien_quai"]["name_vi"]
            nd_line = str(hl["tien_thien_quai"]["nguyen_duong_line"])
            mhc = hl.get("menh_hop_cach") or {}
            mhc_grade = mhc.get("grade") or "unknown"
            tt_quai_vals.append(tt_name)
            ht_quai_vals.append(ht_name)
            nd_tien_vals.append(nd_line)
            mhc_grade_vals.append(mhc_grade)
            row.update({
                "tien_thien_quai": tt_name,
                "hau_thien_quai": ht_name,
                "nguyen_duong_tien": int(nd_line),
                "menh_hop_cach_score": mhc.get("score"),
                "menh_hop_cach_grade": mhc_grade,
            })
        hourly_details.append(row)

    invariant_than_sat = sorted(set.intersection(*than_sat_sets)) if than_sat_sets else []
    dt_dist = _summarize_distribution(dung_than_vals)
    dt_dist["modal_element"] = dt_dist["modal_value"]
    dt_dist["noon_ngo_element"] = noon_ngo_dt
    dt_dist["noon_ngo_matches_modal"] = (noon_ngo_dt == dt_dist["modal_value"])

    vn_dist = _summarize_distribution(vuong_nhuoc_vals)
    vn_dist["modal_tag"] = vn_dist["modal_value"]

    cc_dist = _summarize_distribution(cach_cuc_vals)

    dh_unique = sorted(set(dieu_hau_vals))
    year_unique = sorted(set(year_vals))
    month_unique = sorted(set(month_vals))
    day_unique = sorted(set(day_vals))

    # Kiểm chính xác trọn ngày [00:00:00, 24:00:00) qua cùng cửa `doi_gio.gio_chuan` với `cast_bat_tu`.
    from core.tiet_khi import LAP_XUAN, tiet_khi_trong_nam
    birth_year_int = parsed_day.year
    exact_jie_transition_in_day = False
    exact_lap_xuan_in_day = False
    try:
        for yr_check in (birth_year_int - 1, birth_year_int, birth_year_int + 1):
            for so_tiet, dt_tiet in tiet_khi_trong_nam(yr_check):
                if so_tiet % 2 == 1 and day_start <= dt_tiet < day_end:
                    exact_jie_transition_in_day = True
                    if so_tiet == LAP_XUAN:
                        exact_lap_xuan_in_day = True
    except (ValueError, OverflowError) as exc:
        raise ValueError(f"Không thể tính tiết khí cho ngày {day_str!r}: {exc}") from exc

    result = {
        "birth_date": day_str,
        "gender": gender,
        "timezone": timezone,
        "n_hours_scanned": len(slots),
        "invariant_pillars": {
            "year": {
                "is_invariant": len(year_unique) == 1 and not exact_lap_xuan_in_day,
                "lap_xuan_transition_in_day": exact_lap_xuan_in_day,
                "values": year_unique,
            },
            "month": {
                "is_invariant": len(month_unique) == 1 and not exact_jie_transition_in_day,
                "month_solar_term_transition_in_day": (len(month_unique) > 1) or exact_jie_transition_in_day,
                "exact_jie_transition_in_day": exact_jie_transition_in_day,
                "values": month_unique,
            },
            "day": {"is_invariant": len(day_unique) == 1, "values": day_unique},
            "year_nap_am": sorted(set(year_na_vals)),
            "year_nap_am_hanh_plain": [p for n in sorted(set(year_na_vals)) if (p := ngu_hanh_plain_pair(n)) is not None],
            "day_nap_am": sorted(set(day_na_vals)),
            "day_nap_am_hanh_plain": [p for n in sorted(set(day_na_vals)) if (p := ngu_hanh_plain_pair(n)) is not None],
            "dieu_hau_hanh_dau": {
                "is_invariant": len(dh_unique) == 1,
                "values": dh_unique,
            },
            "invariant_than_sat": invariant_than_sat,
        },
        "dung_than_distribution": dt_dist,
        "vuong_nhuoc_distribution": vn_dist,
        "cach_cuc_distribution": cc_dist,
        "hourly_details": hourly_details,
        "naive_noon_warning": (
            "Không tự động gán giờ mặc định 12:00 Ngọ khi khách không nhớ giờ sinh: "
            f"đo thực nghiệm 150 năm cho thấy giờ Ngọ sai {NAIVE_NOON_ERROR_BENCHMARK['dung_than_error_rate']*100:.2f}% "
            f"Dụng thần và {NAIVE_NOON_ERROR_BENCHMARK['ha_lac_tien_thien_error_rate']*100:.2f}% "
            "quẻ Tiên Thiên Hà Lạc."
        ),
        "naive_noon_benchmark": NAIVE_NOON_ERROR_BENCHMARK,
        "paradigm_guard": (
            "Đọc đồng dạng, không đoán định mệnh. Khi thiếu giờ sinh, "
            "chỉ trình bày Lõi Bất Biến và phân bố xác suất qua 12 canh giờ."
        ),
    }

    if include_ha_lac:
        tt_dist = _summarize_distribution(tt_quai_vals)
        ht_dist = _summarize_distribution(ht_quai_vals)
        nd_dist = _summarize_distribution(nd_tien_vals)
        mhc_dist = _summarize_distribution(mhc_grade_vals)
        result["ha_lac_distribution"] = {
            "tien_thien_quai": tt_dist,
            "hau_thien_quai": ht_dist,
            "nguyen_duong_tien": nd_dist,
            "menh_hop_cach_grade": mhc_dist,
            "recommend_hide_single_hexagram": not tt_dist["is_invariant"],
        }

    return result
