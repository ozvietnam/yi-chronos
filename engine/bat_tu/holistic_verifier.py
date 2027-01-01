"""Khung kiểm chứng toàn cục Bát Tự chống Đoạn kiến (`decisions/0052`).

Ba lớp kiểm định tất định (0-LLM, `PUBLIC-DOMAIN`: *Trích Thiên Tủy*, *Tam Mệnh Thông Hội*):
1. **Giờ Mặt Trời thật (`gio_mat_troi_that`)**: hiệu chỉnh kinh độ địa phương & phương trình thời gian
   (Spencer 1971) so với kinh tuyến chuẩn UTC+7 (105°E), phát hiện ca lệch qua ranh giờ lẻ 2 tiếng.
2. **Chỉ số Thanh–Trọc toàn cục (`thanh_troc`)**: xét trọn 4 trụ + Tàng Can (`TANG_CAN_DO`) +
   toàn bộ cặp Lục Xung / Lục Hợp + phân bố 5 hành (tuyệt đối không kết luận từ 1 chữ lẻ).
3. **Tách phổ tài năng (`pho_tai_nang`)**: gom 5 nhóm khí chất đời thường có tổng tỷ trọng = 100%,
   đưa thuật ngữ Hán–Việt xuống Tầng 3; không chấm điểm tốt–xấu hay đoán vận (`ADR-0037`).
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta
from itertools import combinations
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from core import doi_gio

from .constants import EARTHLY_BRANCHES, ELEMENT_CONTROLS, ELEMENT_GENERATES, FIVE_ELEMENTS, STEM_ELEMENT, STEM_POLARITY
from .do_vuong import TANG_CAN_DO
from .luu_nien import LUC_HAI, LUC_HOP, LUC_XUNG, TAM_HINH_GROUPS, TU_HINH
from .thap_than import thap_than_of

CAC_TRU = ("year", "month", "day", "hour")
TEN_TRU_VI = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}

_TALENT_GROUPS: tuple[dict[str, Any], ...] = (
    {
        "key": "tu_chu",
        "label_vi": "Tự chủ & bám trụ",
        "desc_vi": "Xu hướng tự quyết, giữ nhịp riêng và chủ động gánh việc.",
        "classical_terms": ("Tỷ Kiên", "Kiếp Tài"),
    },
    {
        "key": "bieu_dat",
        "label_vi": "Biểu đạt & sáng tạo",
        "desc_vi": "Xu hướng tạo ra ý tưởng, diễn đạt rõ ràng và thích làm ra thành phẩm cụ thể.",
        "classical_terms": ("Thực Thần", "Thương Quan"),
    },
    {
        "key": "nguon_luc",
        "label_vi": "Tổ chức & nguồn lực",
        "desc_vi": "Xu hướng chú ý tính thực tế, sắp xếp nguồn lực và cân đối hiệu quả.",
        "classical_terms": ("Chính Tài", "Thiên Tài"),
    },
    {
        "key": "ky_luat",
        "label_vi": "Kỷ luật & điều phối",
        "desc_vi": "Xu hướng bám nguyên tắc, rõ trách nhiệm và chịu được áp lực mục tiêu.",
        "classical_terms": ("Chính Quan", "Thất Sát"),
    },
    {
        "key": "hoc_hoi",
        "label_vi": "Học hỏi & nền tảng",
        "desc_vi": "Xu hướng nghiền ngẫm, tích lũy kiến thức và giữ chỗ dựa tinh thần ổn định.",
        "classical_terms": ("Chính Ấn", "Thiên Ấn"),
    },
)

_TERM_TO_GROUP: dict[str, str] = {
    term: group["key"]
    for group in _TALENT_GROUPS
    for term in group["classical_terms"]
}

_ELEMENT_VI: dict[str, str] = {
    "mộc": "Mộc (tăng trưởng, linh hoạt)",
    "hỏa": "Hỏa (nhiệt huyết, lan tỏa)",
    "thổ": "Thổ (ổn định, bao bọc)",
    "kim": "Kim (sắc gọn, quy củ)",
    "thủy": "Thủy (lắng sâu, thích ứng)",
}

_ANTI_DOAN_KIEN_NOTE = (
    "Đây là khung đọc cấu trúc toàn cục của 4 trụ theo cổ thư phạm vi công cộng "
    "(Trích Thiên Tủy, Tam Mệnh Thông Hội) — không dựa vào một chữ lẻ và không phải lời đoán định mệnh."
)


def _require_finite(value: float, name: str, *, lo: float | None = None, hi: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} phải là số hữu hạn hợp lệ: {value!r}")
    try:
        num = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} phải là số hữu hạn hợp lệ: {value!r}") from exc
    if not math.isfinite(num):
        raise ValueError(f"{name} phải là số hữu hạn hợp lệ: {value!r}")
    if lo is not None and num < lo:
        raise ValueError(f"{name} phải >= {lo}: {value!r}")
    if hi is not None and num > hi:
        raise ValueError(f"{name} phải <= {hi}: {value!r}")
    return num


def _hour_branch_of(dt: datetime) -> str:
    """Quy giờ [0..23] sang chi giờ (23:00–00:59 là Tý)."""
    idx = ((dt.hour + 1) // 2) % 12
    return EARTHLY_BRANCHES[idx]


def _extract_stem_branch(pillar: Any) -> tuple[str, str]:
    if isinstance(pillar, dict):
        stem = str(pillar.get("stem", "")).strip()
        branch = str(pillar.get("branch", "")).strip()
    else:
        stem = str(getattr(pillar, "stem", "")).strip()
        branch = str(getattr(pillar, "branch", "")).strip()
    if stem not in STEM_ELEMENT or branch not in TANG_CAN_DO:
        raise ValueError(f"Trụ không hợp lệ (can={stem!r}, chi={branch!r}).")
    return stem, branch


def _normalize_pillars(pillars: dict[str, Any]) -> dict[str, tuple[str, str]]:
    if not isinstance(pillars, dict):
        raise ValueError("pillars phải là dict gồm đủ 4 khóa: year, month, day, hour.")
    out: dict[str, tuple[str, str]] = {}
    for pos in CAC_TRU:
        if pos not in pillars:
            raise ValueError(f"Thiếu trụ {pos!r} khi kiểm chứng toàn cục.")
        out[pos] = _extract_stem_branch(pillars[pos])
    return out


_FIXED_STD_MERIDIANS: dict[str, float] = {
    "asia/ho_chi_minh": 105.0,
    "asia/saigon": 105.0,
    "etc/gmt-7": 105.0,
    "etc/gmt-8": 120.0,
    "asia/shanghai": 120.0,
    "asia/taipei": 120.0,
    "asia/singapore": 120.0,
    "etc/gmt-9": 135.0,
    "asia/tokyo": 135.0,
    "asia/seoul": 135.0,
}


def std_meridian_for_tz(timezone: str | None, *, at_dt: datetime | None = None) -> float:
    """Kinh tuyến chuẩn (°E) ứng với múi giờ IANA/Etc (hỗ trợ ADR-0040, gồm Etc/GMT-8 = 120°E)."""
    tz_name = str(timezone or "").strip()
    if not tz_name:
        return 105.0
    fixed = _FIXED_STD_MERIDIANS.get(tz_name.lower())
    if fixed is not None:
        return fixed
    try:
        zi = ZoneInfo(doi_gio.mui_hien_tai(tz_name))
        ref = (at_dt or datetime(2027, 1, 1, 12, 0)).replace(tzinfo=zi)
        offset = ref.utcoffset()
        if offset is None:
            return 105.0
        meridian = (offset.total_seconds() / 3600.0) * 15.0
        if math.isfinite(meridian):
            wrapped = ((meridian + 180.0) % 360.0) - 180.0
            return round(wrapped, 4)
    except (ZoneInfoNotFoundError, ValueError, OverflowError):
        pass
    return 105.0


def compute_true_solar_time(
    birth_datetime_local: str | datetime,
    *,
    lon_deg: float = 105.85,
    std_meridian_deg: float = 105.0,
) -> dict[str, Any]:
    """Hiệu chỉnh giờ đồng hồ sang Giờ Mặt Trời thật (Spencer 1971 + kinh độ địa phương)."""
    lon = _require_finite(lon_deg, "lon_deg", lo=-180.0, hi=180.0)
    meridian = _require_finite(std_meridian_deg, "std_meridian_deg", lo=-180.0, hi=180.0)
    if isinstance(birth_datetime_local, datetime):
        dt = birth_datetime_local.replace(tzinfo=None)
    else:
        raw = str(birth_datetime_local or "").strip().replace(" ", "T")
        try:
            dt = datetime.fromisoformat(raw).replace(tzinfo=None)
        except ValueError as exc:
            raise ValueError(f"Ngày giờ sinh không hợp lệ: {birth_datetime_local!r}") from exc

    doy = dt.timetuple().tm_yday
    # Spencer (1971) approximation of Equation of Time in minutes
    b = 2.0 * math.pi * (doy - 1) / 365.0
    eot_min = 229.18 * (
        0.000075
        + 0.001868 * math.cos(b)
        - 0.032077 * math.sin(b)
        - 0.014615 * math.cos(2.0 * b)
        - 0.040849 * math.sin(2.0 * b)
    )
    delta_deg = ((lon - meridian + 180.0) % 360.0) - 180.0
    lon_offset_min = delta_deg * 4.0
    total_offset_min = lon_offset_min + eot_min
    solar_dt = dt + timedelta(minutes=total_offset_min)

    clock_branch = _hour_branch_of(dt)
    solar_branch = _hour_branch_of(solar_dt)
    shifted = clock_branch != solar_branch
    # Khoảng cách tới ranh giờ lẻ gần nhất (01:00, 03:00, ..., 23:00) tính theo phút
    mins_in_slot = ((dt.hour * 60 + dt.minute) + 60) % 120
    dist_to_boundary = min(mins_in_slot, 120 - mins_in_slot)

    if shifted:
        summary_vi = (
            f"Giờ Mặt Trời thật ({solar_dt:%H:%M}) lệch {total_offset_min:+.1f} phút nên chuyển khung giờ sinh "
            f"từ {clock_branch} sang {solar_branch} — nên đối chiếu cả hai khung khi đọc kỹ."
        )
    elif dist_to_boundary <= 15:
        summary_vi = (
            f"Giờ sinh sát ranh chuyển khung (chỉ cách ranh {dist_to_boundary} phút; lệch mặt trời "
            f"{total_offset_min:+.1f} phút) — nên thận trọng nếu nhớ giờ ước chừng."
        )
    else:
        summary_vi = (
            f"Giờ Mặt Trời thật ({solar_dt:%H:%M}, lệch {total_offset_min:+.1f} phút) "
            f"giữ nguyên khung giờ {clock_branch}."
        )

    return {
        "clock_datetime": dt.strftime("%Y-%m-%dT%H:%M"),
        "solar_datetime": solar_dt.strftime("%Y-%m-%dT%H:%M"),
        "lon_deg": round(lon, 4),
        "std_meridian_deg": round(meridian, 4),
        "longitude_offset_min": round(lon_offset_min, 2),
        "equation_of_time_min": round(eot_min, 2),
        "total_offset_min": round(total_offset_min, 2),
        "clock_hour_branch": clock_branch,
        "solar_hour_branch": solar_branch,
        "shifted_hour_branch": shifted,
        "minutes_to_nearest_boundary": dist_to_boundary,
        "boundary_risk": shifted or dist_to_boundary <= 15,
        "summary_vi": summary_vi,
    }


def _weighted_element_and_talent(norm_pillars: dict[str, tuple[str, str]]) -> tuple[dict[str, float], dict[str, float]]:
    """Tổng trọng số 5 hành (4 can + 4 chi tàng can) và 5 nhóm tài năng (3 can ngoài nhật chủ + 4 chi tàng can)."""
    day_stem, _ = norm_pillars["day"]
    el_weights: dict[str, float] = {el: 0.0 for el in FIVE_ELEMENTS}
    group_weights: dict[str, float] = {g["key"]: 0.0 for g in _TALENT_GROUPS}

    for pos in CAC_TRU:
        stem, branch = norm_pillars[pos]
        el_weights[STEM_ELEMENT[stem]] += 36.0
        if pos != "day":
            group_weights[_TERM_TO_GROUP[thap_than_of(day_stem, stem)]] += 36.0
        for hidden_stem, deg in TANG_CAN_DO[branch]:
            el_weights[STEM_ELEMENT[hidden_stem]] += float(deg)
            group_weights[_TERM_TO_GROUP[thap_than_of(day_stem, hidden_stem)]] += float(deg)

    return el_weights, group_weights


def compute_thanh_troc(
    pillars: dict[str, Any],
    *,
    do_vuong_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Đánh giá độ mạch lạc toàn cục (Thanh / Hỗn / Trọc) từ đủ 4 trụ, Tàng Can & xung–hợp."""
    norm = _normalize_pillars(pillars)
    el_weights, _ = _weighted_element_and_talent(norm)
    total_w = sum(el_weights.values()) or 1.0
    shares = {el: el_weights[el] / total_w for el in FIVE_ELEMENTS}

    day_stem, _ = norm["day"]
    day_el = STEM_ELEMENT[day_stem]
    # Kiểm độ mạch lạc dòng sinh liên hoàn và độ cân bằng tỷ trọng 5 hành
    present_count = sum(1 for v in shares.values() if v >= 0.08)
    max_share = max(shares.values())

    clash_pairs: list[tuple[str, str, str, str]] = []
    comb_pairs: list[tuple[str, str, str, str, str]] = []
    for p1, p2 in combinations(CAC_TRU, 2):
        b1, b2 = norm[p1][1], norm[p2][1]
        pair = frozenset((b1, b2))
        if pair in LUC_XUNG:
            clash_pairs.append((p1, p2, b1, b2))
        if pair in LUC_HOP:
            comb_pairs.append((p1, p2, b1, b2, LUC_HOP[pair]))

    # Điểm Thanh toàn cục (0..100, thuần quy chiếu cấu trúc — KHÔNG xếp hạng giá trị con người)
    score = 62.0
    score += (present_count - 3) * 6.0
    if max_share > 0.45:
        score -= (max_share - 0.45) * 80.0
    elif max_share <= 0.34:
        score += 8.0
    # Xung đơn lẻ có thể mở đường; nhiều xung chồng chéo hoặc xung lẫn hợp dễ tạo thế đan xen
    if len(clash_pairs) == 0:
        score += 8.0
    elif len(clash_pairs) == 1:
        score -= 4.0
    else:
        score -= 10.0 * (len(clash_pairs) - 1) + 4.0
    if clash_pairs and comb_pairs:
        score -= 6.0
    # Có hành nuôi dưỡng và hành đầu ra cân đối giúp khí lưu thông
    gen_el = next((e for e, child in ELEMENT_GENERATES.items() if child == day_el), None)
    out_el = ELEMENT_GENERATES[day_el]
    ctrl_el = ELEMENT_CONTROLS[day_el]
    if gen_el and shares[gen_el] >= 0.08 and shares[out_el] >= 0.08:
        score += 8.0
    if shares[ctrl_el] >= 0.08:
        score += 3.0

    # Cho phép tham chiếu thêm tỷ lệ phe mình từ do_vuong nếu caller truyền vào
    phe_minh_pct = None
    if isinstance(do_vuong_info, dict) and isinstance(do_vuong_info.get("ty_le_phe_minh"), (int, float)):
        raw_pm = do_vuong_info["ty_le_phe_minh"]
        if not isinstance(raw_pm, bool) and math.isfinite(float(raw_pm)):
            phe_minh_pct = round(float(raw_pm), 1)
            if 35.0 <= phe_minh_pct <= 60.0:
                score += 6.0
            elif phe_minh_pct < 20.0 or phe_minh_pct > 75.0:
                score -= 6.0

    score = round(max(0.0, min(100.0, score)), 1)
    if score >= 68.0:
        level = "thanh"
        label_vi = "Mạch rõ, cân đối (Thanh)"
    elif score >= 45.0:
        level = "hon"
        label_vi = "Đan xen, cần điều tiết (Hỗn)"
    else:
        level = "troc"
        label_vi = "Nhiều lực đối chọi, cần thông khí (Trọc)"

    signals_vi: list[str] = [
        f"Phân bố {present_count}/5 hành (hành trội nhất chiếm {max_share * 100:.1f}% tổng trọng số 4 trụ và yếu tố ẩn)."
    ]
    if clash_pairs:
        desc = ", ".join(f"{TEN_TRU_VI[a]}–{TEN_TRU_VI[b]}" for a, b, _, _ in clash_pairs)
        signals_vi.append(f"Có {len(clash_pairs)} cặp lực kéo đối nghịch giữa các trụ ({desc}).")
    else:
        signals_vi.append("Không có cặp đối nghịch trực tiếp giữa 4 địa chi gốc.")
    if comb_pairs:
        desc = ", ".join(f"{TEN_TRU_VI[a]}–{TEN_TRU_VI[b]}" for a, b, _, _, _ in comb_pairs)
        signals_vi.append(f"Có {len(comb_pairs)} cặp gắn kết hỗ trợ giữa các trụ ({desc}).")
    if phe_minh_pct is not None:
        signals_vi.append(f"Lực tự thân toàn cục ở mức {phe_minh_pct:.1f}%.")

    classical_notes = [
        f"Lục Xung: {b1}–{b2} ({TEN_TRU_VI[a]}/{TEN_TRU_VI[b]})" for a, b, b1, b2 in clash_pairs
    ] + [
        f"Lục Hợp: {b1}–{b2} → {el} ({TEN_TRU_VI[a]}/{TEN_TRU_VI[b]})" for a, b, b1, b2, el in comb_pairs
    ]

    return {
        "level": level,
        "score": score,
        "label_vi": label_vi,
        "present_elements": present_count,
        "dominant_element_share_pct": round(max_share * 100.0, 1),
        "clash_count": len(clash_pairs),
        "combination_count": len(comb_pairs),
        "phe_minh_pct": phe_minh_pct,
        "element_shares_pct": {el: round(shares[el] * 100.0, 1) for el in FIVE_ELEMENTS},
        "element_labels_vi": {el: _ELEMENT_VI[el] for el in FIVE_ELEMENTS},
        "signals_vi": signals_vi,
        "classical_terms_tier3": classical_notes,
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "anti_doan_kien_note": _ANTI_DOAN_KIEN_NOTE,
    }


