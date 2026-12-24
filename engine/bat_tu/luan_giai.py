"""Bài luận tổng hợp của trang Tứ Trụ: ghép phép tính của máy với câu sách khớp lá.

Mỗi khoá trong kết quả đều có chỗ dùng (trang, bản PDF hoặc phần hỏi đáp). Lời luận nằm ở `luan_theo_sach.py`,
`so_luan.py`, `so_doi_song.py`, mỗi câu kèm trang sách. Ngày 24/12/2026 bỏ mười tám khối cũ (thông quan, tứ trụ khô, chấn
đoài, khảm ly, nhị khí…) vì không nơi nào đọc và lời của chúng do máy tự đặt.
"""

from __future__ import annotations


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


def _tinh_cach_theo_sach(state: dict) -> dict:
    """Câu của chương 22 «Tính cách» (tr. 573–582) có điều kiện khớp với lá, kèm lời tác giả dặn ở cuối chương."""
    from . import so_doi_song as SD
    from .di_biet_sach import LOI_DAN_TINH_TINH as KHAC
    goi = SD.goi_muc(state, "tinh_cach", None, "chương 22 «Tính cách»")
    return {
        **goi,
        "loi_mo": {"cau": SD.LOI_MO_TINH_CACH, "trang": SD.TRANG_LOI_MO_TINH_CACH},
        "loi_dan": {"cau": SD.LOI_DAN_TINH_CACH, "trang": SD.TRANG_LOI_DAN_TINH_CACH},
        "chua_chep": (
            "Sổ mới chép những câu máy xét được bằng phép tính. Chưa chép: bảng cá tính theo mức vượng, nhược của "
            "hành nhật chủ (tr. 578–581), vì sách không cho mốc của từng mức; mười câu lấy tên dụng thần làm điều kiện (tr. 581), vì dụng thần máy chọn mới trùng 17 trên 40 "
            "lá sách tự luận; và các câu chê nặng lời về hạnh kiểm. "
            f"{KHAC[0]} cũng dặn: đem tám chữ của người thật so với bảng tính tình theo ngũ hành thì «{KHAC[1]}» (tr. {KHAC[2]})."),
    }


def _muoi_than_tung_tru(state: dict) -> dict:
    """Bảng «thần nào ở trụ nào» của phần nhập môn (tr. 89–96), chỉ những dòng có ở lá này."""
    from . import so_doi_song as SD
    dan = SD.LOI_DAN_MUOI_THAN_TRU
    return {**SD.goi_muc(state, "muoi_than_tru", None, f"mục «{dan['muc'][0]}» (phần nhập môn)"),
            "cach_xet": (f"Thần ở một trụ khi can của trụ, hoặc bản khí của chi trụ, là thần ấy (tr. {dan['cho'][1]}: "
                         f"«{dan['cho'][0]}»). Sách dặn: «{dan['dan'][0]}» (tr. {dan['dan'][1]})."),
            "chua_chep": SD.MUOI_THAN_TRU_DE_LAI}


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
        "truong_sinh_luan": _luan_truong_sinh(bat_tu_state),
        "than_sat_highlights": _luan_than_sat(bat_tu_state),
        "dai_van_current": _luan_dai_van_current(bat_tu_state, current_age),
        "bo_huong": _bo_huong_recommendations(bat_tu_state),
        "tinh_cach": _tinh_cach_theo_sach(bat_tu_state),
        "muoi_than_tru": _muoi_than_tung_tru(bat_tu_state),
        "closing": _compose_closing(bat_tu_state),
    }
    return result
