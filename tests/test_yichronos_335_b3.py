"""Kiểm thử hồi quy YICHRONOS-335 Lô 3 (Đông Y, Tết xuất hành & Thiết Bản)."""
from __future__ import annotations

import re

from fastapi.testclient import TestClient

from api.main import app
from engine.dong_y.lieu_phap_tuong_so import get_paradigm_overview
from engine.dong_y.tang_phu_chan_doan import (
    chan_doan_tang_phu,
    render_tang_phu_markdown,
)
from engine.phong_thuy.tet_xuat_hanh import gieo_que_dau_xuan

_CLIENT = TestClient(app, raise_server_exceptions=False)
_FORBIDDEN_MODERN = ("Chữa bệnh theo Chu Dịch", "Lý Ngọc Sơn", "Lý Kiện Dân")
_FORBIDDEN_TB = ("Trung Châu Cổ Tịch Xuất Bản Xã", "NhâmNgọ", "CanhNgọ", "#9", "#10")
_SIMPLIFIED_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
_SPACED_CAN_CHI_RE = re.compile(r"^\S+ \S+$")
_SPACED_BAT_TU_RE = re.compile(r"^\S+(?: \S+){7}$")


def test_dong_y_engines_free_of_modern_book_attribution() -> None:
    tp_md = render_tang_phu_markdown(chan_doan_tang_phu("đau đầu, mất ngủ"))
    ref_src = str(get_paradigm_overview().get("source", ""))
    for bad in _FORBIDDEN_MODERN:
        assert bad not in tp_md
        assert bad not in ref_src


def test_tet_xuat_hanh_note_has_no_markdown_stars() -> None:
    res = gieo_que_dau_xuan("2027-02-06", "Thìn")
    note = res["adr0002_note_vi"]
    assert "*" not in note
    assert "Mai Hoa Dịch Số" in note
    assert "không phải lời tiên tri chắc chắn" in note


def test_thiet_ban_endpoints_vietnamese_method_phap_and_spaced_can_chi() -> None:
    base = {"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam"}
    for ep in (
        "kao-khac",
        "bat-quai-gia-tac",
        "dai-van-so",
        "luu-nien-so",
        "truoc-sau-que",
        "tien-hau-thien",
        "luc-hao-can-chi",
        "tien-hau-thien-thu-so",
        "nhat-chu-hoa-que",
        "thap-nhi-tich",
        "quai-trung",
        "nguyen-hoi-van-the",
    ):
        r = _CLIENT.post(f"/api/thiet-ban/{ep}", json=base)
        assert r.status_code == 200, f"{ep}: {r.status_code} {r.text}"
        data = r.json()
        txt = r.text
        for bad in _FORBIDDEN_TB:
            assert bad not in txt, f"{ep} leaked {bad!r}"
        method_val = str(data.get("method", ""))
        assert not _SIMPLIFIED_RE.search(method_val), method_val
        assert "_phap" not in data, f"{ep} leaked _phap"
        if "phap" in data:
            assert not _SIMPLIFIED_RE.search(str(data["phap"])), data["phap"]
        assert '"_phap"' not in txt, f"{ep} leaked nested _phap"
        if "bat_tu" in data:
            assert _SPACED_BAT_TU_RE.match(str(data["bat_tu"])), data["bat_tu"]

    dv = _CLIENT.post("/api/thiet-ban/dai-van-so", json=base).json()["dai_van"]
    assert dv and all(_SPACED_CAN_CHI_RE.match(x["van"]) for x in dv)
    ln = _CLIENT.post("/api/thiet-ban/luu-nien-so", json=base).json()["luu_nien"]
    assert ln and all(_SPACED_CAN_CHI_RE.match(x["can_chi"]) for x in ln)


def test_suc_khoe_sau_and_dong_y_reject_invalid_gender() -> None:
    for path in (
        "/api/bat-tu/suc-khoe-sau",
        "/api/dong-y/full",
        "/api/thiet-ban/lap-so",
        "/api/thiet-ban/dai-van-so",
    ):
        for bad_gender in ("khac", "nu", "nũ"):
            r = _CLIENT.post(
                path,
                json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": bad_gender},
            )
            assert r.status_code == 422, f"{path} gender={bad_gender!r} -> {r.status_code}: {r.text}"
        for ok_gender in ("nam", "nữ", "nu\u031b\u0303"):
            r = _CLIENT.post(
                path,
                json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": ok_gender},
            )
            assert r.status_code == 200, f"{path} gender={ok_gender!r} -> {r.status_code}: {r.text}"


def test_strip_internal_thiet_ban_keys_handles_tuple_and_collision() -> None:
    from api.thiet_ban import _strip_internal_thiet_ban_keys

    got = _strip_internal_thiet_ban_keys(({"_phap": "A"}, {"_phap": "B", "phap": "GOC"}))
    assert isinstance(got, tuple)
    assert got[0] == {"phap": "A"}
    assert got[1]["phap"] == "GOC" and got[1]["_phap"] == "B"


def test_hoang_cuc_nam_que_returns_vietnamese_names() -> None:
    for path, params in (
        ("/api/hoang-cuc/nam-que", {"year": 2027}),
        ("/api/hoang-cuc/the-cuc", {"year": 2027, "atoms": "false"}),
    ):
        r = _CLIENT.get(path, params=params)
        assert r.status_code == 200, f"{path}: {r.text}"
        nq = r.json()["nam_que"]
        for key in ("value_que", "van_que", "the_que"):
            val = str(nq.get(key, ""))
            assert val and not _SIMPLIFIED_RE.search(val), f"{path} {key}={val!r}"
            assert nq.get(f"{key}_han"), f"{path} missing {key}_han"