def separate_talent_spectrum(pillars: dict[str, Any]) -> dict[str, Any]:
    """Tách phổ 5 nhóm tài năng/khí chất đời thường (tổng = 100%), đưa thuật ngữ xuống Tầng 3."""
    norm = _normalize_pillars(pillars)
    _, raw_groups = _weighted_element_and_talent(norm)
    total = sum(raw_groups.values()) or 1.0

    # Chia phần trăm làm tròn 1 chữ số và hiệu chỉnh nhóm lớn nhất để tổng luôn đúng 100.0%
    items: list[dict[str, Any]] = []
    pcts: list[float] = []
    for g in _TALENT_GROUPS:
        pct = round((raw_groups[g["key"]] / total) * 100.0, 1)
        pcts.append(pct)
        items.append({
            "key": g["key"],
            "label_vi": g["label_vi"],
            "desc_vi": g["desc_vi"],
            "share_pct": pct,
            "classical_terms": list(g["classical_terms"]),
        })
    if items:
        diff = round(100.0 - sum(pcts), 1)
        top_idx = max(range(len(items)), key=lambda i: items[i]["share_pct"])
        items[top_idx]["share_pct"] = round(items[top_idx]["share_pct"] + diff, 1)

    ranked = sorted(items, key=lambda x: (-x["share_pct"], x["key"]))
    return {
        "axes": items,
        "primary_style_vi": ranked[0]["label_vi"],
        "secondary_style_vi": ranked[1]["label_vi"],
        "sum_pct": round(sum(x["share_pct"] for x in items), 1),
        "note_vi": (
            "Phổ này chỉ mô tả xu hướng cách tiếp cận công việc và đời sống từ đủ 4 trụ và yếu tố ẩn; "
            "nhóm thấp không phải khiếm khuyết và không chấm điểm hơn–kém."
        ),
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
    }


