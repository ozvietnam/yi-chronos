"""Luận giải tổng hợp Bát Tự (Comprehensive interpretation engine).

Synthesize the multi-layer output of `cast_bat_tu` into a structured narrative
that respects the paradigm taught by Thiệu Vĩ Hoa & Trần Viên in
_Dự đoán theo Tứ trụ_ (NXB Văn hóa Thông tin, 1994):

- Tử Bình KHÔNG predict-tool ("anh sẽ giàu/nghèo").
- Tử Bình = đọc cấu trúc khí bẩm sinh + lưu biến → tri mệnh → BỔ cân bằng.
- "Mệnh cố kết, vận lưu biến" (cùng paradigm Tử Vi Iron Rule #6 — CƠ + BIẾN).

10 patterns encoded (from Chương 3 sách Thiệu Vĩ Hoa, tr. 50-100):
1. 5 quy tắc Vượng Thân — verify day_master.strength_tag
2. Sinh-Khắc 10 Thần dynamic — detect favorable combinations
3. "Vật đến cực tất quay trở lại" — warn excess (count > 4)
4. Công năng 4 cánh của mỗi Thần — encode as narrative
5. Tâm tính positive + negative — from dominant Thập Thần
6. "Tài bị Kiếp đoạt" — warn Tài + Kiếp Tài combination
7. "Thương Quan kiến Quan" — major warning
8. "Thực Thần chế Sát" / "Ấn hóa Sát" — favorable combinations
9. Thông quan — detect 2 opposing elements + suggest mediator
10. "Có thuốc" — Day Master vs Dụng Thần alignment with current Đại Vận

Output: dict ready for JSON serialization to /api/bat-tu/luan-giai endpoint.

Reference: docs/design/bat-tu-thieu-vi-hoa-tham-nhuan.md (Phần C).
"""

from __future__ import annotations


from .constants import STEM_ELEMENT, THAP_THAN_MEANING


# ─── Các mục hiện trên trang: ghép từ phép tính và lời sách (xem luan_theo_sach.py, so_luan.py) ──────────────

from .luan_theo_sach import (
    PARADIGM_GUARD,
    bo_huong_recommendations as _bo_huong_recommendations,
    compose_closing as _compose_closing_theo_sach,
    compose_overview as _compose_overview,
    detect_favorable_combinations as _detect_favorable_combinations,
    detect_warnings as _detect_warnings,
    luan_cach_cuc as _luan_cach_cuc,
    luan_cuong_do as _luan_cuong_do,
    luan_dai_van_current as _luan_dai_van_current,
    luan_dung_than as _luan_dung_than,
    luan_extreme_pattern as _luan_extreme_pattern,
    luan_ngu_hanh as _luan_ngu_hanh,
    luan_than_sat as _luan_than_sat,
    luan_thap_than_pattern as _luan_thap_than_pattern,
    luan_truong_sinh as _luan_truong_sinh,
)


def _detect_thong_quan(state: dict) -> dict | None:
    """Sách chỉ nhắc «thông quan» trong từng dòng dụng thần (tr. 383); không có phép dò riêng nên mục này để trống."""
    return None


def _analyze_nu_menh_in_state(state: dict) -> dict | None:
    """Nữ Mệnh — Trích Thiên Tủy Ch.6 (chỉ chạy nếu gender=nu)."""
    from .nu_menh import analyze_nu_menh
    gender = (state.get("gender") or "").lower()
    if gender not in ("nu", "female", "f"):
        return None
    try:
        return analyze_nu_menh(state, gender)
    except Exception:
        return None


