"""Kiểm thử gắn `dung_than_method_plain_pair("phu_uc")` vào `phu_uc_route` (Đợt 338)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from engine.bat_tu.constants import BRANCH_ELEMENT, BRANCH_HIDDEN_STEMS, STEM_ELEMENT
from engine.bat_tu.phu_uc_route import PhuUcResult, render_phu_uc_markdown, route_phu_uc


def _pillar(stem: str, branch: str) -> dict:
    return {
        "stem": stem,
        "branch": branch,
        "stem_element": STEM_ELEMENT[stem],
        "branch_element": BRANCH_ELEMENT[branch].lower(),
        "hidden_stems": list(BRANCH_HIDDEN_STEMS[branch]),
    }


def _sample_tu_tru() -> dict:
    return {
        "pillars": {
            "year": _pillar("Canh", "Ngọ"),
            "month": _pillar("Kỷ", "Mão"),
            "day": _pillar("Giáp", "Tuất"),
            "hour": _pillar("Bính", "Thìn"),
        }
    }


def test_route_phu_uc_attaches_plain_dual_and_markdown() -> None:
    res = route_phu_uc(_sample_tu_tru())
    pd = res.to_dict()["plain_dual"]
    assert isinstance(pd, dict)
    assert pd["code"] == "phu_uc"
    assert pd["plain_label"] == "Bồi chỗ nhẹ, bớt chỗ tràn"
    assert "không phải bùa chú" in pd["epistemic_note_vi"].lower()

    md = render_phu_uc_markdown(res)
    assert "Diễn giải đời thường (Bồi chỗ nhẹ, bớt chỗ tràn)" in md
    assert "Đời sống 2027:" in md
    assert ".." not in md


def test_render_phu_uc_handles_missing_and_trailing_dot() -> None:
    base = route_phu_uc(_sample_tu_tru())
    no_pd = PhuUcResult(**{**base.to_dict(), "plain_dual": None})
    assert "Diễn giải đời thường" not in render_phu_uc_markdown(no_pd)

    dot_pd = PhuUcResult(
        **{
            **base.to_dict(),
            "plain_dual": {
                "plain_label": "Mẫu thử",
                "tuong_thien_nhien": "Sông êm.",
                "tuong_doi_song_hien_dai": "Nhịp đều.",
                "dieu_tiet": "Giữ cân.",
            },
        }
    )
    md = render_phu_uc_markdown(dot_pd)
    assert "Sông êm · Đời sống 2027: Nhịp đều. Giữ cân." in md
    assert ".." not in md


def test_phu_uc_api_exposes_plain_dual() -> None:
    resp = TestClient(app).post(
        "/api/bat-tu/phu-uc-route",
        json={
            "birth_datetime_local": "1990-03-15T08:00",
            "gender": "nam",
            "timezone": "Asia/Ho_Chi_Minh",
        },
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["phu_uc"]["plain_dual"]["code"] == "phu_uc"
    assert "Diễn giải đời thường (Bồi chỗ nhẹ, bớt chỗ tràn)" in body["markdown"]