_TAM_HOP_FRAMES: tuple[tuple[frozenset[str], str, str], ...] = (
    (frozenset({"Thân", "Tý", "Thìn"}), "thủy", "Thân–Tý–Thìn"),
    (frozenset({"Hợi", "Mão", "Mùi"}), "mộc", "Hợi–Mão–Mùi"),
    (frozenset({"Dần", "Ngọ", "Tuất"}), "hỏa", "Dần–Ngọ–Tuất"),
    (frozenset({"Tỵ", "Dậu", "Sửu"}), "kim", "Tỵ–Dậu–Sửu"),
)

_TAM_HOI_FRAMES: tuple[tuple[frozenset[str], str, str], ...] = (
    (frozenset({"Dần", "Mão", "Thìn"}), "mộc", "Dần–Mão–Thìn (mùa Xuân)"),
    (frozenset({"Tỵ", "Ngọ", "Mùi"}), "hỏa", "Tỵ–Ngọ–Mùi (mùa Hạ)"),
    (frozenset({"Thân", "Dậu", "Tuất"}), "kim", "Thân–Dậu–Tuất (mùa Thu)"),
    (frozenset({"Hợi", "Tý", "Sửu"}), "thủy", "Hợi–Tý–Sửu (mùa Đông)"),
)

_CARDINAL_BRANCHES: frozenset[str] = frozenset({"Tý", "Mão", "Ngọ", "Dậu"})