def _detect_chan_doai_in_state(state: dict) -> dict | None:
    """Chấn Đoài 5 lý lẽ Mộc-Kim — Trích Thiên Tủy Ch.33."""
    from .chan_doai_kham_ly import analyze_chan_doai
    from .constants import BRANCH_ELEMENT, STEM_ELEMENT
    assess = state.get("ngu_hanh", {}).get("day_master_assessment", {})
    dm_el = (assess.get("day_master_element") or "").lower()
    pillars = state.get("tu_tru", {}).get("pillars", {})
    month_branch = pillars.get("month", {}).get("branch")
    # Check has Kim (stem, branch chính khí, hidden stems)
    has_kim = False
    for pos in ("year", "month", "day", "hour"):
        p = pillars.get(pos, {})
        if STEM_ELEMENT.get(p.get("stem", ""), "").lower() == "kim":
            has_kim = True; break
        if BRANCH_ELEMENT.get(p.get("branch", ""), "").lower() == "kim":
            has_kim = True; break
        # Hidden stems
        for h in p.get("hidden_stems", []) or []:
            hs = h.get("stem") if isinstance(h, dict) else h
            if STEM_ELEMENT.get(hs, "").lower() == "kim":
                has_kim = True; break
        if has_kim:
            break
    if not dm_el or not month_branch:
        return None
    try:
        return analyze_chan_doai(dm_el, month_branch, has_kim)
    except Exception:
        return None


def _detect_kham_ly_in_state(state: dict) -> dict | None:
    """Khảm Ly Thủy-Hỏa giao tế — Trích Thiên Tủy Ch.34."""
    from .chan_doai_kham_ly import analyze_kham_ly
    assess = state.get("ngu_hanh", {}).get("day_master_assessment", {})
    dm_el = (assess.get("day_master_element") or "").lower()
    pillars = state.get("tu_tru", {}).get("pillars", {})
    if not dm_el or not pillars:
        return None
    try:
        return analyze_kham_ly(dm_el, pillars)
    except Exception:
        return None


def _classify_tq_kq_in_state(state: dict) -> dict | None:
    """Thương Quan kiến Quan 8 patterns — Trích Thiên Tủy Ch.22."""
    from .cach_dung_than_ttt import classify_thuong_quan_kien_quan
    try:
        return classify_thuong_quan_kien_quan(state)
    except Exception:
        return None


def _detect_vuong_suy_paradox_in_state(state: dict) -> dict | None:
    """Vượng Suy Điên Đảo — 20 lý lẽ Trích Thiên Tủy Ch.17."""
    from .vuong_suy_dao_nghich import detect_vuong_suy_paradox
    counts = state.get("ngu_hanh", {}).get("counts", {})
    assess = state.get("ngu_hanh", {}).get("day_master_assessment", {})
    day_el = assess.get("day_master_element", "")
    if not counts or not day_el:
        return None
    try:
        return detect_vuong_suy_paradox(day_el, counts)
    except Exception:
        return None


def _detect_nhi_khi_in_state(state: dict) -> dict | None:
    """Nhị Khí Thành Tượng — Trích Thiên Tủy Chương 11."""
    from .nhi_khi_thanh_tuong import detect_nhi_khi_thanh_tuong
    counts = state.get("ngu_hanh", {}).get("counts", {})
    assess = state.get("ngu_hanh", {}).get("day_master_assessment", {})
    day_el = assess.get("day_master_element", "")
    if not counts or not day_el:
        return None
    try:
        return detect_nhi_khi_thanh_tuong(counts, day_el)
    except Exception:
        return None


def _detect_tam_hoi_in_state(state: dict) -> list[dict]:
    """Tam Hội Cục — Trích Thiên Tủy Chương 8."""
    from .luu_nien import detect_tam_hoi
    pillars = state.get("tu_tru", {}).get("pillars", {})
    if not pillars:
        return []
    try:
        return detect_tam_hoi(pillars)
    except Exception:
        return []


