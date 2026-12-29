# -*- coding: utf-8 -*-
"""Bộ rút trích sự thật thuần từ lá số Bát Tự (`cast_bat_tu`) cho Tháp 12 Tầng (`W-STRATA-01`).

Đầu nối duy nhất cho `strata12_grounding.py` (không chạm `strata12_grounding.py` ở nhánh này):
    from engine.yi_wiki.chart_facts_bat_tu import extract_bat_tu_facts

Nguyên tắc an toàn:
- Hàm thuần (0 I/O, 0 LLM, 0 sửa dữ liệu đầu vào), nhận cả `{"bat_tu": cast_bat_tu(...)}`
  lẫn trực tiếp kết quả `cast_bat_tu(...)`.
- Fail-closed: đầu vào `None`, sai kiểu, thiếu `tu_tru` hoặc số `NaN`/`Inf` đều không ném lỗi
  và không phát giá trị giả.
- Hai cờ hành vi người dùng (`dai_van_used_as_fatalism`, `mvp_deadline_enforced`) không tồn tại
  trong lá số tĩnh → KHÔNG tự bịa; chỉ chuyển tiếp khi người gọi truyền `bool` tường minh.
- Giữ chuẩn múi giờ lịch sử miền Nam `1943–1975` (`core.doi_gio.tra(dt, "nam")`, `TN1–TN11`)
  và hợp đồng `ADR-0042` ("KHÔNG tự ý đổi dụng thần").
"""
from __future__ import annotations

import math
from datetime import datetime
from typing import Any, Mapping

from core.doi_gio import (
    _GMT7,
    MIEN,
    MUI_CHUNG,
    mui_theo_mien,
    o_viet_nam,
    xet as xet_doi_gio,
)
from engine.bat_tu.constants import (
    BRANCH_ELEMENT,
    ELEMENT_CONTROLS,
    STEM_ELEMENT,
)
from engine.bat_tu.luu_nien import (
    LUC_XUNG,
    TAM_HINH_GROUPS,
    TAM_HOP,
    TU_HINH,
    TUONG_HINH,
)
from engine.bat_tu.truong_sinh import phase_of_branch

_PILLAR_KEYS: tuple[str, ...] = ("year", "month", "day", "hour")
_OTHER_PILLAR_KEYS: tuple[str, ...] = ("year", "month", "hour")
_VAULT_BRANCHES: frozenset[str] = frozenset({"Thìn", "Tuất", "Sửu", "Mùi"})
_LOW_PHASES: frozenset[str] = frozenset({"Suy", "Bệnh", "Tử", "Mộ", "Tuyệt"})
_PEAK_PHASES: frozenset[str] = frozenset({"Lâm Quan", "Đế Vượng"})
_MEDIATOR_STARS: frozenset[str] = frozenset({"thien_at", "thien_duc", "nguyet_duc", "tam_ky"})
_TAI_NAMES: frozenset[str] = frozenset({"Chính Tài", "Thiên Tài"})
_AN_NAMES: frozenset[str] = frozenset({"Chính Ấn", "Thiên Ấn"})
_TY_NAMES: frozenset[str] = frozenset({"Tỷ Kiên", "Kiếp Tài"})
_QUAN_SAT_NAMES: frozenset[str] = frozenset({"Chính Quan", "Thất Sát"})
_THUC_THUONG_NAMES: frozenset[str] = frozenset({"Thực Thần", "Thương Quan"})