_NGU_HOP_CAN_PAIRS: tuple[tuple[frozenset[str], str, str], ...] = (
    (frozenset({"Giáp", "Kỷ"}), "thổ", "Giáp–Kỷ"),
    (frozenset({"Ất", "Canh"}), "kim", "Ất–Canh"),
    (frozenset({"Bính", "Tân"}), "thủy", "Bính–Tân"),
    (frozenset({"Đinh", "Nhâm"}), "mộc", "Đinh–Nhâm"),
    (frozenset({"Mậu", "Quý"}), "hỏa", "Mậu–Quý"),
)

_LUC_PHA_PAIRS: frozenset[frozenset[str]] = frozenset(
    {
        frozenset({"Tý", "Dậu"}),
        frozenset({"Sửu", "Thìn"}),
        frozenset({"Dần", "Hợi"}),
        frozenset({"Mão", "Ngọ"}),
        frozenset({"Tỵ", "Thân"}),
        frozenset({"Mùi", "Tuất"}),
    }
)

_THIEN_CAN_XUNG_PAIRS: frozenset[frozenset[str]] = frozenset(
    {
        frozenset({"Giáp", "Canh"}),
        frozenset({"Ất", "Tân"}),
        frozenset({"Bính", "Nhâm"}),
        frozenset({"Đinh", "Quý"}),
    }
)


