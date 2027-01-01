"""Kiểm thử Đợt 269: gắn cờ trung thực hòa trung tính, chặn bool/nan/inf trong _pano_factor và tách phần cộng đôi 3×net trong couple_sync."""
from __future__ import annotations

import math

import engine.cross_paradigm.couple_sync as C


def _ppl():
    return ({"bat_tu_state": {"tu_tru": {}}, "la_so": {}},
            {"bat_tu_state": {"tu_tru": {}}, "la_so": {}})


def test_pano_factor_rejects_bool_nan_inf() -> None:
    for bad in (True, False, math.nan, math.inf, -math.inf):
        f = C._pano_factor("bạn", {"panorama_hon_nhan": {"summary": "Có tín hiệu", "net": bad}})
        assert f is not None and f["tone"] == "trung"
    assert C._pano_factor("bạn", {"panorama_hon_nhan": {"summary": "Dương", "net": 2}})["tone"] == "lành"
    assert C._pano_factor("bạn", {"panorama_hon_nhan": {"summary": "Âm", "net": -1}})["tone"] == "căng"


def test_neutral_tie_flags_prevent_silent_dong_tham_artifact(monkeypatch) -> None:
    monkeypatch.setattr(
        C,
        "analyze_compatibility",
        lambda *_a, **_k: {
            "overall": {"label": "trung bình", "narrative": "Cân bằng."},
            "cung_phoi": {"interactions": [{"polarity": "lành"}, {"polarity": "căng"}]},
        },
    )
    monkeypatch.setattr(
        C,
        "quy_luat_phu_the",
        lambda _ls: {"panorama_hon_nhan": {"summary": "Hòa", "net": 0}},
    )
    a, b = _ppl()
    out = C.luan_so_doi(person_a=a, person_b=b)
    assert out["bat_tu_hop_hon"]["direction"] == "thuan"
    assert out["bat_tu_hop_hon"]["is_neutral_tie"] is True
    assert out["tu_vi_phu_the_cheo"]["direction"] == "thuan"
    assert out["tu_vi_phu_the_cheo"]["is_neutral_tie"] is True
    assert out["concord"] == "đồng_tham"  # giữ tương thích ngược
    assert out["concord_is_tie_artifact"] is True
    assert out["concord_strict"] == "trung_tính"
    assert "Bát Tự" in out["concord_tie_note_vi"] and "Tử Vi" in out["concord_tie_note_vi"]


def test_genuine_dong_tham_and_double_count_exposed(monkeypatch) -> None:
    monkeypatch.setattr(
        C,
        "analyze_compatibility",
        lambda *_a, **_k: {"overall": {"label": "hợp", "narrative": "Tương hỗ."}},
    )
    monkeypatch.setattr(
        C,
        "quy_luat_phu_the",
        lambda _ls: {"panorama_hon_nhan": {"summary": "Thuận", "net": 3}},
    )
    a, b = _ppl()
    out = C.luan_so_doi(person_a=a, person_b=b)
    assert out["bat_tu_hop_hon"]["is_neutral_tie"] is False
    assert out["tu_vi_phu_the_cheo"]["is_neutral_tie"] is False
    assert out["concord_is_tie_artifact"] is False
    assert out["concord_strict"] == "đồng_tham"
    assert out["concord_tie_note_vi"] == ""
    # 2 factor lành (+8 mỗi lá) = 66; cộng đôi 3*(3+3) = +18 -> 84
    assert out["score_without_double_count"] == 66
    assert out["panorama_net_adjustment"] == 18
    assert out["overall_score"] == 84


def test_one_sided_missing_engine_is_not_tie_artifact(monkeypatch) -> None:
    def boom(*_a, **_k):
        raise RuntimeError("lỗi Bát Tự")

    monkeypatch.setattr(C, "analyze_compatibility", boom)
    monkeypatch.setattr(
        C,
        "quy_luat_phu_the",
        lambda _ls: {"panorama_hon_nhan": {"summary": "Hòa", "net": 0}},
    )
    a, b = _ppl()
    out = C.luan_so_doi(person_a=a, person_b=b)
    assert out["concord"] == "một_phía"
    assert out["concord_is_tie_artifact"] is False
    assert out["concord_strict"] == "một_phía"
    assert out["tu_vi_phu_the_cheo"]["is_neutral_tie"] is True