# Bảng ánh xạ tường minh 45 trường AST (1 từ diamond_t0_bat_tu + 44 từ pack_bat_tu)
BAT_TU_FIELD_MAPPING: tuple[dict[str, str], ...] = (
    {"card_id": "card-bat-tu-trung-hoa-01", "ast_field": "self_party_pct", "role": "reversal", "source_path": "ngu_hanh.day_master_assessment.do_vuong.ty_le_phe_minh", "derivable": "chart"},
    {"card_id": "card-bat-tu-thuc-than-che-sat-va-kieu-doat-thuc", "ast_field": "has_thuc_than_che_sat", "role": "when", "source_path": "thap_than_distribution.{visible,hidden} (Thực Thần & Thất Sát)", "derivable": "chart"},
    {"card_id": "card-bat-tu-thuc-than-che-sat-va-kieu-doat-thuc", "ast_field": "kieu_doat_thuc_active", "role": "reversal", "source_path": "thap_than_distribution.{visible,hidden} (Thiên Ấn & Thực Thần)", "derivable": "chart"},
    {"card_id": "card-bat-tu-thuong-quan-kien-quan-thong-quan", "ast_field": "has_thuong_quan_kien_quan", "role": "when", "source_path": "thap_than_distribution.{visible,hidden} (Thương Quan & Chính Quan)", "derivable": "chart"},
    {"card_id": "card-bat-tu-thuong-quan-kien-quan-thong-quan", "ast_field": "has_tai_or_an_bridge", "role": "reversal", "source_path": "thap_than_distribution.visible (Tài | Ấn lộ can)", "derivable": "chart"},
    {"card_id": "card-bat-tu-tai-da-than-nhuoc", "ast_field": "has_tai_da_than_nhuoc", "role": "when", "source_path": "thap_than_distribution (Tài >= 3) & ngu_hanh.day_master_assessment.{strength_tag,ty_le_phe_minh < 50}", "derivable": "chart"},
    {"card_id": "card-bat-tu-tai-da-than-nhuoc", "ast_field": "has_an_ty_or_tong_tai", "role": "reversal", "source_path": "extreme_pattern | thap_than_distribution.visible (Ấn | Tỷ Kiếp)", "derivable": "chart"},
    {"card_id": "card-bat-tu-quan-an-tuong-sinh-tai-pha-an", "ast_field": "has_quan_an_tuong_sinh", "role": "when", "source_path": "thap_than_distribution.{visible,hidden} (Chính Quan & Chính Ấn)", "derivable": "chart"},
    {"card_id": "card-bat-tu-quan-an-tuong-sinh-tai-pha-an", "ast_field": "tai_pha_an_active", "role": "reversal", "source_path": "thap_than_distribution (Tài tổng >= 2, lộ >= 1 & Chính Ấn >= 1)", "derivable": "chart"},
    {"card_id": "card-bat-tu-that-sat-che-vua-do-quan-sat-hon-tap", "ast_field": "has_that_sat_rule", "role": "when", "source_path": "thap_than_distribution.{visible,hidden} (Thất Sát >= 1)", "derivable": "chart"},
    {"card_id": "card-bat-tu-that-sat-che-vua-do-quan-sat-hon-tap", "ast_field": "over_suppressed_or_mixed", "role": "reversal", "source_path": "thap_than_distribution (Quan+Sát hỗn tạp | Thực Thương >= 3)", "derivable": "chart"},
    {"card_id": "card-bat-tu-kien-loc-duong-nhan-dinh-huong", "ast_field": "has_kien_loc_or_duong_nhan", "role": "when", "source_path": "cach_cuc.nhom_cach in (loc,nhan) | than_sat.kinh_duong | truong_sinh.month in (Lâm Quan, Đế Vượng)", "derivable": "chart"},
    {"card_id": "card-bat-tu-kien-loc-duong-nhan-dinh-huong", "ast_field": "lacks_tai_quan_sat_outlet", "role": "reversal", "source_path": "thap_than_distribution.visible (Tài + Quan + Sát == 0)", "derivable": "chart"},
    {"card_id": "card-bat-tu-tam-menh-trung-hoa-vi-quy", "ast_field": "tmth_balance_check", "role": "when", "source_path": "ngu_hanh.day_master_assessment.do_vuong.ty_le_phe_minh != None", "derivable": "chart"},
    {"card_id": "card-bat-tu-tam-menh-trung-hoa-vi-quy", "ast_field": "is_extreme_imbalance", "role": "reversal", "source_path": "extreme_pattern | ty_le_phe_minh >= 80 | ty_le_phe_minh <= 20", "derivable": "chart"},
    {"card_id": "card-bat-tu-vong-12-cung-sinh-truong", "ast_field": "has_truong_sinh_cycle", "role": "when", "source_path": "truong_sinh.pillars.{year,month,day,hour}.phase", "derivable": "chart"},
    {"card_id": "card-bat-tu-vong-12-cung-sinh-truong", "ast_field": "low_phase_literal_warning", "role": "reversal", "source_path": "truong_sinh.pillars.*.phase in (Suy,Bệnh,Tử,Mộ,Tuyệt)", "derivable": "chart"},
    {"card_id": "card-bat-tu-mau-thin-mau-tuat-nguyen-hoi", "ast_field": "has_branch_clash_pair", "role": "when", "source_path": "tu_tru.pillars.*.branch pair in LUC_XUNG", "derivable": "chart"},
    {"card_id": "card-bat-tu-mau-thin-mau-tuat-nguyen-hoi", "ast_field": "clash_same_pillar_root", "role": "reversal", "source_path": "tu_tru.pillars pair LUC_XUNG & cùng thiên can & cùng hành Thổ", "derivable": "chart"},
    {"card_id": "card-bat-tu-tam-hop-du-ba-mat-xich", "ast_field": "has_tam_hop_candidate", "role": "when", "source_path": "tu_tru.pillars.*.branch >= 2 trong 1 nhóm TAM_HOP", "derivable": "chart"},
    {"card_id": "card-bat-tu-tam-hop-du-ba-mat-xich", "ast_field": "tam_hop_missing_branch", "role": "reversal", "source_path": "has_tam_hop_candidate & không đủ 3 chi TAM_HOP", "derivable": "chart"},
    {"card_id": "card-bat-tu-kiep-sat-vong-than-ngoai-noi", "ast_field": "loss_audit_signal", "role": "when", "source_path": "than_sat[*].ma in (kiep_sat, vong_than)", "derivable": "chart"},
    {"card_id": "card-bat-tu-kiep-sat-vong-than-ngoai-noi", "ast_field": "internal_leak_detected", "role": "reversal", "source_path": "than_sat[*].ma == vong_than", "derivable": "chart"},
    {"card_id": "card-bat-tu-loc-qua-tac-nhan-dinh-cao", "ast_field": "at_peak_loc_stage", "role": "when", "source_path": "truong_sinh.*.phase in (Lâm Quan,Đế Vượng) | than_sat (loc_than|kinh_duong)", "derivable": "chart"},
    {"card_id": "card-bat-tu-loc-qua-tac-nhan-dinh-cao", "ast_field": "pushed_past_peak_threshold", "role": "reversal", "source_path": "than_sat.kinh_duong & ty_le_phe_minh >= 65", "derivable": "chart"},
    {"card_id": "card-bat-tu-khong-vong-hu-thuc", "ast_field": "has_khong_vong_marker", "role": "when", "source_path": "khong_vong.chi ∩ branches | than_sat.khong_vong", "derivable": "chart"},
    {"card_id": "card-bat-tu-khong-vong-hu-thuc", "ast_field": "khong_vong_hits_key_pillar_clash", "role": "reversal", "source_path": "khong_vong.chi ∩ {month,day} & trụ tháng/ngày dính LUC_XUNG", "derivable": "chart"},
    {"card_id": "card-bat-tu-tam-hinh-can-doi-luc", "ast_field": "has_tam_hinh_pattern", "role": "when", "source_path": "tu_tru.pillars.*.branch in TAM_HINH_GROUPS | TUONG_HINH | TU_HINH", "derivable": "chart"},
    {"card_id": "card-bat-tu-tam-hinh-can-doi-luc", "ast_field": "tam_hinh_unbalanced_no_mediator", "role": "reversal", "source_path": "has_tam_hinh_pattern & không có (thien_at|thien_duc|nguyet_duc|tam_ky)", "derivable": "chart"},
    {"card_id": "card-bat-tu-dai-van-tram-dung-chan", "ast_field": "reading_dai_van_context", "role": "when", "source_path": "dai_van.cycles (non-empty)", "derivable": "chart"},
    {"card_id": "card-bat-tu-dai-van-tram-dung-chan", "ast_field": "dai_van_used_as_fatalism", "role": "reversal", "source_path": "explicit bool caller flag (không suy từ lá tĩnh)", "derivable": "caller_flag"},
    {"card_id": "card-bat-tu-tue-thuong-nhat-can", "ast_field": "macro_micro_friction", "role": "when", "source_path": "STEM_ELEMENT[year.stem] khắc/bị khắc STEM_ELEMENT[day.stem]", "derivable": "chart"},
    {"card_id": "card-bat-tu-tue-thuong-nhat-can", "ast_field": "direct_rule_breaking_conflict", "role": "reversal", "source_path": "STEM_ELEMENT[day.stem] khắc trực tiếp STEM_ELEMENT[year.stem]", "derivable": "chart"},
    {"card_id": "card-bat-tu-kim-du-he-thong-nang-do", "ast_field": "has_growth_milestone", "role": "when", "source_path": "than_sat[*].ma in (kim_du, loc_than)", "derivable": "chart"},
    {"card_id": "card-bat-tu-kim-du-he-thong-nang-do", "ast_field": "missing_support_infrastructure", "role": "reversal", "source_path": "loc_than in than_sat & kim_du not in than_sat", "derivable": "chart"},
    {"card_id": "card-bat-tu-thai-nguyet-can-miao", "ast_field": "evaluating_early_foundation", "role": "when", "source_path": "lay_cung.thai_nguyen (dict có chi)", "derivable": "chart"},
    {"card_id": "card-bat-tu-thai-nguyet-can-miao", "ast_field": "foundation_neglected", "role": "reversal", "source_path": "lay_cung.thai_nguyen.chi LUC_XUNG {month,day}.branch", "derivable": "chart"},
    {"card_id": "card-bat-tu-tan-phap-vo-dan-kim-che", "ast_field": "control_dosage_check", "role": "when", "source_path": "thap_than_distribution (Quan + Sát >= 1)", "derivable": "chart"},
    {"card_id": "card-bat-tu-tan-phap-vo-dan-kim-che", "ast_field": "control_overload_active", "role": "reversal", "source_path": "Quan + Sát >= 3 & (strength_tag=='weak' | ty_le_phe_minh < 40)", "derivable": "chart"},
    {"card_id": "card-bat-tu-dao-thuc-phan-tich-qua-muc", "ast_field": "has_dao_thuc_loop", "role": "when", "source_path": "thap_than_distribution.{visible,hidden} (Thiên Ấn & Thực Thần)", "derivable": "chart"},
    {"card_id": "card-bat-tu-dao-thuc-phan-tich-qua-muc", "ast_field": "mvp_deadline_enforced", "role": "reversal", "source_path": "explicit bool caller flag (không suy từ lá tĩnh)", "derivable": "caller_flag"},
    {"card_id": "card-bat-tu-tap-khi-kho-hon-hop", "ast_field": "has_tap_khi_vault", "role": "when", "source_path": "tu_tru.pillars.month.branch in {Thìn,Tuất,Sửu,Mùi}", "derivable": "chart"},
    {"card_id": "card-bat-tu-tap-khi-kho-hon-hop", "ast_field": "vault_overwhelmed_unfiltered", "role": "reversal", "source_path": "month vault không có tàng can thấu ra & không bị LUC_XUNG mở kho", "derivable": "chart"},
    {"card_id": "card-bat-tu-thuc-chung-tn1-tn11", "ast_field": "audit_tn1_tn11_context", "role": "when", "source_path": "tu_tru.pillars hợp lệ (cast_bat_tu thật)", "derivable": "chart"},
    {"card_id": "card-bat-tu-thuc-chung-tn1-tn11", "ast_field": "birth_tz_1943_1975_south_or_shift_2h", "role": "reversal", "source_path": "birth_datetime_local + timezone + caller birth_mien qua core.doi_gio.xet (1942-12-31 23:00–1975-06-13) | caller shift_2h_suspect", "derivable": "chart"},
)