def evaluate_global_combos(pillars: dict[str, Any]) -> dict[str, Any]:
    """Kiểm chứng tổ hợp toàn cục trên trọn 4 trụ chống Đoạn kiến (`decisions/0052–0054`)."""
    norm = _normalize_pillars(pillars)
    branches = [norm[p][1] for p in CAC_TRU]
    branch_set = set(branches)
    stems = [norm[p][0] for p in CAC_TRU]

    tam_hop: list[dict[str, str]] = []
    full_hop_sets: list[frozenset[str]] = []
    for trio, el, label in _TAM_HOP_FRAMES:
        if trio.issubset(branch_set):
            tam_hop.append({"label": label, "element": el, "element_vi": _ELEMENT_VI[el]})
            full_hop_sets.append(trio)

    tam_hoi: list[dict[str, str]] = []
    for trio, el, label in _TAM_HOI_FRAMES:
        if trio.issubset(branch_set):
            tam_hoi.append({"label": label, "element": el, "element_vi": _ELEMENT_VI[el]})

    ban_tam_hop: list[dict[str, str]] = []
    for trio, el, label in _TAM_HOP_FRAMES:
        if trio in full_hop_sets:
            continue
        common = sorted(trio & branch_set)
        if len(common) == 2 and (set(common) & _CARDINAL_BRANCHES):
            ban_tam_hop.append(
                {"label": "–".join(common), "element": el, "element_vi": _ELEMENT_VI[el], "full_frame": label}
            )

    pos_idx = {p: i for i, p in enumerate(CAC_TRU)}
    adjacent_clashes: list[str] = []
    non_adjacent_clashes: list[str] = []
    for p1, p2 in combinations(CAC_TRU, 2):
        b1, b2 = norm[p1][1], norm[p2][1]
        if frozenset({b1, b2}) in LUC_XUNG:
            desc = f"{TEN_TRU_VI[p1]}–{TEN_TRU_VI[p2]} ({b1}–{b2})"
            if abs(pos_idx[p1] - pos_idx[p2]) == 1:
                adjacent_clashes.append(desc)
            else:
                non_adjacent_clashes.append(desc)

    pillar_pairs: dict[str, list[str]] = {}
    for p in CAC_TRU:
        key = f"{norm[p][0]} {norm[p][1]}"
        pillar_pairs.setdefault(key, []).append(TEN_TRU_VI[p])
    repeated_pillars = [
        {"pillar": gz, "positions": pos_list}
        for gz, pos_list in pillar_pairs.items()
        if len(pos_list) >= 2
    ]

    luc_hop: list[dict[str, str | bool]] = []
    ngu_hop_can: list[dict[str, str | bool]] = []
    for p1, p2 in combinations(CAC_TRU, 2):
        adjacent = abs(pos_idx[p1] - pos_idx[p2]) == 1
        b1, b2 = norm[p1][1], norm[p2][1]
        hop_el = LUC_HOP.get(frozenset({b1, b2}))
        if hop_el is not None:
            luc_hop.append({
                "positions": f"{TEN_TRU_VI[p1]}–{TEN_TRU_VI[p2]}",
                "label": f"{b1}–{b2}",
                "element": hop_el,
                "element_vi": _ELEMENT_VI[hop_el],
                "adjacent": adjacent,
            })
        s1, s2 = norm[p1][0], norm[p2][0]
        for pair, el, label in _NGU_HOP_CAN_PAIRS:
            if frozenset({s1, s2}) == pair:
                ngu_hop_can.append({
                    "positions": f"{TEN_TRU_VI[p1]}–{TEN_TRU_VI[p2]}",
                    "label": label,
                    "element": el,
                    "element_vi": _ELEMENT_VI[el],
                    "adjacent": adjacent,
                })
                break

    branch_counts: dict[str, list[str]] = {}
    for p in CAC_TRU:
        b = norm[p][1]
        if b in TU_HINH:
            branch_counts.setdefault(b, []).append(TEN_TRU_VI[p])
    tu_hinh = [
        {"branch": b, "positions": pos_list, "count": len(pos_list)}
        for b, pos_list in branch_counts.items()
        if len(pos_list) >= 2
    ]

    tam_hinh: list[dict[str, str]] = []
    for grp in TAM_HINH_GROUPS:
        if grp.issubset(branch_set):
            ordered = [b for b in EARTHLY_BRANCHES if b in grp]
            tam_hinh.append({"label": "–".join(ordered), "kind": "tam_hinh"})
    if {"Tý", "Mão"}.issubset(branch_set):
        tam_hinh.append({"label": "Tý–Mão", "kind": "nhi_hinh"})

    luc_hai: list[dict[str, str | bool]] = []
    luc_pha: list[dict[str, str | bool]] = []
    thien_can_xung: list[dict[str, str | bool]] = []
    thien_khac_dia_xung: list[dict[str, str | bool]] = []
    clash_pillars: set[str] = set()
    hop_pillars: set[str] = set()
    for p1, p2 in combinations(CAC_TRU, 2):
        adjacent = abs(pos_idx[p1] - pos_idx[p2]) == 1
        b1, b2 = norm[p1][1], norm[p2][1]
        b_pair = frozenset({b1, b2})
        is_luc_xung = b_pair in LUC_XUNG
        if is_luc_xung:
            clash_pillars.add(p1)
            clash_pillars.add(p2)
        if b_pair in LUC_HOP:
            hop_pillars.add(p1)
            hop_pillars.add(p2)
        if b_pair in LUC_HAI:
            luc_hai.append({
                "positions": f"{TEN_TRU_VI[p1]}–{TEN_TRU_VI[p2]}",
                "label": f"{b1}–{b2}",
                "adjacent": adjacent,
            })
        if b_pair in _LUC_PHA_PAIRS:
            luc_pha.append({
                "positions": f"{TEN_TRU_VI[p1]}–{TEN_TRU_VI[p2]}",
                "label": f"{b1}–{b2}",
                "adjacent": adjacent,
            })
        s1, s2 = norm[p1][0], norm[p2][0]
        is_can_xung = frozenset({s1, s2}) in _THIEN_CAN_XUNG_PAIRS
        if is_can_xung:
            thien_can_xung.append({
                "positions": f"{TEN_TRU_VI[p1]}–{TEN_TRU_VI[p2]}",
                "label": f"{s1}–{s2}",
                "adjacent": adjacent,
            })
        if is_can_xung and is_luc_xung:
            thien_khac_dia_xung.append({
                "positions": f"{TEN_TRU_VI[p1]}–{TEN_TRU_VI[p2]}",
                "label": f"{s1} {b1}–{s2} {b2}",
                "adjacent": adjacent,
            })

    tham_hop_vong_xung = [
        {"position": TEN_TRU_VI[p], "branch": norm[p][1]}
        for p in CAC_TRU
        if p in clash_pillars and p in hop_pillars
    ]

    duong_count = sum(1 for s in stems if STEM_POLARITY.get(s) == "dương")
    am_count = len(stems) - duong_count
    if duong_count == 4:
        pure_polarity = "thuần_dương"
        pol_label = "Nghiêng hẳn nhịp chủ động – hướng ngoại (4/4 thiên can dương; 6,25% lá tự nhiên, gộp cả hai cực là 12,5%)"
    elif am_count == 4:
        pure_polarity = "thuần_âm"
        pol_label = "Nghiêng hẳn nhịp quan sát – hướng nội (4/4 thiên can âm; 6,25% lá tự nhiên, gộp cả hai cực là 12,5%)"
    else:
        pure_polarity = None
        pol_label = f"Nhịp đan xen {duong_count} chủ động / {am_count} trầm lắng"

    signals_vi: list[str] = []
    classical_notes: list[str] = []
    if tam_hop:
        els = ", ".join(x["element_vi"] for x in tam_hop)
        signals_vi.append(f"Có tổ hợp 3 chi hội tụ hiếm về hành {els} (chỉ gặp ở 4,9% lá tự nhiên).")
        classical_notes.extend(f"Tam Hợp: {x['label']} → {x['element_vi']}" for x in tam_hop)
    if tam_hoi:
        els = ", ".join(x["element_vi"] for x in tam_hoi)
        signals_vi.append(f"Có tổ hợp 3 tháng cùng mùa hội tụ về hành {els} (khí mùa rất đồng nhất).")
        classical_notes.extend(f"Tam Hội: {x['label']} → {x['element_vi']}" for x in tam_hoi)
    if ban_tam_hop:
        els = ", ".join(x["element_vi"] for x in ban_tam_hop)
        signals_vi.append(f"Có cặp cộng hưởng một nửa hướng về hành {els} (cần đọc cùng các trụ còn lại).")
        classical_notes.extend(f"Bán Tam Hợp: {x['label']} ({x['element_vi']})" for x in ban_tam_hop)
    if adjacent_clashes:
        signals_vi.append(
            f"Có {len(adjacent_clashes)} cặp trụ liền kề kéo ngược nhau (nền chung gặp ở 23,0% lá tự nhiên)."
        )
        classical_notes.extend(f"Lục Xung liền kề: {d}" for d in adjacent_clashes)
    if non_adjacent_clashes:
        signals_vi.append(f"Có {len(non_adjacent_clashes)} cặp trụ ở xa đối nghịch nhẹ (tác động mềm hơn liền kề).")
        classical_notes.extend(f"Lục Xung cách trụ: {d}" for d in non_adjacent_clashes)
    if repeated_pillars:
        desc = ", ".join(f"{r['pillar']} ({' & '.join(r['positions'])})" for r in repeated_pillars)
        signals_vi.append(f"Có cặp trụ lặp y nguyên ({desc}) — dễ lặp mô-típ thói quen qua các giai đoạn.")
        classical_notes.extend(f"Phục Ngâm: {r['pillar']} ({'–'.join(r['positions'])})" for r in repeated_pillars)
    if luc_hop:
        els = ", ".join(dict.fromkeys(str(x["element_vi"]) for x in luc_hop))
        signals_vi.append(f"Có {len(luc_hop)} cặp chi phối hợp êm hướng về hành {els} (tạo đệm giảm xóc khi có xung).")
        classical_notes.extend(f"Lục Hợp: {x['positions']} ({x['label']} → {x['element_vi']})" for x in luc_hop)
    if ngu_hop_can:
        els = ", ".join(dict.fromkeys(str(x["element_vi"]) for x in ngu_hop_can))
        signals_vi.append(f"Có {len(ngu_hop_can)} cặp thiên can kết nối hướng về hành {els} (giúp các trụ phối nhịp mềm hơn).")
        classical_notes.extend(f"Thiên Can Ngũ Hợp: {x['positions']} ({x['label']} → {x['element_vi']})" for x in ngu_hop_can)
    if tu_hinh:
        desc = ", ".join(f"{t['branch']} ({' & '.join(t['positions'])})" for t in tu_hinh)
        signals_vi.append(f"Có nhịp tự lặp chi ({desc}) — dễ tự đặt tiêu chuẩn chặt, nên buông bớt cầu toàn.")
        classical_notes.extend(f"Tự Hình: {t['branch']} ({'–'.join(t['positions'])})" for t in tu_hinh)
    if tam_hinh:
        labels = ", ".join(h["label"] for h in tam_hinh)
        signals_vi.append(f"Có tổ hợp kéo căng ({labels}) — dễ ma sát nhịp phối hợp, nên thống nhất quy ước trước.")
        classical_notes.extend(
            f"{'Tam Hình' if h['kind'] == 'tam_hinh' else 'Nhị Hình'}: {h['label']}" for h in tam_hinh
        )
    if luc_hai:
        labels = ", ".join(str(h["label"]) for h in luc_hai)
        signals_vi.append(f"Có {len(luc_hai)} cặp vênh nhịp nhẹ ({labels}) — dễ hiểu lệch ý nhỏ khi trao đổi vội.")
        classical_notes.extend(f"Lục Hại: {h['positions']} ({h['label']})" for h in luc_hai)
    if luc_pha:
        labels = ", ".join(str(x["label"]) for x in luc_pha)
        signals_vi.append(f"Có {len(luc_pha)} cặp dễ đứt quãng nhịp nhỏ ({labels}) — nên chia mốc rõ để giữ mạch đều.")
        classical_notes.extend(f"Lục Phá: {x['positions']} ({x['label']})" for x in luc_pha)
    if thien_can_xung:
        labels = ", ".join(str(x["label"]) for x in thien_can_xung)
        note_buf = " (đồng thời có cặp can kết nối làm đệm)" if ngu_hop_can else ""
        signals_vi.append(f"Có {len(thien_can_xung)} cặp thiên can ngược hướng rõ ({labels}){note_buf} — nên chốt ưu tiên trước khi tách việc.")
        classical_notes.extend(f"Thiên Can Tứ Xung: {x['positions']} ({x['label']})" for x in thien_can_xung)
    if thien_khac_dia_xung:
        labels = ", ".join(str(x["label"]) for x in thien_khac_dia_xung)
        note_buf = " (có cặp hòa hợp trong lá làm đệm)" if (luc_hop or ngu_hop_can or tam_hop) else ""
        signals_vi.append(f"Có {len(thien_khac_dia_xung)} cặp trụ ngược hướng cả can lẫn chi ({labels}){note_buf} — tránh đọc tách lẻ mà đối chiếu trọn bốn trụ.")
        classical_notes.extend(f"Thiên Khắc Địa Xung: {x['positions']} ({x['label']})" for x in thien_khac_dia_xung)
    if tham_hop_vong_xung:
        desc = ", ".join(f"{x['position']} ({x['branch']})" for x in tham_hop_vong_xung)
        signals_vi.append(f"Có trụ vừa kéo xung vừa nối hợp êm ({desc}) — lực hợp làm dịu xung nên tránh kết luận cứng.")
        classical_notes.extend(f"Tham Hợp Vong Xung: {x['position']} ({x['branch']})" for x in tham_hop_vong_xung)
    signals_vi.append(pol_label + ".")

    has_harmony = bool(luc_hop or ngu_hop_can)
    if tam_hop or tam_hoi:
        summary_vi = "Tổ hợp toàn cục có mạch hội tụ 3 trụ rõ nét — tránh tách lẻ từng chữ khi đọc."
    elif adjacent_clashes and has_harmony:
        summary_vi = "Tổ hợp có cả lực kéo ngược lẫn cặp hòa giải đi kèm — tránh đọc riêng một cặp xung mà bỏ qua nhịp cân bằng."
    elif adjacent_clashes and repeated_pillars:
        summary_vi = "Tổ hợp có cả lực kéo liền kề lẫn nhịp lặp giữa các trụ — nên giữ nhịp nghỉ và ranh việc rõ."
    elif adjacent_clashes:
        summary_vi = "Tổ hợp có cặp trụ liền kề kéo ngược nhau — dễ đổi hướng nhanh, cần điểm tựa ổn định."
    elif repeated_pillars:
        summary_vi = "Tổ hợp có trụ lặp nguyên — xu hướng tính cách nhất quán nhưng dễ cứng lối cũ."
    elif tam_hinh and has_harmony:
        summary_vi = "Tổ hợp có cả nhóm kéo căng lẫn cặp hòa giải đi kèm — nên đọc cân bằng, tránh chỉ nhìn một góc."
    elif tam_hinh:
        summary_vi = "Tổ hợp có nhóm kéo căng giữa các chi — thống nhất quy ước sớm giúp phối nhịp êm hơn."
    elif has_harmony and tu_hinh:
        summary_vi = "Tổ hợp có kết nối hòa hợp đan xen nhịp tự lặp chi — hợp giữ kỷ luật mềm thay vì siết quá tay."
    elif has_harmony:
        summary_vi = "Tổ hợp có cặp phối hợp kết nối giữa các trụ — dễ tìm nhịp dung hòa khi phối việc."
    elif tu_hinh:
        summary_vi = "Tổ hợp có nhịp tự lặp chi — nên chừa khoảng thở để tránh tự gây áp lực."
    elif luc_hai:
        summary_vi = "Tổ hợp khá cân bằng, chỉ có vài cặp vênh nhịp nhẹ — chú ý diễn đạt rõ ý khi trao đổi."
    elif thien_can_xung:
        summary_vi = "Tổ hợp có cặp thiên can ngược hướng rõ — nên chốt thứ tự ưu tiên trước khi tách việc."
    elif luc_pha:
        summary_vi = "Tổ hợp khá cân bằng, chỉ có cặp dễ đứt quãng nhịp nhỏ — chia mốc rõ giúp giữ mạch đều."
    else:
        summary_vi = "Tổ hợp 4 trụ phân bố khá êm, không dồn cực về một phía hay xung gắt liền kề."

    return {
        "tam_hop": tam_hop,
        "tam_hoi": tam_hoi,
        "ban_tam_hop": ban_tam_hop,
        "luc_hop": luc_hop,
        "ngu_hop_can": ngu_hop_can,
        "tu_hinh": tu_hinh,
        "tam_hinh": tam_hinh,
        "luc_hai": luc_hai,
        "luc_pha": luc_pha,
        "thien_can_xung": thien_can_xung,
        "thien_khac_dia_xung": thien_khac_dia_xung,
        "tham_hop_vong_xung": tham_hop_vong_xung,
        "adjacent_clashes": adjacent_clashes,
        "non_adjacent_clashes": non_adjacent_clashes,
        "repeated_pillars": repeated_pillars,
        "polarity_balance": {
            "duong_count": duong_count,
            "am_count": am_count,
            "pure_polarity": pure_polarity,
            "label_vi": pol_label,
        },
        "summary_vi": summary_vi,
        "signals_vi": signals_vi,
        "classical_terms_tier3": classical_notes,
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
    }


