# -*- coding: utf-8 -*-
"""Bộ dựng cờ tất định *Hiệp Kỷ Biện Phương Thư* cho 36 thẻ AST Trạch Nhật (0-LLM, Zero-PII, fail-closed).

Phạm vi độc quyền (Wave 2 `decisions/0058`):
- Không nhập/gọi `sxtwl` hay sửa `engine/phong_thuy/trach_nhat.py`, `chart_facts_tnow.py`.
- Chỉ biến đổi `day_payload` (đầu ra từ `analyze_trach_nhat_day` hoặc cấu trúc tương đương)
  và `caller_flags` tường minh thành từ điển sự thật cho 36 thẻ AST của
  `pack_trach_nhat_hiep_ky_mo_rong.json` (`school="phong_thuy"`).

Công thức lịch pháp *Hiệp Kỷ* (PUBLIC-DOMAIN):
- Tuế Đức / Tuế Đức Hợp (`考原`): dương can năm tự đắc (`tue_duc = year_stem`,
  `tue_duc_hop = (year_stem + 5) % 10`); âm can năm tòng hợp (`tue_duc = (year_stem + 5) % 10`,
  `tue_duc_hop = year_stem`).
- Quan Phù / Bạch Hổ Tam Hợp (`歲三合也，太歲之引從也`):
  `tien_quan_phu = (year_branch + 4) % 12`, `hau_bach_ho = (year_branch + 8) % 12`.
- 12 Kiến Trừ 0-based: `(day_branch - month_branch) % 12` (`5` = Chấp/Tiểu Hao xung `11` Bế,
  `8` = Thành/Thiên Hỷ, `10` = Khai, `11` = Bế, `0` = Kiến, `6` = Phá).
- Thiên Y: `(month_branch - 4) % 12` (độc lập đối chiếu với `truc_idx == 8`).
- Tuế Phá: `(year_branch + 6) % 12`.
"""
from __future__ import annotations

import math
import unicodedata
from typing import Any, Mapping

STEMS: tuple[str, ...] = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES: tuple[str, ...] = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
KIEN_TRU_TEN: tuple[str, ...] = (
    "Kiến", "Trừ", "Mãn", "Bình", "Định", "Chấp",
    "Phá", "Nguy", "Thành", "Thu", "Khai", "Bế",
)

_STEM_TO_IDX: dict[str, int] = {unicodedata.normalize("NFC", s).lower(): i for i, s in enumerate(STEMS)}
_BRANCH_TO_IDX: dict[str, int] = {unicodedata.normalize("NFC", b).lower(): i for i, b in enumerate(BRANCHES)}
_TRUC_NAME_SET: frozenset[str] = frozenset(KIEN_TRU_TEN)
_ALLOWED_OWNER_CLASH_TYPES: frozenset[str] = frozenset({"binh_hoa", "luc_xung_chi", "thien_khac_dia_xung"})
_HOSTILE_OWNER_CLASH_TYPES: frozenset[str] = frozenset({"luc_xung_chi", "thien_khac_dia_xung"})

TRACH_NHAT_ALLOWED_WORK_GROUPS: frozenset[str] = frozenset({
    "bao_tri_chot_so",
    "doi_ngoai",
    "doi_noi",
    "thao_do_don_dep",
    "thu_chi",
})

# 14 cờ lịch pháp tất định suy trực tiếp từ `day_payload` (không cho `caller_flags` ghi đè).
TRACH_NHAT_CALENDAR_FLAGS: frozenset[str] = frozenset({
    "trach_nhat_buoc_tu_nguyet_kien",
    "trach_nhat_can_tue_duc_duong",
    "trach_nhat_can_tue_duc_hop_am",
    "trach_nhat_canh_tam_hop",
    "trach_nhat_chi_thang",
    "trach_nhat_co_tieu_hao",
    "trach_nhat_gap_tue_pha",
    "trach_nhat_nam_can",
    "trach_nhat_nhat_xung",
    "trach_nhat_ten_truc",
    "trach_nhat_thien_y_check",
    "trach_nhat_tieu_hao_xung_be",
    "trach_nhat_tue_duc_check",
    "trach_nhat_tue_duc_hop_pair",
})