def _as_seq(val: Any) -> tuple[Any, ...]:
    """Fail-closed sequence guard: chỉ duyệt list/tuple/set/frozenset, chặn int/str/dict."""
    if isinstance(val, (list, tuple, set, frozenset)):
        return tuple(val)
    return ()


def _is_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _unwrap_bat_tu(chart_data: Mapping[str, Any] | None) -> Mapping[str, Any] | None:
    if not isinstance(chart_data, Mapping):
        return None
    nested = chart_data.get("bat_tu")
    if isinstance(nested, Mapping) and isinstance(nested.get("tu_tru"), Mapping):
        return nested
    if isinstance(chart_data.get("tu_tru"), Mapping):
        return chart_data
    return None


def _extract_self_party_pct(bt: Mapping[str, Any], top: Mapping[str, Any]) -> float | None:
    nh = bt.get("ngu_hanh")
    if isinstance(nh, Mapping):
        dg = nh.get("day_master_assessment")
        if isinstance(dg, Mapping):
            dv = dg.get("do_vuong")
            if isinstance(dv, Mapping) and _is_finite_number(dv.get("ty_le_phe_minh")):
                return float(dv["ty_le_phe_minh"])
            if _is_finite_number(dg.get("self_party_pct")):
                return float(dg["self_party_pct"])
    if _is_finite_number(top.get("self_party_pct")):
        return float(top["self_party_pct"])
    return None