def _build_paradigm_notes(state: dict) -> dict:
    """Paradigm cross-reference khi engine có pattern bị 1 trường phái bác bỏ.

    Trích Thiên Tủy bình chú (Nhậm Thiết Tiều, Ch.8) BÁC BỎ:
    - Tương Hình (Tý Mão, Dần Tỵ Thân, Sửu Tuất Mùi) → 'lầm lỗi lớn'
    - Lục Hại (xuyên hại) → 'không tương khắc'
    - Tương Phá → 'không thuộc ở kinh, nên cớ bỏ vậy'

    Vẫn giữ: chỉ Xung mới có thật.

    Engine output Tương Hình từ luu_nien.py vẫn theo Thiệu Vĩ Hoa tradition.
    Note paradigm difference cho user biết.
    """
    notes = []
    # Detect if any Tương Hình / Lục Hại being output
    pillars = state.get("tu_tru", {}).get("pillars", {})
    if not pillars:
        return {"notes": notes}
    try:
        from .luu_nien import LUC_HAI
        branches = [p.get("branch") for pos in ("year", "month", "day", "hour")
                    for p in [pillars.get(pos, {})] if p.get("branch")]
        has_hinh = False
        has_hai = False
        for i, b1 in enumerate(branches):
            for b2 in branches[i+1:]:
                pair = frozenset([b1, b2])
                if pair in LUC_HAI:
                    has_hai = True
                if any(b1 in g and b2 in g for g in [
                    frozenset(["Dần","Tỵ","Thân"]),
                    frozenset(["Sửu","Tuất","Mùi"]),
                    frozenset(["Tý","Mão"]),
                ]):
                    has_hinh = True
        if has_hinh or has_hai:
            notes.append({
                "type": "paradigm_cross_ref",
                "subject": "Tương Hình / Lục Hại",
                "narrative": (
                    "⚠️ Tứ Trụ có pattern **Tương Hình hoặc Lục Hại**. "
                    "Engine output theo paradigm Thiệu Vĩ Hoa (truyền thống nhị Quan Bình "
                    "+ Tử Bình hiện đại). Tuy nhiên **Trích Thiên Tủy bình chú** (Nhậm Thiết Tiều, "
                    "Ch.8) BÁC BỎ Tương Hình + Lục Hại là 'lầm lỗi lớn, ngụy luận'. "
                    "Theo Trích Thiên Tủy chỉ XUNG mới có thật. "
                    "Anh có thể xem narrative Tương Hình như TÍN HIỆU CẢNH BÁO MỀM, "
                    "không phải verdict tuyệt đối."
                ),
                "sources": [
                    "Engine output: Thiệu Vĩ Hoa 'Dự đoán theo Tứ Trụ' tr.144 + Tử Bình tradition",
                    "Counter: Nhậm Thiết Tiều, 'Trích Thiên Tủy bình chú' Ch.8 Địa Chi",
                ],
            })
    except Exception:
        pass
    return {"notes": notes}


def _luan_thong_can_in_state(state: dict) -> dict:
    """Thông Căn analysis — Trích Thiên Tủy paradigm."""
    from .thong_can import analyze_all_thong_can, summarize_day_master_thong_can
    pillars = state.get("tu_tru", {}).get("pillars", {})
    if not pillars:
        return {}
    try:
        all_stems = analyze_all_thong_can(pillars)
        day_master = summarize_day_master_thong_can(pillars)
        return {
            "all_stems": all_stems,
            "day_master": day_master,
            "paradigm_source": "Trích Thiên Tủy bình chú — Nhậm Thiết Tiều, Chương 3 Nhân Đạo",
        }
    except Exception as e:
        return {"_error": str(e)[:200]}


def _luan_hoa_giai_in_state(state: dict, current_age: int | None = None) -> dict:
    """Wrap hoa_giai.luan_hoa_giai — auto-resolve Lưu Niên chi from current_age + Dai Van."""
    from .hoa_giai import luan_hoa_giai
    # Try to get current Lưu Niên chi from dai_van (current_year branch)
    current_chi = None
    dai_van = state.get("dai_van", {})
    if isinstance(dai_van, dict):
        current_chi = dai_van.get("current_year_branch")
    try:
        return luan_hoa_giai(state, current_luu_nien_chi=current_chi)
    except Exception as e:
        return {"_error": str(e)[:200]}


def _luan_cha_me_in_state(state: dict) -> dict:
    """Luận cha mẹ from Tứ Trụ — paradigm Thiệu Vĩ Hoa Tập 2 Ch.12-13."""
    from .cha_me import luan_cha_me
    try:
        return luan_cha_me(state)
    except Exception as e:
        return {"patterns": [], "narrative": "", "paradigm_guard": "", "_error": str(e)[:200]}


