"""Kiểm thử gắn `dung_than_method_plain_pair("benh_duoc")` & rào phi y khoa cho `benh_thuoc_detector` (Đợt 337)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from engine.bat_tu.benh_thuoc_detector import (
    BenhThuocResult,
    detect_benh_thuoc,
    render_benh_thuoc_markdown,
)
from engine.bat_tu.constants import BRANCH_ELEMENT, BRANCH_HIDDEN_STEMS, STEM_ELEMENT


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
            "year": _pillar("Mậu", "Thìn"),
            "month": _pillar("Kỷ", "Mùi"),
            "day": _pillar("Giáp", "Tuất"),
            "hour": _pillar("Bính", "Ngọ"),
        }
    }


def test_detect_benh_thuoc_attaches_plain_dual_and_non_medical_guard() -> None:
    res = detect_benh_thuoc(_sample_tu_tru())
    data = res.to_dict()
    pd = data["plain_dual"]
    assert isinstance(pd, dict)
    assert pd["code"] == "benh_duoc"
    assert pd["plain_label"] == "Gỡ đúng điểm nghẽn cấu trúc"
    assert "không liên quan chẩn đoán hay thuốc y khoa" in pd["dieu_tiet"].lower()
    assert "không phải bùa chú" in pd["epistemic_note_vi"].lower()

    md = render_benh_thuoc_markdown(res)
    assert "Diễn giải đời thường (Gỡ đúng điểm nghẽn cấu trúc)" in md
    assert "Đời sống 2027:" in md
    assert "không liên quan chẩn đoán hay thuốc y khoa" in md.lower()


def test_render_benh_thuoc_handles_missing_plain_dual() -> None:
    res = BenhThuocResult(
        benh_list=[],
        benh_count=0,
        co_thuoc_count=0,
        vo_thuoc_count=0,
        overall_grade="khó_đoán",
        narrative="Mẫu thử",
        trich_dan=[],
        plain_dual=None,
    )
    md = render_benh_thuoc_markdown(res)
    assert "Mẫu thử" in md
    assert "Diễn giải đời thường" not in md

    dot_res = BenhThuocResult(
        benh_list=[],
        benh_count=0,
        co_thuoc_count=0,
        vo_thuoc_count=0,
        overall_grade="khó_đoán",
        narrative="Mẫu thử",
        trich_dan=[],
        plain_dual={
            "plain_label": "Gỡ điểm nghẽn",
            "tuong_thien_nhien": "Suối thông.",
            "tuong_doi_song_hien_dai": "Ví dụ.",
            "dieu_tiet": "Rào phi y khoa.",
        },
    )
    dot_md = render_benh_thuoc_markdown(dot_res)
    assert "Suối thông · Đời sống 2027: Ví dụ. Rào phi y khoa." in dot_md
    assert ".." not in dot_md


def test_benh_thuoc_api_exposes_plain_dual_and_markdown_guard() -> None:
    resp = TestClient(app).post(
        "/api/bat-tu/benh-thuoc",
        json={
            "birth_datetime_local": "1990-03-15T08:00",
            "gender": "nam",
            "timezone": "Asia/Ho_Chi_Minh",
        },
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["benh_thuoc"]["plain_dual"]["code"] == "benh_duoc"
    assert "không liên quan chẩn đoán hay thuốc y khoa" in body["markdown"].lower()


def test_benh_thuoc_and_tong_sat_clean_2027_wording() -> None:
    from pathlib import Path
    from engine.bat_tu.tong_cach_route import PATH_TONG_SAT

    bt_src = Path(__file__).resolve().parents[1].joinpath("engine/bat_tu/benh_thuoc_detector.py").read_text(encoding="utf-8")
    for bad in ("Anh em tranh ăn của mình", "gặp khắc dễ vỡ", "hoạ phúc khó đoán (Trích"):
        assert bad not in bt_src, bad
    assert "thuận theo quyền lực" not in PATH_TONG_SAT["ly_do_sach"]
    assert "thuận theo khung kỷ luật" in PATH_TONG_SAT["ly_do_sach"]
