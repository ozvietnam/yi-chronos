"""Kiểm thử Tổng Vận Đinh Mùi 2027 liên thông Bát Tự – Hà Lạc – Mai Hoa (Đợt 417)."""

from __future__ import annotations

import re

from engine.cross_paradigm.tong_van_2027 import (
    METHOD_ID,
    TARGET_YEAR,
    build_tong_van_dinh_mui_2027,
)

_HAN_RE = re.compile(r"[\u4e00-\u9fff]+")
_FEAR_RE = re.compile(r"\b(tai họa|đại hung|chết chóc|phá sản)\b", re.IGNORECASE)


def test_tong_van_2027_links_all_three_schools_cleanly() -> None:
    res = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1990-05-15T08:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )
    assert res["method_id"] == METHOD_ID
    assert res["target_year"] == TARGET_YEAR == 2027
    assert res["year_can_chi"] == "Đinh Mùi"
    assert res["timezone"] == "Asia/Ho_Chi_Minh"

    bt = res["bat_tu"]
    assert bt["stem_element"] == "hỏa"
    assert bt["branch_element"] == "thổ"
    assert bt["verdict"] in ("thuận", "nghịch", "bình")
    assert bt["verdict_label_vi"]
    assert bt["current_dai_van"] is not None

    hl = res["ha_lac"]
    assert hl["age_2027"] == 38
    assert hl["tien_thien_quai"] and hl["hau_thien_quai"]
    stage = hl["active_stage"]
    assert stage is not None
    assert stage["age_start"] <= 38 <= stage["age_end"]
    assert stage["quai_name_vi"] and 1 <= stage["line_position"] <= 6

    mh = res["mai_hoa_tet"]
    assert mh["lunar_date"] == "01/01/2027"
    assert mh["chanh_quai"] == "Quải"
    assert mh["bien_quai"] == "Đại Tráng"
    assert mh["moving_line"] == 5

    syn = res["synthesis"]
    assert syn["schools_linked"] == ["bat_tu", "ha_lac", "mai_hoa"]
    assert syn["elements_highlighted"] == ["hỏa", "thổ"]
    assert "1990-05-15" not in syn["plain_summary_vi"]
    assert "1990-05-15" not in syn["framing_note_vi"]
    assert not _HAN_RE.search(syn["plain_summary_vi"])
    assert not _FEAR_RE.search(syn["plain_summary_vi"])
    assert "không phải tiên đoán cố định" in syn["framing_note_vi"].lower()


def test_tong_van_2027_is_deterministic_and_handles_international_tz() -> None:
    a = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1985-11-20T14:30",
        gender="nữ",
        timezone="America/New_York",
    )
    b = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1985-11-20T14:30",
        gender="nữ",
        timezone="America/New_York",
    )
    assert a == b
    assert a["timezone"] == "America/New_York"
    assert a["synthesis"]["schools_linked"] == ["bat_tu", "ha_lac", "mai_hoa"]
    assert "1985-11-20" not in a["synthesis"]["plain_summary_vi"]


def test_tong_van_2027_female_and_edge_age_outside_trajectory() -> None:
    # Tuổi vượt ngoài dải đại vận thông thường → active_stage=None êm ái, không văng lỗi
    res = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1905-02-10T06:00",
        gender="nữ",
        timezone="Asia/Ho_Chi_Minh",
    )
    assert res["ha_lac"]["age_2027"] >= 120
    assert res["ha_lac"]["active_stage"] is None
    assert "ngoài dải chặng mẫu" in res["synthesis"]["plain_summary_vi"]


def test_tong_van_2027_preserves_adr0040_historical_etc_gmt8() -> None:
    # Hồi quy ADR-0040 (1943–1975): phải giữ nguyên Etc/GMT-8 khi gọi cast_bat_tu & cast_ha_lac.
    res = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1968-06-15T07:15",
        gender="nam",
        timezone="Etc/GMT-8",
    )
    assert res["ha_lac"]["tien_thien_quai"] == "Nhu"
    assert res["timezone"] == "Asia/Ho_Chi_Minh"
    assert "1968-06-15" not in res["synthesis"]["plain_summary_vi"]