def _detect_can_hoa_hop_in_state(state: dict) -> list[dict]:
    """Wrap luu_nien.detect_can_hoa_hop with state's pillars."""
    from .luu_nien import detect_can_hoa_hop
    pillars = state.get("tu_tru", {}).get("pillars", {})
    if not pillars:
        return []
    try:
        return detect_can_hoa_hop(pillars)
    except Exception:
        return []


def _detect_tai_lo_vs_tang(state: dict) -> dict | None:
    """Tài Tinh lộ vs tàng — paradigm Thiệu Vĩ Hoa tr. 123.

    - Tài lộ + vượng → khẳng khái, đại phóng (nhưng kị Tỉ Kiếp = bị cướp đoạt)
    - Tài tàng (có mộ kho) → giàu mà biển lận, nhỏ nhen
    - Vừa lộ vừa tàng → tích lũy + không mất đại phóng (ưu thế)
    """
    pillars = state.get("tu_tru", {}).get("pillars", {})
    if not pillars:
        return None
    # Find Tài Tinh positions
    tai_lo_pillars = []      # stems showing Chính Tài / Thiên Tài
    tai_tang_pillars = []    # hidden stems showing Tài
    for pos in ("year", "month", "day", "hour"):
        p = pillars.get(pos, {})
        stem_tt = p.get("stem_thap_than", "")
        if "Tài" in stem_tt and "Kiếp" not in stem_tt:
            tai_lo_pillars.append(pos)
        for h in p.get("hidden_stems_thap_than", []) or []:
            tt = h.get("thap_than", "") if isinstance(h, dict) else str(h)
            if "Tài" in tt and "Kiếp" not in tt:
                tai_tang_pillars.append(pos)
                break

    has_lo = len(tai_lo_pillars) > 0
    has_tang = len(tai_tang_pillars) > 0
    if not (has_lo or has_tang):
        return None

    if has_lo and has_tang:
        pattern = "ca_lo_va_tang"
        narrative = (
            "**Tài lộ + Tàng kết hợp** ⭐ — vừa tích lũy được, vừa giữ được sự đại phóng. "
            "Thiệu Vĩ Hoa tr. 123: 'Vừa có can tàng, can lộ — có thể tích lũy lại không bị mất đại phóng.'"
        )
    elif has_lo:
        pattern = "chi_lo"
        narrative = (
            "**Tài lộ** trên thiên can — khẳng khái, đại phóng với tiền bạc. "
            "⚠️ Kị Tỉ Kiếp xung khắc — Đại Vận / Lưu Niên gặp Tỉ Kiếp = nguy cơ bị cướp đoạt / hợp tác đổ vỡ."
        )
    else:
        pattern = "chi_tang"
        narrative = (
            "**Tài tàng** trong địa chi (mộ kho) — của giấu kín, có xu hướng biển lận, dè sẻn. "
            "Thiệu Vĩ Hoa: 'càng giàu càng nhỏ nhen' nếu chỉ có tàng không lộ."
        )
    return {
        "pattern": pattern,
        "tai_lo_pillars": tai_lo_pillars,
        "tai_tang_pillars": list(set(tai_tang_pillars)),
        "narrative": narrative,
    }


