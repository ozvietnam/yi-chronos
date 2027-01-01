# -*- coding: utf-8 -*-
"""Gói Nghiệp Vụ Đón Tết Nguyên Đán — Xuất Hành · Khai Trương · Mở Hàng · Gieo Quẻ Đầu Xuân (`0-LLM`).

Nguồn `PUBLIC-DOMAIN`:
- *Hiệp Kỷ Biện Phương Thư* & *Ngọc Hạp Ký* (hướng Hỷ Thần / Tài Thần, 12 canh giờ Hoàng Đạo,
  12 Kiến Trừ, 28 Tú, cờ kỵ dân gian) tái dùng trực tiếp từ `engine.phong_thuy.trach_nhat`.
- *Mai Hoa Dịch Số* (Niên–Nguyệt–Nhật–Thời khởi lệ) tái dùng trực tiếp từ `engine.yi_wiki.cast`.
- *Bát Trạch Minh Cảnh* & *Huyền Không Phi Tinh* năm mới tái dùng từ `engine.phong_thuy`.

Rào chắn nhận thức (`ADR-0002`, `ADR-0040`, Iron Rule #4/#6/#8):
- Tách rõ quy luật thiên văn/toán chu kỳ (`TIER_A_DERIVABLE`: ngày âm sxtwl, đúng 6/12 giờ Hoàng Đạo = 50%)
  khỏi quy ước văn hóa truyền thống (`TIER_C_HERITAGE_CONSENSUS`).
- Không phán định tốt/xấu tuyệt đối; không lưu dữ liệu cá nhân (Zero-PII); không gọi LLM trả phí.
"""
from __future__ import annotations

import math
import unicodedata
from datetime import date, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from core import doi_gio
from engine.phong_thuy.bat_trach import evaluate_bat_trach
from engine.phong_thuy.hac_than import lookup_hac_than
from engine.phong_thuy.lac_thu_phi_tinh import phi_tinh_chart
from engine.phong_thuy.trach_nhat import (
    BRANCHES,
    HOANG_HAC_12,
    _THANH_LONG_START_BY_MONTH_BRANCH,
    _parse_iso_date,
    analyze_trach_nhat_day,
)
from engine.yi_wiki.cast import cast_by_time

# Hướng Hỷ Thần & Tài Thần theo Thiên Can ngày (PUBLIC-DOMAIN):
# - `hy_than`: chuẩn *Hiệp Kỷ Biện Phương Thư* (甲己在艮乙庚乾，丙辛坤位喜神安，丁壬只在离宫坐，戊癸原来在巽间).
# - `tai_than`: ghi rõ theo dị bản *Lịch Vạn Sự* Việt Nam (khác dị bản *Ngọc Hạp Ký* Hán: 甲乙东北、丙丁西南、戊己正北、庚辛正东、壬癸正南).
# - Không đặt `hac_than` vào bảng 10 can vì *Hạc Thần* (鹤神) an theo chu kỳ 60 Hoa Giáp, không phải 10 can.
HY_TAI_THAN_BY_DAY_STEM: dict[str, dict[str, str]] = {
    "Giáp": {"hy_than": "Đông Bắc", "tai_than": "Đông Nam"},
    "Ất": {"hy_than": "Tây Bắc", "tai_than": "Đông Nam"},
    "Bính": {"hy_than": "Tây Nam", "tai_than": "Chính Đông"},
    "Đinh": {"hy_than": "Chính Nam", "tai_than": "Chính Đông"},
    "Mậu": {"hy_than": "Đông Nam", "tai_than": "Chính Bắc"},
    "Kỷ": {"hy_than": "Đông Bắc", "tai_than": "Chính Nam"},
    "Canh": {"hy_than": "Tây Bắc", "tai_than": "Tây Nam"},
    "Tân": {"hy_than": "Tây Nam", "tai_than": "Tây Nam"},
    "Nhâm": {"hy_than": "Chính Nam", "tai_than": "Chính Tây"},
    "Quý": {"hy_than": "Đông Nam", "tai_than": "Tây Bắc"},
}
TAI_THAN_VARIANT_NOTE_VI = (
    "Hỷ Thần theo *Hiệp Kỷ Biện Phương Thư*; Tài Thần dùng dị bản *Lịch Vạn Sự* Việt Nam "
    "(bản *Ngọc Hạp Ký* Hán có khác biệt: Giáp/Ất Đông Bắc, Bính/Đinh Tây Nam, Mậu/Kỷ Chính Bắc, "
    "Canh/Tân Chính Đông, Nhâm/Quý Chính Nam)."
)

