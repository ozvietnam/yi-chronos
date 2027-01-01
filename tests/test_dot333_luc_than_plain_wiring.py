"""Kiểm thử gắn Cặp Hình Tượng Kép trung lập giới vào `luc_than` (Đợt 333)."""

from __future__ import annotations

from engine.bat_tu import cast_bat_tu
from engine.bat_tu.luc_than import analyze_luc_than


def test_analyze_luc_than_attaches_gender_neutral_plain_dual() -> None:
    for gender in ("nam", "nữ"):
        chart = cast_bat_tu(
            birth_datetime_local="1990-03-15T08:00",
            timezone="Asia/Ho_Chi_Minh",
            gender=gender,
        )
        lt = analyze_luc_than(chart)
        assert len(lt["relations"]) == 5
        for rel in lt["relations"]:
            pd = rel["plain_dual"]
            assert pd is not None, rel["name"]
            assert pd["tuong_thien_nhien"] and pd["tuong_doi_song_hien_dai"]
            if rel["name"] in ("Vợ", "Chồng"):
                assert pd["code"] == "ban_doi"
            if rel["name"] == "Con":
                assert pd["code"] == "con_cai"
        assert len(lt["pillar_overview"]) == 4
        for p in lt["pillar_overview"]:
            assert p["plain_dual"] is not None
            assert p["plain_dual"]["group"] == "bon_cung"
