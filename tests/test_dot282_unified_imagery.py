"""Kiểm thử Đợt 282: ghép đôi `seasonal_imagery` (`ADR-0053`) + `modern_metaphors_2027` (`ADR-0054`)."""
from __future__ import annotations

from engine.bat_tu.modern_metaphors_2027 import get_modern_metaphor
from engine.bat_tu.seasonal_imagery import get_seasonal_imagery, list_all_seasonal_imagery


def test_seasonal_imagery_includes_modern_metaphor_for_all_120() -> None:
    items = list_all_seasonal_imagery()
    assert len(items) == 120
    for it in items:
        assert it["tuong_doi_song_hien_dai"]
        assert it["co_che_can_bang_vi"]
        assert "sản lượng nóng" not in it["co_che_can_bang_vi"]
        assert "dòng nguồn bền" not in it["co_che_can_bang_vi"]


def test_include_modern_false_keeps_legacy_shape() -> None:
    bare = get_seasonal_imagery("Nhâm", "Ngọ", include_modern=False)
    assert "tuong_doi_song_hien_dai" not in bare
    full = get_seasonal_imagery("Nhâm", "Ngọ")
    mod = get_modern_metaphor("Nhâm", "Ngọ")
    assert full["tuong_doi_song_hien_dai"] == mod["tuong_doi_song_hien_dai"]
    assert full["co_che_can_bang_vi"] == mod["co_che_can_bang_vi"]
