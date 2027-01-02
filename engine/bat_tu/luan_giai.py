"""Bài luận tổng hợp của trang Tứ Trụ: ghép phép tính của máy với câu sách khớp lá.

Mỗi khoá trong kết quả đều có chỗ dùng (trang, bản PDF hoặc phần hỏi đáp). Lời luận nằm ở `luan_theo_sach.py`,
`so_luan.py`, `so_doi_song.py`, mỗi câu kèm trang sách. Ngày 24/12/2026 bỏ mười tám khối cũ (thông quan, tứ trụ khô, chấn
đoài, khảm ly, nhị khí…) vì không nơi nào đọc và lời của chúng do máy tự đặt.
"""

from __future__ import annotations

import re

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
            "Phần này tổng hợp các nhận định tính cách có điều kiện rõ ràng để đối chiếu trực tiếp trên lá số. "
            "Để giữ cách đọc chừng mực, chưa đưa vào đây: bảng mô tả theo từng mức mạnh–yếu của hành bản mệnh (can ngày) "
            "(tr. 578–581) do sách gốc không nêu mốc định lượng cụ thể; nhóm câu gắn trực tiếp với tên hành nên bổ trợ "
            "(dụng thần, tr. 581) khi các cách đọc cổ truyền chưa hoàn toàn đồng nhất; và các câu chê nặng lời về hạnh kiểm. "
            f"Ngoài ra, {KHAC[0]} cũng dặn: đem tám chữ của người thật so với bảng tính tình theo ngũ hành thì «{KHAC[1]}» (tr. {KHAC[2]})."),
    }


def _muoi_than_tung_tru(state: dict) -> dict:
    """Bảng «thần nào ở trụ nào» của phần nhập môn (tr. 89–96), chỉ những dòng có ở lá này."""
    from . import so_doi_song as SD
    dan = SD.LOI_DAN_MUOI_THAN_TRU
    return {**SD.goi_muc(state, "muoi_than_tru", None, f"mục «{dan['muc'][0]}» (phần nhập môn)"),
            "cach_xet": (
                f"Một nét khí (thần) được xem là hiện diện ở một trụ khi thiên can của trụ, hoặc khí chính (bản khí) "
                f"của địa chi trụ đó, mang đúng nét khí ấy («{dan['cho'][0]}», tr. {dan['cho'][1]}). "
                f"Sách dặn: «{dan['dan'][0]}» (tr. {dan['dan'][1]}) "
                "— tức cần phân rõ yếu tố thuận lợi (hỉ) và yếu tố nên tiết chế (kị)."
            ),
            "chua_chep": (
                "Chưa đưa vào: thương quan (sách không có mục này); các câu chê nặng lời về gia đình, mối quan hệ hay "
                "hạnh kiểm; các câu phán định cực đoan theo hoàn cảnh xưa về người thân, tài sản hoặc con cái; và những "
                "nhận định quá rộng không phản ánh sát thực tế đời sống."
            )}


def _compose_closing(state: dict) -> str:
    return _compose_closing_theo_sach(state)


# ─── Public API ─────────────────────────────────────────────────────────────


METHOD_ID = "bat_tu_luan_giai_v1"
from .luan_theo_sach import SOURCE_REF  # noqa: E402


_CJK_PAREN_RE = re.compile(r"\s*\([\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\s]+\)")
_GUILLEMET_SPLIT_RE = re.compile(r"(«[^«»]*»)")

_INTERNAL_PHRASES: tuple[tuple[str, str], ...] = (
    ("mà máy xét được", "đối chiếu được"),
    ("máy xét", "đối chiếu"),
    ("Theo phép chấm điểm", "Theo cách ước lượng độ"),
    ("theo phép chấm điểm", "theo cách ước lượng độ"),
    ("từ phép chấm điểm", "từ cách ước lượng độ"),
    ("phép chấm điểm", "cách ước lượng độ"),
    ("Cách chấm từng can, từng chi:", "Cách ước lượng độ từng can, từng chi:"),
)