# Khung giờ 2 tiếng chuẩn của 12 địa chi (0=Tý .. 11=Hợi)
HOUR_RANGES_12: tuple[str, ...] = (
    "23:00–00:59",
    "01:00–02:59",
    "03:00–04:59",
    "05:00–06:59",
    "07:00–08:59",
    "09:00–10:59",
    "11:00–12:59",
    "13:00–14:59",
    "15:00–16:59",
    "17:00–18:59",
    "19:00–20:59",
    "21:00–22:59",
)

# Ngũ hành 8 quẻ đơn (Mai Hoa) — +1 = sinh, +2 = khắc
_TRIGRAM_ELEMENT: dict[str, int] = {
    "Chấn": 0, "Tốn": 0,   # Mộc
    "Ly": 1,               # Hỏa
    "Cấn": 2, "Khôn": 2,   # Thổ
    "Càn": 3, "Đoài": 3,   # Kim
    "Khảm": 4,             # Thủy
}

# 3 mục đích phổ biến dịp Tết Nguyên Đán
PURPOSE_PROFILES: dict[str, dict[str, Any]] = {
    "xuat_hanh": {
        "label_vi": "Xuất hành đầu xuân",
        "good_truc": frozenset({"Khai", "Thành", "Mãn", "Kiến", "Trừ", "Định"}),
        "avoid_truc": frozenset({"Bế", "Phá", "Nguy"}),
        "priority_dir": "hy_than",
        "note_vi": "Ưu tiên giờ Hoàng Đạo sáng sớm/đầu ngày và hướng Hỷ Thần hoặc Tài Thần thông thoáng.",
    },
    "khai_truong": {
        "label_vi": "Khai trương đầu năm",
        "good_truc": frozenset({"Khai", "Thành", "Mãn", "Định"}),
        "avoid_truc": frozenset({"Bế", "Phá", "Nguy"}),
        "priority_dir": "tai_than",
        "note_vi": "Ưu tiên ngày không dính cờ kỵ, giờ Hoàng Đạo và đối chiếu hướng cửa chính hợp Bát Trạch.",
    },
    "mo_hang": {
        "label_vi": "Mở hàng lấy vía",
        "good_truc": frozenset({"Khai", "Thành", "Thu", "Mãn"}),
        "avoid_truc": frozenset({"Bế", "Phá"}),
        "priority_dir": "tai_than",
        "note_vi": "Ưu tiên gọn nhẹ, người mở hàng vui vẻ/không xung chi ngày, đặt lịch giao dịch thuận tiện.",
    },
}

_MIN_WILSON_N = 30
_WILSON_Z = 1.959963984540054