# 50 cờ ngữ cảnh / kiểm chứng / đảo chiều CHỈ nhận tường minh từ `caller_flags` (fail-closed).
TRACH_NHAT_EXPLICIT_FLAGS: frozenset[str] = frozenset({
    "trach_nhat_an_toan_thi_cong_dat",
    "trach_nhat_ap_dung_may_moc_do_thi",
    "trach_nhat_ap_dung_tham_di_van_su",
    "trach_nhat_bo_qua_ngu_hanh_va_thoi_tiet",
    "trach_nhat_bo_qua_tong_ket_cu",
    "trach_nhat_boi_canh_hau_can",
    "trach_nhat_check_nguyet_can_hop",
    "trach_nhat_chenh_lech_thoi_tiet_rui_ro",
    "trach_nhat_chi_chep_bang_cu",
    "trach_nhat_chi_chon_ngay_khai",
    "trach_nhat_chi_nhin_mot_chi_don_le",
    "trach_nhat_chua_tich_luy_nen",
    "trach_nhat_chua_xac_dinh_tinh_chat_viec",
    "trach_nhat_chuyen_pha_be_sang_kien",
    "trach_nhat_coi_la_ngay_hiem_dac_biet",
    "trach_nhat_coi_thien_hy_la_hiem",
    "trach_nhat_coi_truc_la_quyen_nang_doc_lap",
    "trach_nhat_da_ra_soat_ngan_sach",
    "trach_nhat_dieu_khoan_tai_chinh_chac",
    "trach_nhat_doi_chieu_thong_thu",
    "trach_nhat_dung_bang_mua_mau_thuan",
    "trach_nhat_gan_chi_duc_cho_thang",
    "trach_nhat_giay_to_da_du",
    "trach_nhat_gop_cung_mot_loai",
    "trach_nhat_gop_quan_phu_thang_nam",
    "trach_nhat_hang_muc_pha_tho_qua_tai",
    "trach_nhat_hoan_tat_khoa_kho",
    "trach_nhat_khai_be_baserate_check",
    "trach_nhat_kiem_tra_12_truc",
    "trach_nhat_kien_pha_baserate_check",
    "trach_nhat_lap_lich_ca_thang",
    "trach_nhat_mo_rong_tiep_thi_lon",
    "trach_nhat_muc_dich_suc_khoe",
    "trach_nhat_nhom_viec",
    "trach_nhat_phoi_hop_nhi_khi",
    "trach_nhat_quan_phu_baserate_check",
    "trach_nhat_soat_quan_phu_nguon",
    "trach_nhat_suy_dien_kien_tung_cung",
    "trach_nhat_tach_thien_y_khoi_thien_hy",
    "trach_nhat_tam_ly_lo_so_cuc_doan",
    "trach_nhat_thieu_du_lieu_dia_chi",
    "trach_nhat_thieu_nguyet_kien_thuc",
    "trach_nhat_tinh_huong_cap_cuu",
    "trach_nhat_tinh_huong_khan_cap",
    "trach_nhat_tron_nguyet_can_voi_tue_duc",
    "trach_nhat_tieu_hao_baserate_check",
    "trach_nhat_tieu_hao_so_sanh_chi_duc",
    "trach_nhat_xem_la_ngay_bo_di",
    "trach_nhat_xet_son_huong_tu_tao",
    "trach_nhat_thien_y_baserate_check",
})

_NON_BOOL_EXPLICIT_FLAGS: frozenset[str] = frozenset({
    "trach_nhat_nhom_viec",
    "trach_nhat_chenh_lech_thoi_tiet_rui_ro",
})


def _norm_nfc_lower(raw: Any) -> str:
    if not isinstance(raw, str):
        return ""
    return " ".join(unicodedata.normalize("NFC", raw).strip().lower().split())


def _parse_can_chi(raw: Any) -> tuple[int | None, int | None]:
    """Tách chuỗi `Can Chi` (vd `'Đinh Mùi'`) giữ nguyên dấu tiếng Việt; sai dạng trả `(None, None)`."""
    norm = _norm_nfc_lower(raw)
    parts = norm.split()
    if len(parts) != 2:
        return None, None
    return _STEM_TO_IDX.get(parts[0]), _BRANCH_TO_IDX.get(parts[1])


def _parse_branch(raw: Any) -> int | None:
    return _BRANCH_TO_IDX.get(_norm_nfc_lower(raw))


