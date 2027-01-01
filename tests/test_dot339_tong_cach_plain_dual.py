"""Kiểm thử gắn `dung_than_method_plain_pair("chuyen_vuong_tong")` vào `tong_cach_route` (Đợt 339)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from engine.bat_tu.constants import BRANCH_ELEMENT, BRANCH_HIDDEN_STEMS, STEM_ELEMENT
from engine.bat_tu.tong_cach_route import TongResult, render_tong_markdown, route_tong_cach


def _pillar(stem: str, branch: str) -> dict:
    return {
        "stem": stem,
        "branch": branch,
        "stem_element": STEM_ELEMENT[stem],
        "branch_element": BRANCH_ELEMENT[branch].lower(),
        "hidden_stems": list(BRANCH_HIDDEN_STEMS[branch]),
    }


def _non_tong_tu_tru() -> dict:
    return {
        "pillars": {
            "year": _pillar("Canh", "Ngọ"),
            "month": _pillar("Kỷ", "Mão"),
            "day": _pillar("Giáp", "Tuất"),
            "hour": _pillar("Bính", "Thìn"),
        }
    }


def _tong_tai_tu_tru() -> dict:
    # Giáp (Mộc) không có gốc Thủy/Mộc trong chi, cả lá nặng Thổ (Tài).
    return {
        "pillars": {
            "year": _pillar("Mậu", "Tuất"),
            "month": _pillar("Kỷ", "Sửu"),
            "day": _pillar("Giáp", "Tuất"),
            "hour": _pillar("Mậu", "Ngọ"),
        }
    }


def test_route_tong_cach_attaches_plain_dual_when_tong() -> None:
    res = route_tong_cach(_tong_tai_tu_tru())
    assert res.is_tong is True
    pd = res.to_dict()["plain_dual"]
    assert isinstance(pd, dict)
    assert pd["code"] == "chuyen_vuong_tong"
    assert pd["plain_label"] == "Thuận theo mạch khí chủ đạo"
    assert "không phải bùa chú" in pd["epistemic_note_vi"].lower()

    md = render_tong_markdown(res)
    assert "Diễn giải đời thường (Thuận theo mạch khí chủ đạo)" in md
    assert "Đời sống 2027:" in md
    assert ".." not in md


def test_route_tong_cach_none_plain_dual_when_not_tong() -> None:
    res = route_tong_cach(_non_tong_tu_tru())
    assert res.is_tong is False
    assert res.to_dict()["plain_dual"] is None
    assert "Diễn giải đời thường" not in render_tong_markdown(res)


def test_render_tong_handles_trailing_dot_and_missing_plain_dual() -> None:
    base = route_tong_cach(_tong_tai_tu_tru())
    no_pd = TongResult(**{**base.to_dict(), "plain_dual": None})
    assert "Diễn giải đời thường" not in render_tong_markdown(no_pd)

    dot_pd = TongResult(
        **{
            **base.to_dict(),
            "plain_dual": {
                "plain_label": "Mẫu thử",
                "tuong_thien_nhien": "Xuôi dòng.",
                "tuong_doi_song_hien_dai": "Tập trung thế mạnh.",
                "dieu_tiet": "Giữ giới hạn.",
            },
        }
    )
    md = render_tong_markdown(dot_pd)
    assert "Xuôi dòng · Đời sống 2027: Tập trung thế mạnh. Giữ giới hạn." in md
    assert ".." not in md


def test_tong_cach_api_returns_plain_dual_field() -> None:
    resp = TestClient(app).post(
        "/api/bat-tu/tong-cach-route",
        json={
            "birth_datetime_local": "1990-03-15T08:00",
            "gender": "nam",
            "timezone": "Asia/Ho_Chi_Minh",
        },
    )
    assert resp.status_code == 200, resp.text
    assert "plain_dual" in resp.json()["tong_cach"]


def test_tong_cach_paths_remove_feudal_stigma_keep_trich_dan() -> None:
    from engine.bat_tu.tong_cach_route import ALL_TONG_PATHS

    banned = ("phản đồ", "Mẹ + Anh Em", "mẹ + anh em", "dưới trướng", "tranh ăn", "Kiêu đoạt", "thất bại", "vô vọng")
    for p in ALL_TONG_PATHS:
        blob = " ".join([p["ten_viet"], p["condition"], p["ly_do_sach"], *p["hanh_dong"]])
        for bad in banned:
            assert bad not in blob, (p["path_id"], bad, blob)
        assert p["trich_dan"], p["path_id"]