def _wilson_95_pct(hits: int, n: int) -> tuple[float | None, float | None, float | None]:
    """Trả `(pct, low, high)` chuẩn Wilson 95%; fail-closed `(None, None, None)` khi `n < 30`."""
    if n < _MIN_WILSON_N or hits < 0 or hits > n:
        return None, None, None
    p = hits / n
    z2 = _WILSON_Z * _WILSON_Z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    margin = (_WILSON_Z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    r = lambda x: math.floor(max(0.0, min(1.0, x)) * 10000.0 + 0.5) / 100.0
    return r(p), r(center - margin), r(center + margin)


def _the_dung_relation(e_the: int, e_dung: int) -> tuple[str, str]:
    d = (e_the - e_dung) % 5
    if d == 0:
        return "TY_HOA", "Tỷ hòa — nền đồng điệu, dễ phối hợp bước đầu."
    if d == 1:
        return "DUNG_SINH_THE", "Dụng sinh Thể — thuận lực hỗ trợ từ bối cảnh ngoài."
    if d == 2:
        return "DUNG_KHAC_THE", "Dụng khắc Thể — ngoại cảnh có sức ép, nên đi chậm và kiểm biên rủi ro."
    if d == 3:
        return "THE_KHAC_DUNG", "Thể khắc Dụng — chủ thể đủ lực xoay xở nhưng cần chủ động kiên nhẫn."
    return "THE_SINH_DUNG", "Thể sinh Dụng — hao lực đầu tư ra ngoài, cần dự phòng nguồn hồi phục."


_BRANCH_NORM_MAP: dict[str, str] = {
    unicodedata.normalize("NFC", b).casefold(): b for b in BRANCHES
}
_BRANCH_NORM_MAP["tị"] = "Tỵ"


def _normalize_branch_vi(raw: str) -> str:
    s = unicodedata.normalize("NFC", raw or "").strip().casefold()
    return _BRANCH_NORM_MAP.get(s, raw)


def get_auspicious_hours_for_day(day_branch: str) -> list[dict[str, Any]]:
    """Tính đủ 12 canh giờ Hoàng Đạo / Hắc Đạo theo địa chi ngày (bất biến đúng 6/12 = 50%)."""
    norm_branch = _normalize_branch_vi(day_branch)
    if norm_branch not in BRANCHES:
        raise ValueError(f"Địa chi ngày không hợp lệ: {day_branch!r}")
    b_idx = BRANCHES.index(norm_branch)
    # Thanh Long khởi theo cặp chi lục hợp (khớp bảng *Ngọc Hạp Ký* & `trach_nhat.py`)
    tl_start = _THANH_LONG_START_BY_MONTH_BRANCH[b_idx]
    out: list[dict[str, Any]] = []
    for h_idx, h_branch in enumerate(BRANCHES):
        ten, is_hd = HOANG_HAC_12[(h_idx - tl_start) % 12]
        out.append({
            "hour_index": h_idx,
            "branch": h_branch,
            "time_range": HOUR_RANGES_12[h_idx],
            "than": ten,
            "is_hoang_dao": is_hd,
            "loai": "Hoàng Đạo" if is_hd else "Hắc Đạo",
        })
    return out


def evaluate_tet_day(
    target_date: str | date,
    *,
    purpose: str = "xuat_hanh",
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_year: int | None = None,
) -> dict[str, Any]:
    """Đánh giá 1 ngày đầu năm cho mục đích `xuat_hanh` / `khai_truong` / `mo_hang`."""
    if purpose not in PURPOSE_PROFILES:
        raise ValueError(f"Mục đích không hợp lệ: {purpose!r} (chỉ nhận {sorted(PURPOSE_PROFILES)})")
    if birth_year is not None and (isinstance(birth_year, bool) or not isinstance(birth_year, int)):
        raise ValueError(f"birth_year phải là số nguyên: {birth_year!r}")
    ZoneInfo(doi_gio.mui_hien_tai(timezone))
    prof = PURPOSE_PROFILES[purpose]
    base = analyze_trach_nhat_day(target_date, timezone=timezone, birth_year=birth_year)
    day_stem, day_branch = base["can_chi"]["day"].split()
    dirs = HY_TAI_THAN_BY_DAY_STEM[day_stem]
    hac_than = lookup_hac_than(base["can_chi"]["day"])
    overlaps = []
    if not hac_than.in_heaven:
        if hac_than.direction_vi == dirs["hy_than"]:
            overlaps.append("Hỷ Thần")
        if hac_than.direction_vi == dirs["tai_than"]:
            overlaps.append("Tài Thần")
    dir_conflict_note = (
        f"Lưu ý: Hạc Thần ({hac_than.gua_vi}/{hac_than.gua_zh}) đóng cùng phương {hac_than.direction_vi} với "
        + " & ".join(overlaps)
        + " — trình bày song song để người đọc tự cân nhắc theo truyền thống."
        if overlaps
        else None
    )
    hours_12 = get_auspicious_hours_for_day(day_branch)
    good_hours = [h for h in hours_12 if h["is_hoang_dao"]]

    # Tính điểm thực dụng theo đúng mục đích (ưu tiên tuyệt đối ngày sạch cờ kỵ)
    score = int(base["summary_score"])
    truc_ten = base["truc"]["ten"]
    if truc_ten in prof["good_truc"]:
        score += 2
    elif truc_ten in prof["avoid_truc"]:
        score -= 2
    owner_clash = (base.get("owner_compatibility") or {}).get("loai")
    if owner_clash == "thien_khac_dia_xung":
        score -= 3
    elif owner_clash == "luc_xung_chi":
        score -= 2

    is_clean = len(base["flags_ky"]) == 0 and owner_clash not in ("thien_khac_dia_xung", "luc_xung_chi")
    if is_clean and score >= 3:
        tier = "rat_thuan"
        label = "Rất thuận (tham khảo)"
    elif is_clean and score >= 1:
        tier = "thuan"
        label = "Thuận lợi (tham khảo)"
    elif base["flags_ky"] or owner_clash in ("thien_khac_dia_xung", "luc_xung_chi"):
        tier = "can_nhac"
        label = "Nên cân nhắc / ưu tiên gọn nhẹ"
    else:
        tier = "binh_hoa"
        label = "Bình hòa"

    return {
        "date": base["date"],
        "lunar": base["lunar"],
        "can_chi": base["can_chi"],
        "tiet_khi": base["tiet_khi"],
        "purpose": purpose,
        "purpose_label_vi": prof["label_vi"],
        "truc": base["truc"],
        "hoang_hac": base["hoang_hac"],
        "nhi_thap_bat_tu": base["nhi_thap_bat_tu"],
        "flags_ky": base["flags_ky"],
        "owner_compatibility": base["owner_compatibility"],
        "directions": {
            **dirs,
            "priority_key": prof["priority_dir"],
            "priority_direction": dirs[prof["priority_dir"]],
            "hac_than": hac_than.to_dict(),
            "hac_than_overlap_note_vi": dir_conflict_note,
        },
        "auspicious_hours": good_hours,
        "all_hours_12": hours_12,
        "score": score,
        "tier": tier,
        "label_vi": label,
        "purpose_note_vi": prof["note_vi"],
        "base_rate_note": base["base_rate_note"],
    }


def scan_tet_season_2027(
    start_date: str | date = "2027-02-06",
    days: int = 15,
    *,
    purpose: str = "xuat_hanh",
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_year: int | None = None,
) -> dict[str, Any]:
    """Quét mùa Tết (mặc định Mùng 1 `2027-02-06` → Rằm tháng Giêng `2027-02-20`) & xếp hạng ngày thuận."""
    ZoneInfo(doi_gio.mui_hien_tai(timezone))
    d0 = _parse_iso_date(start_date)
    n = max(1, min(int(days), 30))
    items = [
        evaluate_tet_day(d0 + timedelta(days=i), purpose=purpose, timezone=timezone, birth_year=birth_year)
        for i in range(n)
    ]
    ranked = sorted(
        items,
        key=lambda it: (
            -len(it["flags_ky"]),
            0 if (it.get("owner_compatibility") or {}).get("loai") not in ("thien_khac_dia_xung", "luc_xung_chi") else -1,
            it["score"],
            1 if it["hoang_hac"]["is_hoang_dao"] else 0,
        ),
        reverse=True,
    )
    # Tỷ lệ nền Wilson 95% trên đủ 30 ngày tháng Giêng để không vi phạm n >= 30
    ref_30 = [
        evaluate_tet_day(d0 + timedelta(days=i), purpose=purpose, timezone=timezone, birth_year=birth_year)
        for i in range(30)
    ]
    clean_30 = sum(1 for it in ref_30 if not it["flags_ky"])
    hd_30 = sum(1 for it in ref_30 if it["hoang_hac"]["is_hoang_dao"])
    clean_pct, clean_lo, clean_hi = _wilson_95_pct(clean_30, 30)
    hd_pct, hd_lo, hd_hi = _wilson_95_pct(hd_30, 30)

    return {
        "campaign": "TET_DINH_MUI_2027",
        "start_date": d0.isoformat(),
        "days": n,
        "purpose": purpose,
        "purpose_label_vi": PURPOSE_PROFILES[purpose]["label_vi"],
        "top_days": [
            {
                "date": it["date"],
                "lunar_label": it["lunar"]["label"],
                "can_chi_day": it["can_chi"]["day"],
                "truc": it["truc"]["ten"],
                "hoang_hac": it["hoang_hac"]["ten"],
                "priority_direction": it["directions"]["priority_direction"],
                "first_good_hour": it["auspicious_hours"][0]["time_range"] if it["auspicious_hours"] else None,
                "score": it["score"],
                "label_vi": it["label_vi"],
            }
            for it in ranked[:5]
        ],
        "items": items,
        "base_rate_month_30": {
            "sample_size": 30,
            "clean_days_count": clean_30,
            "clean_days_pct": clean_pct,
            "clean_wilson95": [clean_lo, clean_hi],
            "hoang_dao_count": hd_30,
            "hoang_dao_pct": hd_pct,
            "hoang_dao_wilson95": [hd_lo, hd_hi],
            "note_vi": "Đo trên đúng 30 ngày kể từ start_date (n=30 đạt chuẩn fail-closed Wilson 95%).",
        },
        "epistemic_note": (
            "Gợi ý lịch truyền thống *Hiệp Kỷ Biện Phương Thư* & *Ngọc Hạp Ký* (cổ thư phạm vi công cộng) "
            "trên nền lịch thiên văn. Dùng để lên kế hoạch gọn gàng, không phán định định mệnh."
        ),
    }


def gieo_que_dau_xuan(
    target_date: str | date = "2027-02-06",
    hour_branch: str = "Thìn",
    *,
    topic_vi: str = "Khai xuân & hướng đi năm mới",
    timezone: str = "Asia/Ho_Chi_Minh",
) -> dict[str, Any]:
    """Gieo quẻ đầu xuân tất định bằng Mai Hoa Niên–Nguyệt–Nhật–Thời (0-LLM, ADR-0002)."""
    if hour_branch not in BRANCHES:
        raise ValueError(f"Giờ chi không hợp lệ: {hour_branch!r}")
    ZoneInfo(doi_gio.mui_hien_tai(timezone))
    day_info = analyze_trach_nhat_day(target_date, timezone=timezone)
    year_branch = day_info["can_chi"]["year_lunar"].split()[1]
    lunar_month = int(day_info["lunar"]["month"])
    lunar_day = int(day_info["lunar"]["day"])

    cast = cast_by_time(year_branch, lunar_month, lunar_day, hour_branch)
    mv = int(cast.moving_line)
    # Động hào 1..3 ở hạ quái → Thượng là Thể, Hạ là Dụng; ngược lại Hạ là Thể, Thượng là Dụng
    if mv <= 3:
        the_q, dung_q = cast.chinh_quai.upper_que, cast.chinh_quai.lower_que
        bien_q = cast.bien_quai.lower_que
    else:
        the_q, dung_q = cast.chinh_quai.lower_que, cast.chinh_quai.upper_que
        bien_q = cast.bien_quai.upper_que

    rel_code, rel_vi = _the_dung_relation(_TRIGRAM_ELEMENT[the_q], _TRIGRAM_ELEMENT[dung_q])
    bien_code, bien_vi = _the_dung_relation(_TRIGRAM_ELEMENT[the_q], _TRIGRAM_ELEMENT[bien_q])

    return {
        "date": day_info["date"],
        "lunar_label": day_info["lunar"]["label"],
        "year_lunar": day_info["can_chi"]["year_lunar"],
        "hour_branch": hour_branch,
        "topic_vi": (topic_vi or "").strip()[:120] or "Khai xuân & hướng đi năm mới",
        "method": "mai_hoa_thoi_khoi",
        "chinh_quai": cast.chinh_quai.name,
        "ho_quai": cast.ho_quai.name,
        "bien_quai": cast.bien_quai.name,
        "moving_line": mv,
        "the_trigram": the_q,
        "dung_trigram": dung_q,
        "the_dung_relation": rel_code,
        "the_dung_summary_vi": rel_vi,
        "bien_relation": bien_code,
        "bien_summary_vi": bien_vi,
        "formula_trace": list(cast.formula_trace),
        "adr0002_note_vi": (
            "Quẻ đầu xuân là khung tự soi định hướng đầu năm theo biểu tượng Mai Hoa Dịch Số (cổ thư phạm vi công cộng), "
            "không phải lời tiên tri chắc chắn. Luôn ưu tiên hành động thực tế và kiểm soát rủi ro."
        ),
    }


def _find_lunar_new_year_date(year: int, timezone: str = "Asia/Ho_Chi_Minh") -> str:
    """Dò đúng Mùng 1 Tết âm lịch (01/01) trong cửa sổ 20/01..22/02 bằng `analyze_trach_nhat_day` (sxtwl)."""
    d0 = date(year, 1, 20)
    for off in range(34):
        cand = d0 + timedelta(days=off)
        info = analyze_trach_nhat_day(cand, timezone=timezone)
        ln = info["lunar"]
        if ln["month"] == 1 and ln["day"] == 1 and not ln["is_leap"]:
            return cand.isoformat()
    raise ValueError(f"Không tìm thấy Mùng 1 Tết âm lịch cho năm {year}")


def analyze_tet_feng_shui_2027(
    birth_year: int = 1990,
    gender: str = "nam",
    *,
    survey_year: int = 2027,
    solar_month_index: int = 1,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> dict[str, Any]:
    """Tổng hợp phương vị Phong Thủy đầu năm (Bát Trạch cá nhân + Phi Tinh + Thái Tuế/Tuế Phá)."""
    ZoneInfo(doi_gio.mui_hien_tai(timezone))
    bt = evaluate_bat_trach(birth_year, gender, 0.0)
    pt = phi_tinh_chart(survey_year, solar_month_index)
    tet_day_iso = _find_lunar_new_year_date(survey_year, timezone=timezone)
    day_info = analyze_trach_nhat_day(tet_day_iso, timezone=timezone)
    day_stem = day_info["can_chi"]["day"].split()[0]
    tet_dirs = HY_TAI_THAN_BY_DAY_STEM[day_stem]

    return {
        "survey_year": survey_year,
        "birth_year": birth_year,
        "gender": gender,
        "cung_phi": bt["cung_phi"],
        "cat_directions": bt["cat_directions"],
        "hung_directions": bt["hung_directions"],
        "tet_day_date": tet_day_iso,
        "tet_day_directions": tet_dirs,
        "direction_variant_note_vi": TAI_THAN_VARIANT_NOTE_VI,
        "phi_tinh": {
            "van": pt["van"],
            "year_center_star": pt["year_center_star"],
            "month_center_star": pt["month_center_star"],
            "thai_tue_palace": pt["thai_tue_palace"],
            "tue_pha_palace": pt["tue_pha_palace"],
            "tam_sat_palace": pt["tam_sat_palace"],
        },
        "epistemic_note": (
            "Kết hợp Bát Trạch & Huyền Không Phi Tinh (*Hiệp Kỷ* / *Lạc Thư*, quy ước truyền thống) với lưu ý "
            "cân bằng ánh sáng – đối lưu thực tế; không thay đổi kết cấu chịu lực hay hù dọa."
        ),
    }