def _resolve_truc_idx(
    raw_truc: Any,
    day_branch_idx: int | None,
    month_branch_idx: int | None,
) -> int | None:
    derived_idx = (
        (day_branch_idx - month_branch_idx) % 12
        if day_branch_idx is not None and month_branch_idx is not None
        else None
    )

    raw_idx: int | None = None
    raw_ten_norm = ""
    if isinstance(raw_truc, Mapping):
        cand_idx = raw_truc.get("index")
        if cand_idx is not None:
            if type(cand_idx) is not int or not (0 <= cand_idx <= 11):
                return None
            raw_idx = cand_idx
        cand_ten = raw_truc.get("ten")
        if cand_ten is not None:
            if type(cand_ten) is not str:
                return None
            raw_ten_norm = _norm_nfc_lower(cand_ten)
            if not raw_ten_norm:
                return None

    # Mâu thuẫn giữa `truc.index` và phép trừ chi ngày − chi tháng → fail-closed.
    if derived_idx is not None and raw_idx is not None and derived_idx != raw_idx:
        return None

    truc_idx = derived_idx if derived_idx is not None else raw_idx
    if truc_idx is None:
        return None

    if raw_ten_norm:
        expected_name = KIEN_TRU_TEN[truc_idx]
        if expected_name not in _TRUC_NAME_SET or _norm_nfc_lower(expected_name) != raw_ten_norm:
            return None

    return truc_idx


def _tue_duc_pair_indices(year_stem_idx: int) -> tuple[int, int]:
    """Trả `(tue_duc_idx, tue_duc_hop_idx)` theo nguyên lý Dương tự đắc — Âm tòng hợp."""
    if year_stem_idx % 2 == 0:  # Dương can: Giáp/Bính/Mậu/Canh/Nhâm
        return year_stem_idx, (year_stem_idx + 5) % 10
    return (year_stem_idx + 5) % 10, year_stem_idx  # Âm can: Ất/Đinh/Kỷ/Tân/Quý


