"""Kiểm thử gắn Cặp Hình Tượng Kép vào `engine/yi_wiki/marriage_compat.py` (Đợt 363)."""

from __future__ import annotations

from engine.bat_tu.nap_am_plain import nap_am_plain_pair
from engine.yi_wiki.marriage_compat import NAP_AM, analyze_compatibility


def test_all_marriage_compat_nap_am_resolve_plain_duals() -> None:
    names = {name for name, _hanh in NAP_AM.values()}
    assert len(names) == 30
    missing = [n for n in sorted(names) if nap_am_plain_pair(n) is None]
    assert missing == []


def test_analyze_compatibility_attaches_plain_duals_and_symmetric_relations() -> None:
    ab = analyze_compatibility("1988-05-02T08:00:00", "1990-06-15T14:00:00", "A", "B")
    ba = analyze_compatibility("1990-06-15T14:00:00", "1988-05-02T08:00:00", "B", "A")

    for r in (ab, ba):
        na = r.nap_am_relation
        assert na["person_a_plain"]["plain_label"]
        assert na["person_b_plain"]["tuong_doi_song_hien_dai"]
        nc = r.nhat_chu_relation
        assert nc["person_a_plain"]["plain_label"]
        assert nc["person_b_plain"]["tuong_doi_song_hien_dai"]

    # Đối xứng quan hệ khi đảo chiều (A,B) <-> (B,A) với cặp khác hành
    if ab.nap_am_relation["relation_type"] != "tỉ_hoà":
        assert ab.nap_am_relation["relation_plain"] == ba.nap_am_relation["relation_plain"]
        assert ab.nap_am_relation["relation_plain"]["modern_analogy"]
    if ab.nhat_chu_relation["relation_type"] != "tỉ_hoà":
        assert ab.nhat_chu_relation["relation_plain"] == ba.nhat_chu_relation["relation_plain"]
        assert ab.nhat_chu_relation["relation_plain"]["modern_analogy"]


def test_same_nap_am_and_day_master_relation_plain_is_none_safely() -> None:
    same = analyze_compatibility("1990-06-15T14:00:00", "1990-06-15T14:00:00", "A", "B")
    assert same.nap_am_relation["relation_type"] == "tỉ_hoà"
    assert same.nap_am_relation["relation_plain"] is None
    assert same.nhat_chu_relation["relation_type"] == "tỉ_hoà"
    assert same.nhat_chu_relation["relation_plain"] is None


def test_marriage_compat_removes_harsh_control_wording() -> None:
    from engine.yi_wiki.marriage_compat import _ngu_hanh_relation

    banned = ("bạn chế được người kia", "bạn chịu sức ép", "Nạp âm khắc", "cần hoá giải")
    _, d_xuoi = _ngu_hanh_relation("Mộc", "Thổ")
    _, d_nghich = _ngu_hanh_relation("Thổ", "Mộc")
    assert "thiên về chủ động đặt khung nhịp" in d_xuoi
    assert "cần giữ ranh giới rõ khi phối hợp" in d_nghich

    # 1988 (Đại Lâm Mộc) vs 1990 (Lộ Bàng Thổ) -> khắc_xuôi
    r = analyze_compatibility("1988-05-02T08:00:00", "1990-06-15T14:00:00", "A", "B")
    blob = " ".join([r.summary, r.nap_am_relation["description"], r.nhat_chu_relation["description"], *r.warnings])
    for bad in banned:
        assert bad not in blob, (bad, blob)