def _sum_tt(table: Mapping[str, Any] | None, names: frozenset[str]) -> int:
    if not isinstance(table, Mapping):
        return 0
    total = 0
    for name in names:
        v = table.get(name, 0)
        if isinstance(v, int) and not isinstance(v, bool) and v > 0:
            total += v
    return total


def _build_tt_counts(bt: Mapping[str, Any], pillars: Mapping[str, Any]) -> tuple[dict[str, int], dict[str, int]]:
    dist = bt.get("thap_than_distribution")
    if isinstance(dist, Mapping) and isinstance(dist.get("visible"), Mapping) and isinstance(dist.get("hidden"), Mapping):
        vis = {str(k): int(v) for k, v in dist["visible"].items() if isinstance(v, int) and not isinstance(v, bool) and v > 0}
        hid = {str(k): int(v) for k, v in dist["hidden"].items() if isinstance(v, int) and not isinstance(v, bool) and v > 0}
        return vis, hid

    vis_fb: dict[str, int] = {}
    hid_fb: dict[str, int] = {}
    for pk in _PILLAR_KEYS:
        p = pillars.get(pk)
        if not isinstance(p, Mapping):
            continue
        if pk != "day":
            stt = p.get("stem_thap_than")
            if isinstance(stt, str) and stt:
                vis_fb[stt] = vis_fb.get(stt, 0) + 1
        for item in _as_seq(p.get("hidden_stems_with_thap_than")):
            if isinstance(item, Mapping):
                htt = item.get("thap_than")
                if isinstance(htt, str) and htt:
                    hid_fb[htt] = hid_fb.get(htt, 0) + 1
    return vis_fb, hid_fb


