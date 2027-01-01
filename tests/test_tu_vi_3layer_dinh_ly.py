"""Kiểm chứng nối động 63 Định Lý Gốc Trung Đạo vào /api/tu-vi/3-layer/from-birth (0-LLM, Zero-PII)."""
from __future__ import annotations

import asyncio

import api.tu_vi_3layer as mod
import api.tu_vi_routes as tv_routes
import engine.tinh_hoa.dinh_ly_matcher as matcher
from engine.tinh_hoa.dinh_ly_goc import doc_dinh_ly_goc


def _stub_r3l(_inp):
    return {
        "muoi_hai_cung": [],
        "lop_1_chuyen_ve_anh": "",
        "lop_2_vi_sao": "",
        "lop_3_sach_co": {},
        "warnings": [],
    }


def _cast_with(menh_branch="Dần", chinh_tinh=None, phu_tinh=None, sat_tinh=None):
    return {
        "la_so": {
            "year_stem": "Giáp",
            "year_branch": "Tý",
            "menh_branch": menh_branch,
            "than_branch": "Dần",
            "cuc_name": "Thủy Nhị Cục",
            "palaces": [{"name": "Mệnh", "branch_index": 2}],
            "chinh_tinh": chinh_tinh or {},
            "phu_tinh": phu_tinh or {},
            "sat_tinh": sat_tinh or {},
            "tu_hoa": {},
            "dai_van": [],
        }
    }


def test_tu_vi_3layer_returns_dinh_ly_van_hanh(monkeypatch):
    valid_ids = {item["id"] for item in doc_dinh_ly_goc()}
    monkeypatch.setattr(mod, "render_3_layer", _stub_r3l)
    res = asyncio.run(mod.render_from_birth(mod.BirthInput(
        birth_datetime_local="1990-05-15T10:30",
        gender="nam",
    )))
    dls = res.get("dinh_ly_van_hanh")
    assert isinstance(dls, list) and 2 <= len(dls) <= 3
    for item in dls:
        assert item["id"] in valid_ids
        assert item.get("ly_do_khop")
        assert item.get("ten")
    menh_chi = res["la_so_input"]["menh_palace"]
    menh_phu = res["la_so_input"]["phu_tinh_per_palace"].get(menh_chi, [])
    has_kk = any(s in menh_phu for s in ("dia_khong", "dia_kiep"))
    if not has_kk:
        assert all(item["id"] != "khong_kiep" for item in dls)


def test_tu_vi_3layer_dinh_ly_maps_menh_stars_and_sat_tinh_dedup(monkeypatch):
    captured: dict = {}
    real_fn = matcher.chon_dinh_ly_van_hanh

    def spy_matcher(sd, overview=None, limit=3, **kwargs):
        captured["sd"] = sd
        captured["limit"] = limit
        captured["kwargs"] = kwargs
        return real_fn(sd, overview=overview, limit=limit, **kwargs)

    monkeypatch.setattr(
        tv_routes,
        "tu_vi_cast",
        lambda _req: _cast_with(
            chinh_tinh={"Thiên Cơ": 2, "Tham Lang": 2},
            phu_tinh={"Tả Phù": 2, "Địa Kiếp": 2},
            sat_tinh={"Địa Kiếp": 2, "Hỏa Tinh": 2},
        ),
    )
    monkeypatch.setattr(matcher, "chon_dinh_ly_van_hanh", spy_matcher)
    monkeypatch.setattr(mod, "render_3_layer", _stub_r3l)

    res = asyncio.run(mod.render_from_birth(mod.BirthInput(
        birth_datetime_local="1990-05-15T10:30",
        gender="nam",
    )))
    assert captured["limit"] == 3
    assert captured["kwargs"].get("max_per_mon") == 3
    tv = captured["sd"]["tu_vi"]
    assert set(tv["menh_stars"]) == {"Thiên Cơ", "Tham Lang"}
    assert set(tv["sat_at_menh"]) == {"Địa Kiếp", "Hỏa Tinh"}
    assert tv["sat_count_at_menh"] == 2
    # Với max_per_mon=3, cả 3 thẻ đều lấy đúng từ tín hiệu Tử Vi thật (không rơi sang bat_tu_dieu_hau)
    ids = [item["id"] for item in res["dinh_ly_van_hanh"]]
    assert len(ids) == 3
    assert "bat_tu_dieu_hau" not in ids
    assert "tu_phu_sat_pha" in ids


def test_tu_vi_3layer_dinh_ly_invalid_menh_and_exception(monkeypatch):
    import engine.tu_vi.cach_cuc_named as ccn

    monkeypatch.setattr(ccn, "cach_theo_sach", lambda _ls: [])
    monkeypatch.setattr(mod, "render_3_layer", _stub_r3l)
    # menh_branch rác -> KHÔNG giả Vô chính diệu, trả []
    monkeypatch.setattr(tv_routes, "tu_vi_cast", lambda _req: _cast_with(menh_branch="xyz"))
    res_bad = asyncio.run(mod.render_from_birth(mod.BirthInput(
        birth_datetime_local="1990-05-15T10:30",
        gender="nam",
    )))
    assert res_bad["dinh_ly_van_hanh"] == []

    # Exception trong matcher -> logger.warning + []
    monkeypatch.setattr(tv_routes, "tu_vi_cast", lambda _req: _cast_with(chinh_tinh={"Thiên Cơ": 2}))
    monkeypatch.setattr(matcher, "chon_dinh_ly_van_hanh", lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("boom")))
    res_err = asyncio.run(mod.render_from_birth(mod.BirthInput(
        birth_datetime_local="1990-05-15T10:30",
        gender="nam",
    )))
    assert res_err["dinh_ly_van_hanh"] == []


def test_tu_vi_3layer_dinh_ly_vo_chinh_dieu(monkeypatch):
    monkeypatch.setattr(mod, "render_3_layer", _stub_r3l)
    monkeypatch.setattr(tv_routes, "tu_vi_cast", lambda _req: _cast_with(chinh_tinh={}))
    res = asyncio.run(mod.render_from_birth(mod.BirthInput(
        birth_datetime_local="1990-05-15T10:30",
        gender="nam",
    )))
    assert res["dinh_ly_van_hanh"][0]["id"] == "vo_chinh_dieu"


def test_dinh_ly_matcher_default_keeps_one_per_mon():
    out = matcher.chon_dinh_ly_van_hanh(
        {"tu_vi": {"menh_stars": ["Tham Lang", "Thiên Cơ"], "sat_at_menh": ["Địa Không"], "sat_count_at_menh": 1}},
        limit=3,
    )
    mons = [item["mon"] for item in out]
    assert len(mons) == len(set(mons))
