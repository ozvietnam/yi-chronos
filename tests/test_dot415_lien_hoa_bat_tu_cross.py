"""Kiểm thử đối chiếu chéo Liên Hoa × Bát Tự (v3-roadmap #12 & #23, Đợt 415)."""

from __future__ import annotations

from engine.bat_tu import cast_bat_tu
from engine.lien_hoa import cast_lien_hoa
from engine.lien_hoa.cross import METHOD_ID, cross_check_lien_hoa_bat_tu


def test_cross_check_attaches_dai_van_and_dung_than_relation() -> None:
    spread = cast_lien_hoa(number_right_hand=15, number_left_hand=22, question_text="Mẫu", gender="nam")
    chart = cast_bat_tu(birth_datetime_local="1990-03-15T08:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    res = cross_check_lien_hoa_bat_tu(spread, chart)
    assert res["method_id"] == METHOD_ID
    dv = res["dai_van_cross"]
    assert dv["ta_element"] == spread["ta_reference_element"]
    assert dv["ta_plain"] is not None
    assert dv["dung_than_role_plain"]["code"] == "dung"
    assert dv["ta_vs_dung_than"]["summary_vi"]
    assert dv["ta_vs_dung_than"]["code"] != "unknown"
    assert dv["current_dai_van"] is not None
    # Phải tự suy stem_element / branch_element từ stem / branch trên lá cast_bat_tu thật (dai_van.py không xuất sẵn).
    assert dv["current_dai_van"]["stem_element"] in {"kim", "mộc", "thủy", "hỏa", "thổ"}
    assert dv["current_dai_van"]["branch_element"] in {"kim", "mộc", "thủy", "hỏa", "thổ"}
    assert dv["current_dai_van"]["ta_vs_stem"]["code"] != "unknown"
    assert dv["current_dai_van"]["ta_vs_branch"]["code"] != "unknown"
    assert res["branch_interactions"]["cast_pillars"] is None
    assert res["branch_interactions"]["count"] == 0


def test_cross_check_detects_xung_hinh_hai_and_weak_dm_note() -> None:
    spread = cast_lien_hoa(number_right_hand=10, number_left_hand=17, question_text="Mẫu", gender="nữ")
    fake_chart = {
        "tu_tru": {
            "pillars": {
                "year": {"stem": "Giáp", "branch": "Tý"},
                "month": {"stem": "Bính", "branch": "Dần"},
                "day": {"stem": "Mậu", "branch": "Thìn"},
                "hour": {"stem": "Canh", "branch": "Ngọ"},
            }
        },
        "dung_than": {"dung_than_element": "hỏa"},
        "ngu_hanh": {"day_master_assessment": {"strength_tag": "weak"}},
        "dai_van": {
            "current_dai_van": {
                "stem": "Kỷ",
                "branch": "Tỵ",
                "stem_element": "thổ",
                "branch_element": "hỏa",
                "start_age": 30,
                "end_age": 39,
            }
        },
    }
    res = cross_check_lien_hoa_bat_tu(
        spread, fake_chart, cast_datetime_local="2027-02-15T12:00:00", timezone="Asia/Ho_Chi_Minh"
    )
    assert res["dai_van_cross"]["current_dai_van"]["branch"] == "Tỵ"
    bi = res["branch_interactions"]
    assert bi["day_master_weak"] is True
    assert bi["cast_pillars"]["hour_branch"] == "Ngọ"
    kinds = {(x["natal_branch"], x["cast_branch"], x["kind"]) for x in bi["items"]}
    # Giờ Ngọ phải phát hiện cả Tý–Ngọ (xung) lẫn Ngọ–Ngọ (tự hình).
    assert ("Tý", "Ngọ", "xung") in kinds
    assert ("Ngọ", "Ngọ", "tu_hinh") in kinds
    assert "Nhật chủ đang thiên nhẹ" in bi["caution_vi"]