def _detect_sat_tang_an_thau(state: dict) -> dict | None:
    """Sát tàng + Ấn thấu — paradigm Thiệu Vĩ Hoa tr. 123.

    'Người địa chi tàng Sát, thiên can thấu Ấn — bộ mặt hiền từ, tâm dạ độc ác.'
    """
    pillars = state.get("tu_tru", {}).get("pillars", {})
    if not pillars:
        return None
    sat_in_chi = []
    an_in_can = []
    for pos in ("year", "month", "day", "hour"):
        p = pillars.get(pos, {})
        stem_tt = p.get("stem_thap_than", "")
        if "Ấn" in stem_tt:  # Chính Ấn / Thiên Ấn (Kiêu)
            an_in_can.append(pos)
        for h in p.get("hidden_stems_thap_than", []) or []:
            tt = h.get("thap_than", "") if isinstance(h, dict) else str(h)
            if "Thất Sát" in tt:
                sat_in_chi.append(pos)
                break
    if not (sat_in_chi and an_in_can):
        return None
    return {
        "sat_in_chi_pillars": sat_in_chi,
        "an_in_can_pillars": an_in_can,
        "narrative": (
            "**Sát tàng + Ấn thấu** ⚠️ — Thiệu Vĩ Hoa tr. 123: "
            "'bộ mặt hiền từ, tâm dạ độc ác'. "
            "Cấu trúc này KHÔNG predict tĩnh — chỉ cảnh báo xu hướng bề ngoài hoà nhã nhưng có thể "
            "ẩn giấu sát khí. Lưu ý khi đánh giá người bằng vẻ ngoài. "
            "Mặt tốt: tu dưỡng đúng cách → trí huệ sâu, có khả năng quyết đoán cứng rắn khi cần."
        ),
    }


def _build_dung_than_cascade(state: dict) -> list[dict]:
    """Các bậc dụng thần sách nêu cho trường hợp của lá (Thiệu Vĩ Hoa, tr. 378–386)."""
    return list((state.get("dung_than") or {}).get("thu_tu") or [])


def _detect_tu_tru_kho(state: dict) -> dict | None:
    """Tứ Trụ KHÔ — mệnh cục thiếu 2+ ngũ hành (Thiệu Vĩ Hoa tr. 108).

    Paradigm: "Tứ trụ rất khô, ngoài Tài Tinh ra không có gì có thể giải cứu."
    KHÔNG predict-tool — KHÔNG output "khó nuôi/chết yếu". Chỉ output WARNING
    + suggest điều hòa qua môi trường + hành động.
    """
    counts = state.get("ngu_hanh", {}).get("counts", {})
    if not counts:
        return None
    missing = [el for el in ("kim", "mộc", "thủy", "hỏa", "thổ") if counts.get(el, 0) == 0]
    if len(missing) < 2:
        return None
    # Severity by số hành thiếu
    sev = "critical" if len(missing) >= 3 else "high"
    return {
        "missing_elements": missing,
        "missing_count": len(missing),
        "severity": sev,
        "narrative": (
            f"**Tứ Trụ KHÔ** ⚠️ — mệnh cục thiếu {len(missing)} hành: "
            f"{', '.join(m.title() for m in missing)}. "
            f"Thiệu Vĩ Hoa tr. 108: _'Tứ trụ rất khô, ngoài Tài Tinh ra không có gì giải cứu.'_ "
            f"Paradigm KHÔNG predict tĩnh — đây là **TÍN HIỆU cân bằng** qua môi trường + hành động: "
            f"chọn nghề / nơi ở / quan hệ có nhiều {' + '.join(missing)} để bổ hành thiếu. "
            f"Đặc biệt chú ý sức khoẻ liên quan các hành missing (xem mục Sức Khoẻ)."
        ),
    }


def _tinh_cach_theo_sach(state: dict) -> dict:
    """Câu của chương 22 «Tính cách» (tr. 573–582) có điều kiện khớp với lá, kèm lời tác giả dặn ở cuối chương."""
    from . import so_doi_song as SD
    goi = SD.goi_muc(state, "tinh_cach", None, "chương 22 «Tính cách»")
    return {
        **goi,
        "loi_mo": {"cau": SD.LOI_MO_TINH_CACH, "trang": SD.TRANG_LOI_MO_TINH_CACH},
        "loi_dan": {"cau": SD.LOI_DAN_TINH_CACH, "trang": SD.TRANG_LOI_DAN_TINH_CACH},
        "chua_chep": (
            "Sổ mới chép những câu máy xét được bằng phép tính. Chưa chép: bảng cá tính theo mức vượng, nhược của "
            "hành nhật chủ (tr. 578–581), vì sách không cho mốc của các mức «vượng quá, vượng vừa, vừa phải, nhược "
            "quá»; mười câu lấy tên dụng thần làm điều kiện (tr. 581), vì dụng thần máy chọn mới trùng 16 trên 40 "
            "lá sách tự luận; và các câu chê nặng lời về hạnh kiểm."),
    }