def test_tong_van_2027_thu_thach_label_and_birth_mien_ha_lac() -> None:
    r_nam = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1970-06-15T07:00:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
        birth_mien="nam",
    )
    r_gmt8 = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1970-06-15T07:00:00",
        gender="nam",
        timezone="Etc/GMT-8",
    )
    assert r_nam["ha_lac"]["tien_thien_quai"] == r_gmt8["ha_lac"]["tien_thien_quai"]
    assert r_nam["bat_tu"]["phe_minh_pct"] == r_gmt8["bat_tu"]["phe_minh_pct"]

    r_1990 = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1990-05-17T08:30:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )
    assert r_1990["bat_tu"]["verdict"] == "thử thách"
    assert "nhóm lực dễ gây quá tải" in r_1990["bat_tu"]["verdict_label_vi"]
    assert "kỵ thần" not in r_1990["bat_tu"]["verdict_label_vi"].lower()


def test_tong_van_2027_all_verdicts_and_lowercase_z() -> None:
    from engine.cross_paradigm.tong_van_2027 import _VERDICT_PLAIN_VI

    forbidden = ("hỉ thần", "hỷ thần", "kỵ thần", "dụng thần")
    for code in ("thuận", "thuận nhẹ", "hỗn tạp", "thử thách", "trung tính"):
        assert code in _VERDICT_PLAIN_VI
    for code, label in _VERDICT_PLAIN_VI.items():
        low = label.lower()
        for bad in forbidden:
            assert bad not in low, (code, bad, label)

    # 1968-06-15T07:15 Etc/GMT-8 mang verdict="thuận nhẹ" phải in đúng nhãn hỗ trợ nhẹ (không rơi về "trung hòa")
    r68 = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1968-06-15T07:15",
        gender="nam",
        timezone="Etc/GMT-8",
    )
    assert r68["bat_tu"]["verdict"] == "thuận nhẹ"
    assert "nhóm lực hỗ trợ nhẹ" in r68["bat_tu"]["verdict_label_vi"]
    assert "hỉ thần" not in r68["bat_tu"]["verdict_label_vi"].lower()

    # Hậu tố z thường không văng ValueError giữa Bát Tự & Hà Lạc
    rz = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1970-06-15T00:00:00z",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )
    assert rz["ha_lac"]["tien_thien_quai"]

    # birth_mien="" kèm birth_province="Ho Chi Minh" phải fallback đúng về miền Nam (Nhu)
    r_empty = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1970-06-15T07:00:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
        birth_province="Ho Chi Minh",
        birth_mien="",
    )
    assert r_empty["ha_lac"]["tien_thien_quai"] == "Nhu"


def test_birth_mien_unknown_falls_back_to_province_and_gio_lap_la_lower_z() -> None:
    from core.chronos import gio_lap_la
    from engine.cross_paradigm.tong_van_2027 import build_tong_van_dinh_mui_2027

    r_nam = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1970-06-15T09:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
        birth_province="Ho Chi Minh",
        birth_mien="nam",
    )
    for bm in (None, "", "   ", "trung", " NAM "):
        got = build_tong_van_dinh_mui_2027(
            birth_datetime_local="1970-06-15T09:00",
            gender="nam",
            timezone="Asia/Ho_Chi_Minh",
            birth_province="Ho Chi Minh",
            birth_mien=bm,
        )
        assert got["ha_lac"] == r_nam["ha_lac"], bm
        assert got["bat_tu"] == r_nam["bat_tu"], bm

    # Hậu tố 'z' thường ngoài khoảng VN 1943-1975 phải cho cùng mốc UTC+7 như 'Z'
    assert gio_lap_la("1990-06-15T00:00:00z", "Asia/Ho_Chi_Minh") == gio_lap_la(
        "1990-06-15T00:00:00Z", "Asia/Ho_Chi_Minh"
    )