def verify_holistic_bat_tu(
    pillars: dict[str, Any],
    *,
    birth_datetime_local: str | datetime | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
    lon_deg: float | None = None,
    std_meridian_deg: float | None = None,
    do_vuong_info: dict[str, Any] | None = None,
    include_imagery: bool = True,
) -> dict[str, Any]:
    """Chạy trọn bộ kiểm chứng toàn cục chống Đoạn kiến (`decisions/0052–0055`)."""
    parsed_dt: datetime | None = None
    if birth_datetime_local is not None:
        if isinstance(birth_datetime_local, datetime):
            parsed_dt = birth_datetime_local.replace(tzinfo=None)
        else:
            raw = str(birth_datetime_local or "").strip().replace(" ", "T")
            try:
                parsed_dt = datetime.fromisoformat(raw).replace(tzinfo=None)
            except ValueError:
                parsed_dt = None
    eff_meridian = (
        std_meridian_for_tz(timezone, at_dt=parsed_dt)
        if std_meridian_deg is None
        else std_meridian_deg
    )
    if lon_deg is None:
        tz_low = str(timezone or "").strip().lower()
        eff_lon = 105.85 if tz_low in ("asia/ho_chi_minh", "asia/saigon", "etc/gmt-7") else eff_meridian
    else:
        eff_lon = lon_deg
    solar = (
        compute_true_solar_time(birth_datetime_local, lon_deg=eff_lon, std_meridian_deg=eff_meridian)
        if birth_datetime_local is not None
        else None
    )
    thanh_troc = compute_thanh_troc(pillars, do_vuong_info=do_vuong_info)
    talent = separate_talent_spectrum(pillars)
    combos = evaluate_global_combos(pillars)

    norm = _normalize_pillars(pillars)
    day_stem, month_branch = norm["day"][0], norm["month"][1]
    hinh_tuong_mua = None
    cau_noi_ba_mon = None
    if include_imagery:
        from .seasonal_bridges import get_seasonal_bridge
        from .seasonal_imagery import get_seasonal_imagery
        hinh_tuong_mua = get_seasonal_imagery(day_stem, month_branch)
        cau_noi_ba_mon = get_seasonal_bridge(day_stem, month_branch)

    tier1_headline = (
        f"Bức tranh tổng thể: {thanh_troc['label_vi'].split(' (')[0]} · "
        f"nét nổi bật: {talent['primary_style_vi']} & {talent['secondary_style_vi']}."
    )
    tier1_lines = [tier1_headline, *thanh_troc["signals_vi"], combos["summary_vi"]]
    if solar is not None:
        tier1_lines.append(solar["summary_vi"])

    out: dict[str, Any] = {
        "schema_version": "holistic_verifier_v1",
        "verifier_revision": 6,
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "anti_doan_kien_note": _ANTI_DOAN_KIEN_NOTE,
        "tier1_plain_vi": {
            "headline": tier1_headline,
            "lines": tier1_lines,
            "talent_axes": [
                {"key": ax["key"], "label_vi": ax["label_vi"], "desc_vi": ax["desc_vi"], "share_pct": ax["share_pct"]}
                for ax in talent["axes"]
            ],
        },
        "tier3_classical": {
            "sources": ["Trích Thiên Tủy (phạm vi công cộng)", "Tam Mệnh Thông Hội (phạm vi công cộng)"],
            "thanh_troc_notes": thanh_troc["classical_terms_tier3"],
            "combo_notes": combos["classical_terms_tier3"],
            "talent_term_map": {ax["label_vi"]: ax["classical_terms"] for ax in talent["axes"]},
        },
        "gio_mat_troi_that": solar,
        "thanh_troc": thanh_troc,
        "pho_tai_nang": talent,
        "combo_checks": combos,
    }
    if hinh_tuong_mua is not None:
        out["hinh_tuong_mua"] = hinh_tuong_mua
    if cau_noi_ba_mon is not None:
        out["cau_noi_ba_mon"] = cau_noi_ba_mon
    return out
