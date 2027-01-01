"""Kiểm thử gắn `stem_plain` & `nap_am_plain` vào 8 chu kỳ Đại Vận (Đợt 349)."""

from __future__ import annotations

from engine.bat_tu import cast_bat_tu


def test_dai_van_cycles_attach_stem_and_nap_am_plain_dual() -> None:
    chart = cast_bat_tu(
        birth_datetime_local="1990-03-15T08:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    dv = chart["dai_van"]
    assert len(dv["cycles"]) == 8
    for c in dv["cycles"]:
        assert c["stem_plain"]["canonical_name"] == c["stem"]
        assert c["stem_plain"]["tuong_doi_song_hien_dai"]
        assert c["nap_am_plain"]["plain_label"]
        assert c["nap_am_plain"]["tuong_doi_song_hien_dai"]
    cur = dv["current_dai_van"]
    if cur is not None:
        assert cur["stem_plain"]["canonical_name"] == cur["stem"]
        assert cur["nap_am_plain"]["plain_label"]


def test_dai_van_current_age_respects_viewer_timezone(monkeypatch) -> None:
    from datetime import datetime as real_dt, timezone as dt_tz
    import engine.bat_tu.dai_van as dv

    fixed_utc = real_dt(2027, 1, 1, 2, 0, tzinfo=dt_tz.utc)

    class _FakeDT:
        @classmethod
        def now(cls, tz=None):
            return fixed_utc.astimezone(tz) if tz is not None else fixed_utc.replace(tzinfo=None)

    monkeypatch.setattr(dv, "datetime", _FakeDT)
    vn = cast_bat_tu(birth_datetime_local="1990-01-01T08:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    ny = cast_bat_tu(birth_datetime_local="1990-01-01T08:00", timezone="America/New_York", gender="nam")
    assert vn["dai_van"]["current_age"] == 37
    assert ny["dai_van"]["current_age"] == 36
