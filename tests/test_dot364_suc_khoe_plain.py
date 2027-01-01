"""Kiểm thử gắn Cặp Hình Tượng Kép (`ngu_hanh_plain`) vào 3 miền Sức khỏe · Sự nghiệp · Tài vận (Đợt 364)."""

from __future__ import annotations

from engine.bat_tu import analyze_su_nghiep, analyze_suc_khoe, analyze_tai_van, cast_bat_tu
from engine.bat_tu.su_nghiep import _nghe_theo_hanh


def test_suc_khoe_attaches_ngu_hanh_plain_duals() -> None:
    st = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", timezone="Asia/Ho_Chi_Minh", gender="nam")
    sk = analyze_suc_khoe(st)

    assert len(sk["ngu_hanh_table"]) == 5
    for row in sk["ngu_hanh_table"]:
        pd = row["plain_dual"]
        assert pd is not None
        assert pd["plain_role"]
        assert pd["tuong_doi_song_hien_dai"]

    const_pd = sk["constitution"]["plain_dual"]
    assert const_pd is not None
    assert const_pd["plain_role"]
    assert const_pd["tuong_doi_song_hien_dai"]

    for w in sk["tang_phu_warnings"]:
        assert w["plain_dual"] is not None
        assert w["plain_dual"]["plain_role"]
        assert w["plain_dual"]["tuong_doi_song_hien_dai"]

    assert "không phải chẩn đoán y khoa" in sk["closing"].lower()


def test_su_nghiep_and_tai_van_attach_ngu_hanh_plain_duals() -> None:
    st = cast_bat_tu(birth_datetime_local="1990-03-15T08:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    sn = analyze_su_nghiep(st)
    assert sn["nghe_theo_hanh"]
    for item in sn["nghe_theo_hanh"]:
        assert item["plain_dual"] is not None
        assert item["plain_dual"]["plain_role"]
        assert item["plain_dual"]["tuong_doi_song_hien_dai"]
    assert _nghe_theo_hanh(None, "dụng thần") is None
    assert _nghe_theo_hanh("không_hợp_lệ", "dụng thần") is None

    tv = analyze_tai_van(st)
    ht_pd = tv["tai_map"]["hanh_tai_plain"]
    assert ht_pd is not None
    assert ht_pd["plain_role"]
    assert ht_pd["tuong_doi_song_hien_dai"]