def _replace_outside_guillemets(text: str, pairs: tuple[tuple[str, str], ...]) -> str:
    """Chỉ sửa chữ ngoài ngoặc «...» để bảo toàn nguyên văn trích dẫn cổ thư."""
    parts = _GUILLEMET_SPLIT_RE.split(text)
    for i in range(0, len(parts), 2):
        seg = parts[i]
        for old, new in pairs:
            if old in seg:
                seg = seg.replace(old, new)
        parts[i] = seg
    return "".join(parts)


def _clean_internal_text(obj):
    if isinstance(obj, str):
        return _replace_outside_guillemets(obj, _INTERNAL_PHRASES)
    if isinstance(obj, list):
        return [_clean_internal_text(v) for v in obj]
    if isinstance(obj, dict):
        return {k: _clean_internal_text(v) for k, v in obj.items()}
    return obj


def _strip_cjk_paren(obj: dict, keys: tuple[str, ...]) -> None:
    for key in keys:
        val = obj.get(key)
        if isinstance(val, str):
            obj[key] = _CJK_PAREN_RE.sub("", val)


def _polish_t1_result(result: dict) -> dict:
    """Làm gọn lời đọc Tầng 1 đời thường mà giữ nguyên cấu trúc khoá, trích dẫn «...» và source_ref."""
    source_ref = result["source_ref"]
    polished = _clean_internal_text(result)
    polished["source_ref"] = source_ref

    cc = polished.get("cach_cuc_luan")
    if isinstance(cc, dict):
        _strip_cjk_paren(cc, ("name", "narrative", "essence"))

    if isinstance(polished.get("overview"), str):
        polished["overview"] = _replace_outside_guillemets(
            polished["overview"],
            (
                ("là nhật chủ, tức chính người có lá số.",
                 "là bản mệnh (can ngày, còn gọi là nhật chủ — đại diện cho chính người có lá số)."),
                ("vượng hay nhược, thuộc cách nào, lấy hành nào làm dụng thần, mười thần nào lộ ra, đang ở đại vận nào.",
                 "khí chất mạnh hay yếu (vượng hay nhược), thuộc bố cục nào (cách cục), hành nào nên bổ trợ "
                 "(dụng thần), những nét tính cách nào lộ rõ trên bề mặt (mười thần), và đang đi qua chặng 10 năm nào (đại vận)."),
            ),
        )

    cd = polished.get("cuong_do_nhat_chu")
    if isinstance(cd, dict) and isinstance(cd.get("narrative"), str) and cd["narrative"].startswith("Nhật chủ **"):
        cd["narrative"] = "Bản mệnh (can ngày / nhật chủ) **" + cd["narrative"][len("Nhật chủ **"):]

    dt = polished.get("dung_than_luan")
    if isinstance(dt, dict) and isinstance(dt.get("narrative"), str):
        dt["narrative"] = _replace_outside_guillemets(
            dt["narrative"],
            (
                ("**Dụng thần: ", "**Dụng thần (hành nên bổ trợ): "),
                ("**Hỉ thần: ", "**Hỉ thần (hành hỗ trợ): "),
                ("**Kỵ thần: ", "**Kỵ thần (hành nên tiết chế): "),
            ),
        )

    dv = polished.get("dai_van_current")
    if isinstance(dv, dict) and isinstance(dv.get("narrative"), str):
        dv["narrative"] = _replace_outside_guillemets(
            dv["narrative"],
            (
                ("đang ở đại vận **", "đang ở chặng 10 năm (đại vận) **"),
                ("chưa xác định lá đang ở đại vận nào.", "chưa xác định lá đang ở chặng 10 năm (đại vận) nào."),
            ),
        )

    bh = polished.get("bo_huong")
    if isinstance(bh, dict) and isinstance(bh.get("narrative"), str):
        bh["narrative"] = _replace_outside_guillemets(
            bh["narrative"],
            (
                ("Dụng thần của lá là **", "Hành nên bổ trợ (dụng thần) của lá là **"),
                ("hỉ thần là **", "hành hỗ trợ (hỉ thần) là **"),
                ("Kỵ thần là **", "Hành nên tiết chế (kỵ thần) là **"),
            ),
        )

    return polished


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
    return _polish_t1_result(result)