def _parse_birth_dt(raw: Any) -> datetime | None:
    if not isinstance(raw, str) or not raw.strip():
        return None
    s = raw.strip().replace(" ", "T")
    if s.endswith(("Z", "z")):
        s = s[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return None


def _check_historical_vn_tz_active(
    birth_raw: Any,
    tz_raw: Any = None,
    birth_mien: Any = None,
) -> bool | None:
    """Kiểm đồng hồ lịch sử VN (1942-12-31 23:00 → 1975-06-13) qua `core.doi_gio.xet`.

    Lưu ý: `cast_bat_tu` hiện không lưu `birth_mien` trong dict trả về; caller biết
    miền sinh nên truyền `birth_mien` ('bac' | 'nam') ở top-level `chart_data`.
    """
    tz_name = tz_raw.strip() if isinstance(tz_raw, str) and tz_raw.strip() else MUI_CHUNG
    if not o_viet_nam(tz_name):
        return False

    dt = _parse_birth_dt(birth_raw)
    if dt is None:
        return None
    # Nếu chuỗi mang offset/Z tường minh, quy đổi đúng về giờ UTC+7 trước khi so mốc lịch sử.
    luc = dt.astimezone(_GMT7).replace(tzinfo=None) if dt.tzinfo is not None else dt
    mien = birth_mien if birth_mien in MIEN else None
    try:
        effective_tz = mui_theo_mien(luc, tz_name, mien)
        info = xet_doi_gio(luc, effective_tz)
        return bool(info.get("tru", 0) != 0 or info.get("can_hoi") or info.get("khac"))
    except Exception:
        return None


def _extract_explicit_bool(top: Mapping[str, Any], bt: Mapping[str, Any], key: str) -> bool | None:
    if isinstance(top.get(key), bool):
        return top[key]
    if isinstance(bt.get(key), bool):
        return bt[key]
    return None


def extract_bat_tu_facts(chart_data: Mapping[str, Any] | None) -> dict[str, Any]:
    """Rút trích toàn bộ trường sự thật AST của Bát Tự từ `cast_bat_tu(...)` (hàm thuần, fail-closed)."""
    if not isinstance(chart_data, Mapping):
        return {}

    bt = _unwrap_bat_tu(chart_data)
    if bt is None:
        # Không đủ cấu trúc `tu_tru`; vẫn chỉ nhận `self_party_pct` hữu hạn nếu người gọi truyền riêng.
        pct_only = chart_data.get("self_party_pct")
        return {"self_party_pct": float(pct_only)} if _is_finite_number(pct_only) else {}

    tu_tru = bt.get("tu_tru")
    pillars = tu_tru.get("pillars") if isinstance(tu_tru, Mapping) else None
    if not isinstance(pillars, Mapping):
        return {}

    stems: list[str] = []
    branches: list[str] = []
    valid_4_pillars = True
    for pk in _PILLAR_KEYS:
        p = pillars.get(pk)
        if not isinstance(p, Mapping) or not isinstance(p.get("stem"), str) or not isinstance(p.get("branch"), str):
            valid_4_pillars = False
            break
        stems.append(p["stem"])
        branches.append(p["branch"])

    facts: dict[str, Any] = {}
    ty_le = _extract_self_party_pct(bt, chart_data)
    if ty_le is not None:
        facts["self_party_pct"] = ty_le
        facts["tmth_balance_check"] = True
        facts["is_extreme_imbalance"] = bool(bt.get("extreme_pattern")) or ty_le >= 80.0 or ty_le <= 20.0

    if not valid_4_pillars:
        return facts

    nh = bt.get("ngu_hanh")
    dg = nh.get("day_master_assessment") if isinstance(nh, Mapping) and isinstance(nh.get("day_master_assessment"), Mapping) else {}
    strength_tag = dg.get("strength_tag")
    vis_tt, hid_tt = _build_tt_counts(bt, pillars)

    def _vis(names: frozenset[str]) -> int:
        return _sum_tt(vis_tt, names)

    def _all(names: frozenset[str]) -> int:
        return _sum_tt(vis_tt, names) + _sum_tt(hid_tt, names)

    than_sat_mas = {
        str(item["ma"])
        for item in _as_seq(bt.get("than_sat"))
        if isinstance(item, Mapping) and isinstance(item.get("ma"), str)
    }
    cach_cuc = bt.get("cach_cuc") if isinstance(bt.get("cach_cuc"), Mapping) else {}
    nhom_cach = str(cach_cuc.get("nhom_cach") or "")
    br_set = set(branches)

    # Vòng 12 cung Trường Sinh (ưu tiên đọc kết quả máy tính sẵn, fallback phase_of_branch)
    ts_obj = bt.get("truong_sinh") if isinstance(bt.get("truong_sinh"), Mapping) else {}
    ts_pillars = ts_obj.get("pillars") if isinstance(ts_obj.get("pillars"), Mapping) else {}
    dm_stem = stems[2]
    ts_phases: list[str] = []
    for i, pk in enumerate(_PILLAR_KEYS):
        tp = ts_pillars.get(pk)
        phase = tp.get("phase") if isinstance(tp, Mapping) and isinstance(tp.get("phase"), str) else ""
        if not phase and dm_stem in STEM_ELEMENT and branches[i] in BRANCH_ELEMENT:
            try:
                phase = phase_of_branch(dm_stem, branches[i])
            except ValueError:
                phase = ""
        ts_phases.append(phase)

    # 1. rule-tsuh-10: Thực Thần chế Sát & Kiêu đoạt Thực
    thuc_all = _all(frozenset({"Thực Thần"}))
    sat_all = _all(frozenset({"Thất Sát"}))
    kieu_all = _all(frozenset({"Thiên Ấn"}))
    facts["has_thuc_than_che_sat"] = bool(thuc_all >= 1 and sat_all >= 1)
    facts["kieu_doat_thuc_active"] = bool(kieu_all >= 1 and thuc_all >= 1)

    # 2. rule-tsuh-11: Thương Quan kiến Quan & cầu nối Tài/Ấn
    thuong_all = _all(frozenset({"Thương Quan"}))
    chinh_quan_all = _all(frozenset({"Chính Quan"}))
    facts["has_thuong_quan_kien_quan"] = bool(thuong_all >= 1 and chinh_quan_all >= 1)
    facts["has_tai_or_an_bridge"] = bool(_vis(_TAI_NAMES | _AN_NAMES) >= 1)

    # 3. rule-tsuh-12: Tài đa thân nhược
    tai_all = _all(_TAI_NAMES)
    is_weak = (strength_tag == "weak") or (ty_le is not None and ty_le < 50.0)
    facts["has_tai_da_than_nhuoc"] = bool(tai_all >= 3 and is_weak)
    facts["has_an_ty_or_tong_tai"] = bool(bt.get("extreme_pattern")) or bool(_vis(_AN_NAMES | _TY_NAMES) >= 1)

    # 4. rule-tsuh-13: Quan Ấn tương sinh & Tài phá Ấn
    chinh_an_all = _all(frozenset({"Chính Ấn"}))
    facts["has_quan_an_tuong_sinh"] = bool(chinh_quan_all >= 1 and chinh_an_all >= 1)
    facts["tai_pha_an_active"] = bool(tai_all >= 2 and chinh_an_all >= 1 and _vis(_TAI_NAMES) >= 1)

    # 5. rule-tsuh-14: Thất Sát chế vừa độ & Quan Sát hỗn tạp
    facts["has_that_sat_rule"] = bool(sat_all >= 1)
    facts["over_suppressed_or_mixed"] = bool((chinh_quan_all >= 1 and sat_all >= 1) or _all(_THUC_THUONG_NAMES) >= 3)

    # 6. rule-tsuh-15: Kiến Lộc / Dương Nhận định hướng Tài–Quan–Sát
    facts["has_kien_loc_or_duong_nhan"] = bool(
        nhom_cach in ("loc", "nhan", "kien_loc", "duong_nhan")
        or "kinh_duong" in than_sat_mas
        or ts_phases[1] in _PEAK_PHASES
    )
    facts["lacks_tai_quan_sat_outlet"] = bool(_vis(_TAI_NAMES | _QUAN_SAT_NAMES) == 0)

    # 7. rule-bt-01 đã gắn ở trên khi ty_le != None
    # 8. rule-bt-02: Vòng 12 cung Trường Sinh
    facts["has_truong_sinh_cycle"] = bool(any(ts_phases))
    facts["low_phase_literal_warning"] = bool(any(ph in _LOW_PHASES for ph in ts_phases))

    # 9. rule-bt-03: Lục xung & Mậu Thìn – Mậu Tuất đồng trụ giữ chính vị
    has_clash = False
    same_pillar_earth_clash = False
    for i in range(4):
        for j in range(i + 1, 4):
            if frozenset((branches[i], branches[j])) in LUC_XUNG:
                has_clash = True
                if (
                    stems[i] == stems[j]
                    and BRANCH_ELEMENT.get(branches[i]) == "thổ"
                    and BRANCH_ELEMENT.get(branches[j]) == "thổ"
                ):
                    same_pillar_earth_clash = True
    facts["has_branch_clash_pair"] = has_clash
    facts["clash_same_pillar_root"] = same_pillar_earth_clash

    # 10. rule-bt-04: Tam hợp 3 mắt xích
    has_tam_hop_2 = any(len(br_set & grp) >= 2 for grp in TAM_HOP.values())
    has_tam_hop_3 = any(len(br_set & grp) == 3 for grp in TAM_HOP.values())
    facts["has_tam_hop_candidate"] = has_tam_hop_2
    facts["tam_hop_missing_branch"] = bool(has_tam_hop_2 and not has_tam_hop_3)

    # 11. rule-bt-05: Kiếp sát (ngoại) / Vong thần (nội)
    facts["loss_audit_signal"] = bool(("kiep_sat" in than_sat_mas) or ("vong_than" in than_sat_mas))
    facts["internal_leak_detected"] = bool("vong_than" in than_sat_mas)

    # 12. rule-bt-06: Lộc quá tắc Nhận
    facts["at_peak_loc_stage"] = bool(
        any(ph in _PEAK_PHASES for ph in ts_phases)
        or ("loc_than" in than_sat_mas)
        or ("kinh_duong" in than_sat_mas)
    )
    facts["pushed_past_peak_threshold"] = bool(
        ("kinh_duong" in than_sat_mas) and (ty_le is not None and ty_le >= 65.0)
    )

    # 13. rule-bt-07: Không vong hư thực (key_clash kiểm trụ tháng/ngày dính lục xung với bất kỳ trụ nào khác)
    kv_obj = bt.get("khong_vong") if isinstance(bt.get("khong_vong"), Mapping) else {}
    kv_chi = {str(x) for x in _as_seq(kv_obj.get("chi")) if isinstance(x, str)}
    facts["has_khong_vong_marker"] = bool((kv_chi & br_set) or ("khong_vong" in than_sat_mas))
    key_clash = any(
        frozenset((branches[k], branches[j])) in LUC_XUNG
        for k in (1, 2)
        for j in range(4)
        if j != k
    )
    facts["khong_vong_hits_key_pillar_clash"] = bool((kv_chi & {branches[1], branches[2]}) and key_clash)

    # 14. rule-bt-08: Tam hình cân đối lực
    has_tam_hinh = False
    for i in range(4):
        for j in range(i + 1, 4):
            pair = frozenset((branches[i], branches[j]))
            if branches[i] == branches[j] and branches[i] in TU_HINH:
                has_tam_hinh = True
            elif pair in TUONG_HINH:
                has_tam_hinh = True
            elif any(branches[i] in grp and branches[j] in grp and branches[i] != branches[j] for grp in TAM_HINH_GROUPS):
                has_tam_hinh = True
    facts["has_tam_hinh_pattern"] = has_tam_hinh
    facts["tam_hinh_unbalanced_no_mediator"] = bool(has_tam_hinh and not (_MEDIATOR_STARS & than_sat_mas))

    # 15. rule-bt-09: Đại vận (flag fatalism chỉ nhận từ caller)
    dv_obj = bt.get("dai_van") if isinstance(bt.get("dai_van"), Mapping) else {}
    facts["reading_dai_van_context"] = bool(_as_seq(dv_obj.get("cycles")))
    fatalism_flag = _extract_explicit_bool(chart_data, bt, "dai_van_used_as_fatalism")
    if fatalism_flag is not None:
        facts["dai_van_used_as_fatalism"] = fatalism_flag

    # 16. rule-bt-10: Tuế thương Nhật can vs phạm thượng
    year_el = STEM_ELEMENT.get(stems[0])
    day_el = STEM_ELEMENT.get(dm_stem)
    if year_el and day_el:
        facts["macro_micro_friction"] = bool(
            ELEMENT_CONTROLS.get(year_el) == day_el or ELEMENT_CONTROLS.get(day_el) == year_el
        )
        facts["direct_rule_breaking_conflict"] = bool(ELEMENT_CONTROLS.get(day_el) == year_el)

    # 17. rule-bt-11: Kim Dư chở Lộc
    facts["has_growth_milestone"] = bool(("kim_du" in than_sat_mas) or ("loc_than" in than_sat_mas))
    facts["missing_support_infrastructure"] = bool(("loc_than" in than_sat_mas) and ("kim_du" not in than_sat_mas))

    # 18. rule-bt-12: Thai–Nguyệt căn miêu
    lay_cung = bt.get("lay_cung") if isinstance(bt.get("lay_cung"), Mapping) else {}
    tn = lay_cung.get("thai_nguyen") if isinstance(lay_cung.get("thai_nguyen"), Mapping) else None
    if tn is not None and isinstance(tn.get("chi"), str):
        facts["evaluating_early_foundation"] = True
        tn_chi = tn["chi"]
        facts["foundation_neglected"] = bool(
            any(frozenset((tn_chi, branches[k])) in LUC_XUNG for k in (1, 2))
        )

    # 19. rule-bt-13: Tận pháp vô dân (kìm chế quá tải)
    qs_all = _all(_QUAN_SAT_NAMES)
    facts["control_dosage_check"] = bool(qs_all >= 1)
    facts["control_overload_active"] = bool(
        qs_all >= 3 and (strength_tag == "weak" or (ty_le is not None and ty_le < 40.0))
    )

    # 20. rule-bt-14: Đảo Thực (flag MVP chỉ nhận từ caller)
    facts["has_dao_thuc_loop"] = bool(kieu_all >= 1 and thuc_all >= 1)
    mvp_flag = _extract_explicit_bool(chart_data, bt, "mvp_deadline_enforced")
    if mvp_flag is not None:
        facts["mvp_deadline_enforced"] = mvp_flag

    # 21. rule-bt-15: Tạp khí kho hỗn hợp ở trụ tháng
    m_branch = branches[1]
    is_month_vault = m_branch in _VAULT_BRANCHES
    facts["has_tap_khi_vault"] = is_month_vault
    if is_month_vault:
        m_hidden = {
            item["stem"]
            for item in _as_seq(pillars["month"].get("hidden_stems_with_thap_than"))
            if isinstance(item, Mapping) and isinstance(item.get("stem"), str)
        }
        if not m_hidden:
            m_hidden = {x for x in _as_seq(pillars["month"].get("hidden_stems")) if isinstance(x, str)}
        # Không tính stems[2] (Nhật Chủ) vì theo lệ Tử Bình bản thân Nhật Chủ không phải tàng can "thấu ra".
        exposed_other = {stems[0], stems[1], stems[3]}
        vault_thau = bool(m_hidden & exposed_other)
        vault_opened = any(frozenset((m_branch, branches[j])) in LUC_XUNG for j in (0, 2, 3))
        facts["vault_overwhelmed_unfiltered"] = bool(not vault_thau and not vault_opened)
    else:
        facts["vault_overwhelmed_unfiltered"] = False

    # 22. card-bat-tu-thuc-chung-tn1-tn11: Thực chứng TN1–TN11 & múi giờ lịch sử VN 1942-12-31 23:00 → 1975-06-13
    facts["audit_tn1_tn11_context"] = True
    shift_suspect = _extract_explicit_bool(chart_data, bt, "shift_2h_suspect")
    caller_mien = chart_data.get("birth_mien") if chart_data.get("birth_mien") in MIEN else bt.get("birth_mien")
    tz_raw = bt.get("timezone") if isinstance(bt.get("timezone"), str) else chart_data.get("timezone")
    tz_hist = _check_historical_vn_tz_active(bt.get("birth_datetime_local"), tz_raw, caller_mien)
    if shift_suspect is True:
        facts["birth_tz_1943_1975_south_or_shift_2h"] = True
    elif tz_hist is not None:
        facts["birth_tz_1943_1975_south_or_shift_2h"] = tz_hist

    return facts