def hiep_ky_signals(day_payload: Mapping[str, Any] | None) -> dict[str, Any]:
    """Tính tất định tín hiệu lịch pháp *Hiệp Kỷ* từ `day_payload` (0-LLM, Zero-PII, fail-closed).

    Chỉ đọc các trường cấu trúc lịch (`can_chi.year`, `can_chi.day`, `tiet_khi.month_branch`,
    `truc`, `owner_compatibility.loai`). Không đọc hay xuất `birth_year`, `date`, hay `ghi_chu`.
    """
    if not isinstance(day_payload, Mapping) or not day_payload:
        return {}

    can_chi = day_payload.get("can_chi")
    tiet_khi = day_payload.get("tiet_khi")
    can_chi_map = can_chi if isinstance(can_chi, Mapping) else {}
    tiet_khi_map = tiet_khi if isinstance(tiet_khi, Mapping) else {}

    year_stem_idx, year_branch_idx = _parse_can_chi(can_chi_map.get("year"))
    day_stem_idx, day_branch_idx = _parse_can_chi(can_chi_map.get("day"))
    month_branch_idx = _parse_branch(tiet_khi_map.get("month_branch"))
    truc_idx = _resolve_truc_idx(day_payload.get("truc"), day_branch_idx, month_branch_idx)

    flags: dict[str, Any] = {}
    out: dict[str, Any] = {}

    if year_stem_idx is not None:
        tue_duc_idx, tue_duc_hop_idx = _tue_duc_pair_indices(year_stem_idx)
        out["year_stem"] = STEMS[year_stem_idx]
        out["tue_duc"] = STEMS[tue_duc_idx]
        out["tue_duc_hop"] = STEMS[tue_duc_hop_idx]
        flags["trach_nhat_nam_can"] = STEMS[year_stem_idx]

        if day_stem_idx is not None:
            out["day_stem"] = STEMS[day_stem_idx]
            flags["trach_nhat_can_tue_duc_duong"] = day_stem_idx == tue_duc_idx
            flags["trach_nhat_can_tue_duc_hop_am"] = day_stem_idx == tue_duc_hop_idx
            flags["trach_nhat_tue_duc_check"] = True
            flags["trach_nhat_tue_duc_hop_pair"] = day_stem_idx in (tue_duc_idx, tue_duc_hop_idx)
    elif day_stem_idx is not None:
        out["day_stem"] = STEMS[day_stem_idx]

    if year_branch_idx is not None:
        tien_quan_phu_idx = (year_branch_idx + 4) % 12
        hau_bach_ho_idx = (year_branch_idx + 8) % 12
        tue_pha_idx = (year_branch_idx + 6) % 12
        out["year_branch"] = BRANCHES[year_branch_idx]
        out["tien_quan_phu"] = BRANCHES[tien_quan_phu_idx]
        out["hau_bach_ho"] = BRANCHES[hau_bach_ho_idx]
        out["tue_pha"] = BRANCHES[tue_pha_idx]

        if day_branch_idx is not None:
            out["day_branch"] = BRANCHES[day_branch_idx]
            flags["trach_nhat_gap_tue_pha"] = day_branch_idx == tue_pha_idx
            if day_branch_idx == tien_quan_phu_idx:
                flags["trach_nhat_canh_tam_hop"] = "tien_quan_phu"
            elif day_branch_idx == hau_bach_ho_idx:
                flags["trach_nhat_canh_tam_hop"] = "hau_bach_ho"
    elif day_branch_idx is not None:
        out["day_branch"] = BRANCHES[day_branch_idx]

    if month_branch_idx is not None:
        thien_y_idx = (month_branch_idx - 4) % 12
        out["month_branch"] = BRANCHES[month_branch_idx]
        out["thien_y"] = BRANCHES[thien_y_idx]
        flags["trach_nhat_chi_thang"] = BRANCHES[month_branch_idx]
        if day_branch_idx is not None:
            flags["trach_nhat_thien_y_check"] = day_branch_idx == thien_y_idx

    if truc_idx is not None:
        out["truc_index"] = truc_idx
        out["ten_truc"] = KIEN_TRU_TEN[truc_idx]
        flags["trach_nhat_buoc_tu_nguyet_kien"] = truc_idx
        flags["trach_nhat_ten_truc"] = KIEN_TRU_TEN[truc_idx]
        flags["trach_nhat_co_tieu_hao"] = truc_idx == 5
        flags["trach_nhat_tieu_hao_xung_be"] = truc_idx == 5

    owner_compat = day_payload.get("owner_compatibility")
    if isinstance(owner_compat, Mapping):
        loai = owner_compat.get("loai")
        if type(loai) is str and loai in _ALLOWED_OWNER_CLASH_TYPES:
            flags["trach_nhat_nhat_xung"] = loai in _HOSTILE_OWNER_CLASH_TYPES

    if not flags:
        return {}

    out["flags"] = flags
    return out


def _validate_explicit_flags(caller_flags: Mapping[str, Any] | None) -> dict[str, Any]:
    if not isinstance(caller_flags, Mapping):
        return {}
    validated: dict[str, Any] = {}
    for key, val in caller_flags.items():
        if type(key) is not str or key not in TRACH_NHAT_EXPLICIT_FLAGS:
            continue
        if key == "trach_nhat_nhom_viec":
            if type(val) is str and val in TRACH_NHAT_ALLOWED_WORK_GROUPS:
                validated[key] = val
        elif key == "trach_nhat_chenh_lech_thoi_tiet_rui_ro":
            if type(val) in (int, float) and math.isfinite(val):
                validated[key] = val
        elif key not in _NON_BOOL_EXPLICIT_FLAGS and type(val) is bool:
            validated[key] = val
    return validated


def extract_trach_nhat_facts(
    day_payload: dict[str, Any] | None,
    caller_flags: dict[str, Any] | None = None,
    *,
    include_school_active: bool = True,
) -> dict[str, Any]:
    """Dựng từ điển sự thật Trạch Nhật (0-LLM, Zero-PII, fail-closed).

    - `day_payload` rỗng, sai kiểu, hoặc không có trường lịch hợp lệ → trả `{}` KHÔNG có `school_active`.
    - `caller_flags` không thể ghi đè `school_active` hay các cờ trong `TRACH_NHAT_CALENDAR_FLAGS`.
    """
    signals = hiep_ky_signals(day_payload)
    cal_flags = signals.get("flags")
    if not cal_flags:
        return {}

    facts: dict[str, Any] = {}
    if include_school_active:
        facts["school_active"] = True
    facts.update(cal_flags)
    facts.update(_validate_explicit_flags(caller_flags))
    return facts