def _compose_closing(state: dict) -> str:
    return _compose_closing_theo_sach(state)


# ─── Public API ─────────────────────────────────────────────────────────────


METHOD_ID = "bat_tu_luan_giai_v1"
from .luan_theo_sach import SOURCE_REF  # noqa: E402


def compose_luan_giai(bat_tu_state: dict, current_age: int | None = None) -> dict:
    """Synthesize a comprehensive Bát Tự interpretation in paradigm tone.

    Args:
        bat_tu_state: Output of `cast_bat_tu(...)` — contains pillars, day_master,
            ngu_hanh, cach_cuc, dung_than, truong_sinh, than_sat, dai_van, etc.
        current_age: Optional. If provided, will identify current Đại Vận cycle.

    Returns:
        Dict with structured narrative sections, ready for JSON API response.
    """
    if "tu_tru" not in bat_tu_state:
        raise ValueError("bat_tu_state must contain 'tu_tru' key (from cast_bat_tu)")

    result = {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "paradigm_guard": PARADIGM_GUARD,
        "overview": _compose_overview(bat_tu_state),
        "cuong_do_nhat_chu": _luan_cuong_do(bat_tu_state),
        "ngu_hanh_balance": _luan_ngu_hanh(bat_tu_state),
        "cach_cuc_luan": _luan_cach_cuc(bat_tu_state),
        "extreme_pattern_luan": _luan_extreme_pattern(bat_tu_state),
        "dung_than_luan": _luan_dung_than(bat_tu_state),
        "thap_than_pattern": _luan_thap_than_pattern(bat_tu_state),
        "favorable_combinations": _detect_favorable_combinations(bat_tu_state),
        "warnings": _detect_warnings(bat_tu_state),
        "thong_quan": _detect_thong_quan(bat_tu_state),
        "tu_tru_kho": _detect_tu_tru_kho(bat_tu_state),
        "dung_than_cascade": _build_dung_than_cascade(bat_tu_state),
        "tai_lo_vs_tang": _detect_tai_lo_vs_tang(bat_tu_state),
        "sat_tang_an_thau": _detect_sat_tang_an_thau(bat_tu_state),
        "can_hoa_hop": _detect_can_hoa_hop_in_state(bat_tu_state),
        "cha_me": _luan_cha_me_in_state(bat_tu_state),
        "hoa_giai": _luan_hoa_giai_in_state(bat_tu_state, current_age=current_age),
        "thong_can": _luan_thong_can_in_state(bat_tu_state),
        "tam_hoi": _detect_tam_hoi_in_state(bat_tu_state),
        "nhi_khi_thanh_tuong": _detect_nhi_khi_in_state(bat_tu_state),
        "vuong_suy_dao_nghich": _detect_vuong_suy_paradox_in_state(bat_tu_state),
        "thuong_quan_kien_quan_ttt": _classify_tq_kq_in_state(bat_tu_state),
        "chan_doai": _detect_chan_doai_in_state(bat_tu_state),
        "kham_ly": _detect_kham_ly_in_state(bat_tu_state),
        "nu_menh": _analyze_nu_menh_in_state(bat_tu_state),
        "paradigm_notes": _build_paradigm_notes(bat_tu_state),
        "truong_sinh_luan": _luan_truong_sinh(bat_tu_state),
        "than_sat_highlights": _luan_than_sat(bat_tu_state),
        "dai_van_current": _luan_dai_van_current(bat_tu_state, current_age),
        "bo_huong": _bo_huong_recommendations(bat_tu_state),
        "tinh_cach": _tinh_cach_theo_sach(bat_tu_state),
        "closing": _compose_closing(bat_tu_state),
    }
    # Causal reasoning layer — "vì sao + liên kết" (v3)
    from .causal_reasoning import analyze_causal_reasoning
    result["causal_reasoning"] = analyze_causal_reasoning(
        bat_tu_state, luan_giai=result, current_age=current_age
    )
    return result
