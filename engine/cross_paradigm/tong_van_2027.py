"""Tổng Vận Đinh Mùi 2027 liên thông **Bát Tự – Hà Lạc – Mai Hoa** (`decisions/0057` mục 3).

Bộ điều phối tất định (`0`-LLM, Zero-PII trong phần diễn giải) tái dùng trọn vẹn
các lõi đã kiểm định:
- `engine.bat_tu.cast_bat_tu` + `analyze_luu_nien(target_year=2027)` + `verify_holistic_bat_tu`
- `engine.ha_lac.cast.cast_ha_lac` + `tuoi_ha_lac(hl, "2027-06-15T12:00:00")`
- `engine.mai_hoa.cast.cast_mai_hoa_hourly("2027-02-06T12:00:00")` (Mồng 1 Tết Đinh Mùi 2027)
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any

from core import doi_gio
from engine.bat_tu import cast_bat_tu
from engine.bat_tu.holistic_verifier import verify_holistic_bat_tu
from engine.bat_tu.luu_nien import analyze_luu_nien
from engine.ha_lac.cast import cast_ha_lac, tuoi_ha_lac
from engine.mai_hoa.cast import cast_mai_hoa_hourly

TARGET_YEAR = 2027
TET_DINH_MUI_2027_ISO = "2027-02-06T12:00:00"
MIDYEAR_2027_ISO = "2027-06-15T12:00:00"
METHOD_ID = "tong_van_dinh_mui_2027_v1"

_FRAMING_NOTE_VI = (
    "Khung tham chiếu liên thông ba môn (Bát Tự – Hà Lạc – Mai Hoa) nhằm giúp tự soi nhịp năm Đinh Mùi 2027; "
    "không phải tiên đoán cố định và không thay thế tư vấn pháp lý, tài chính hay y khoa."
)

_VERDICT_PLAIN_VI = {
    "thuận": "nhịp năm mang hành dụng thần (nhóm lực cần bồi đắp chính)",
    "thuận nhẹ": "nhịp năm mang hành hỉ thần (nhóm lực hỗ trợ nhẹ nhàng)",
    "hỗn tạp": "nhịp năm có cả hành thuận lợi lẫn hành gây tải — hợp chọn lọc và đi từng bước",
    "thử thách": "nhịp năm có hành gây tải thêm (kỵ thần), hợp giảm nhịp và giữ biên an toàn",
    "trung tính": "nhịp năm ở mức trung hòa, dễ chủ động điều chỉnh theo mục tiêu thực tế",
    "nghịch": "nhịp năm có hành gây tải thêm (kỵ thần), hợp giảm nhịp và giữ biên an toàn",
    "bình": "nhịp năm ở mức trung hòa, dễ chủ động điều chỉnh theo mục tiêu thực tế",
}


def _dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _build_battu_2027(
    birth_datetime_local: str,
    gender: str,
    tz_birth: str,
    tz_now: str,
    birth_province: str | None = None,
    birth_longitude: float | None = None,
    birth_mien: str | None = None,
) -> dict[str, Any]:
    from core.true_solar_time import province_longitude, province_mien

    resolved_lon = birth_longitude if birth_longitude is not None else province_longitude(birth_province)
    resolved_mien = birth_mien if birth_mien is not None else province_mien(birth_province)
    bt = cast_bat_tu(
        birth_datetime_local=birth_datetime_local,
        timezone=tz_birth,
        gender=gender,
        birth_longitude=resolved_lon,
        birth_mien=resolved_mien,
    )
    ln = analyze_luu_nien(
        bt,
        target_year=TARGET_YEAR,
        timezone=tz_now,
        include_luu_nguyet=False,
    )
    tu_tru = _dict(bt.get("tu_tru"))
    pillars = _dict(tu_tru.get("pillars"))
    dma = _dict(_dict(bt.get("ngu_hanh")).get("day_master_assessment"))
    hv = verify_holistic_bat_tu(
        pillars,
        do_vuong_info=dma,
        include_imagery=False,
    )
    ln_year = _dict(ln.get("luu_nien"))
    verdict_obj = _dict(ln.get("overall_verdict"))
    vs_dv = _dict(ln.get("vs_dai_van"))
    cur_dv = _dict(vs_dv.get("current_dai_van"))
    thanh_troc = _dict(hv.get("thanh_troc"))
    combo = _dict(hv.get("combo_checks"))
    verdict_code = str(verdict_obj.get("verdict") or "bình").strip().lower()
    return {
        "year_can_chi": f"{ln_year.get('stem') or ''} {ln_year.get('branch') or ''}".strip(),
        "stem_element": ln_year.get("stem_element"),
        "branch_element": ln_year.get("branch_element"),
        "thap_than_vs_dm": ln_year.get("thap_than_vs_dm"),
        "verdict": verdict_code,
        "verdict_label_vi": _VERDICT_PLAIN_VI.get(verdict_code, _VERDICT_PLAIN_VI["bình"]),
        "matches_dung_than": bool(verdict_obj.get("matches_dung_than")),
        "matches_hy_than": bool(verdict_obj.get("matches_hy_than")),
        "matches_ky_than": bool(verdict_obj.get("matches_ky_than")),
        "current_dai_van": {
            "stem": cur_dv.get("stem"),
            "branch": cur_dv.get("branch"),
            "start_age": cur_dv.get("start_age"),
            "end_age": cur_dv.get("end_age"),
        } if cur_dv else None,
        "thanh_troc_label_vi": thanh_troc.get("label_vi"),
        "combo_summary_vi": combo.get("summary_vi"),
        "phe_minh_pct": dma.get("ty_le_phe_minh"),
    }


_MODERN_COPYRIGHT_RE = re.compile(
    r"xuân\s+cang|nguyễn\s+hiến\s+lê|\bnhl\b|học\s+năng|bát\s+tự\s+hà\s+lạc|tám\s+chữ\s+hà\s+lạc|hoàng\s+tuấn|thiệu\s+vĩ\s+hoa|trần\s+viên",
    re.IGNORECASE,
)


def _safe_loi_hao_source(raw: Any) -> str | None:
    s = unicodedata.normalize("NFC", str(raw or "")).strip()
    if not s:
        return None
    if _MODERN_COPYRIGHT_RE.search(s):
        return "Chu Dịch cổ truyền (tham khảo)"
    return s


def _build_ha_lac_2027(
    birth_datetime_local: str,
    gender: str,
    tz_name: str,
) -> dict[str, Any]:
    hl = cast_ha_lac(
        birth_datetime_local=birth_datetime_local,
        timezone=tz_name,
        gender=gender,
    )
    age_2027 = tuoi_ha_lac(hl, MIDYEAR_2027_ISO)
    trajectory = hl.get("decade_trajectory") if isinstance(hl.get("decade_trajectory"), list) else []
    active_stage = next(
        (
            s for s in trajectory
            if isinstance(s, dict)
            and isinstance(s.get("age_start"), int)
            and isinstance(s.get("age_end"), int)
            and s["age_start"] <= age_2027 <= s["age_end"]
        ),
        None,
    )
    tt = _dict(hl.get("tien_thien_quai"))
    ht = _dict(hl.get("hau_thien_quai"))
    stage_summary = None
    if active_stage is not None:
        lh = _dict(active_stage.get("loi_hao"))
        hex_side = active_stage.get("hexagram")
        stage_quai = tt.get("name_vi") if hex_side == "tien" else ht.get("name_vi")
        stage_summary = {
            "hexagram": hex_side,
            "quai_name_vi": stage_quai,
            "line_position": active_stage.get("line_position"),
            "age_start": active_stage.get("age_start"),
            "age_end": active_stage.get("age_end"),
            "label": active_stage.get("label"),
            "loi_hao_text": lh.get("loi_kinh") or None,
            "loi_hao_source": _safe_loi_hao_source(lh.get("source")),
        }
    return {
        "age_2027": age_2027,
        "tien_thien_quai": tt.get("name_vi"),
        "hau_thien_quai": ht.get("name_vi"),
        "active_stage": stage_summary,
    }


def _build_mai_hoa_tet_2027(tz_name: str, tet_moment_iso: str) -> dict[str, Any]:
    mh = cast_mai_hoa_hourly(tet_moment_iso, timezone=tz_name)
    chanh = _dict(mh.get("chanh"))
    ho = _dict(mh.get("ho"))
    bien = _dict(mh.get("bien"))
    td = _dict(mh.get("the_dung_relation"))
    return {
        "moment_iso": mh.get("moment_iso"),
        "lunar_date": mh.get("lunar_date"),
        "chanh_quai": chanh.get("name_vi"),
        "ho_quai": ho.get("name_vi"),
        "bien_quai": bien.get("name_vi"),
        "moving_line": mh.get("moving_line"),
        "the_dung_code": td.get("code"),
        "the_dung_summary_vi": td.get("summary_vi"),
    }


def build_tong_van_dinh_mui_2027(
    *,
    birth_datetime_local: str,
    gender: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_province: str | None = None,
    birth_longitude: float | None = None,
    birth_mien: str | None = None,
    tet_moment_iso: str = TET_DINH_MUI_2027_ISO,
) -> dict[str, Any]:
    """Dựng báo cáo liên thông Tổng Vận Đinh Mùi 2027 (Bát Tự – Hà Lạc – Mai Hoa).

    Không chứa ngày sinh hay thông tin định danh cá nhân trong `synthesis.plain_summary_vi`.
    """
    from datetime import datetime as _dt
    from core.true_solar_time import province_mien

    tz_birth = str(timezone or "Asia/Ho_Chi_Minh").strip() or "Asia/Ho_Chi_Minh"
    tz_now = doi_gio.mui_hien_tai(tz_birth)
    bdt_norm = doi_gio.norm_iso_z(birth_datetime_local)
    mien_clean = str(birth_mien or "").strip().lower()
    resolved_mien = mien_clean if mien_clean in doi_gio.MIEN else province_mien(birth_province)
    try:
        dt_birth = _dt.fromisoformat(bdt_norm)
        tz_hl = doi_gio.mui_theo_mien(dt_birth, tz_birth, resolved_mien) if dt_birth.tzinfo is None else tz_birth
    except ValueError:
        tz_hl = tz_birth
    bt_2027 = _build_battu_2027(
        birth_datetime_local=bdt_norm,
        gender=gender,
        tz_birth=tz_birth,
        tz_now=tz_now,
        birth_province=birth_province,
        birth_longitude=birth_longitude,
        birth_mien=resolved_mien,
    )
    hl_2027 = _build_ha_lac_2027(
        birth_datetime_local=bdt_norm,
        gender=gender,
        tz_name=tz_hl,
    )
    mh_tet = _build_mai_hoa_tet_2027(tz_now, tet_moment_iso)

    elements = [
        el
        for el in (bt_2027.get("stem_element"), bt_2027.get("branch_element"))
        if isinstance(el, str) and el
    ]
    stage = hl_2027.get("active_stage") or {}
    stage_phrase = (
        f"Hà Lạc đang đi chặng quẻ {stage['quai_name_vi']} hào {stage['line_position']} "
        f"({stage['age_start']}–{stage['age_end']} tuổi)"
        if stage.get("quai_name_vi") and stage.get("line_position")
        else f"Hà Lạc (tuổi âm {hl_2027['age_2027']}) đang nằm ngoài dải chặng mẫu"
    )
    mh_phrase = (
        f"Mai Hoa khai xuân Tết Đinh Mùi ra quẻ {mh_tet['chanh_quai']} biến {mh_tet['bien_quai']}"
        + (f" ({mh_tet['the_dung_summary_vi']})" if mh_tet.get("the_dung_summary_vi") else "")
    )
    plain_summary = (
        f"Tổng vận năm {bt_2027['year_can_chi'] or 'Đinh Mùi'} {TARGET_YEAR}: "
        f"Bát Tự ghi nhận {bt_2027['verdict_label_vi']}; {stage_phrase}; {mh_phrase}"
    )

    return {
        "method_id": METHOD_ID,
        "target_year": TARGET_YEAR,
        "year_can_chi": bt_2027["year_can_chi"] or "Đinh Mùi",
        "timezone": tz_now,
        "bat_tu": bt_2027,
        "ha_lac": hl_2027,
        "mai_hoa_tet": mh_tet,
        "synthesis": {
            "elements_highlighted": list(dict.fromkeys(elements)),
            "schools_linked": ["bat_tu", "ha_lac", "mai_hoa"],
            "plain_summary_vi": plain_summary,
            "framing_note_vi": _FRAMING_NOTE_VI,
        },
    }


__all__ = [
    "METHOD_ID",
    "TARGET_YEAR",
    "TET_DINH_MUI_2027_ISO",
    "build_tong_van_dinh_mui_2027",
]
