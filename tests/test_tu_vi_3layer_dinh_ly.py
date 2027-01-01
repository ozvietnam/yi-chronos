"""Kiểm chứng nối động 63 Định Lý Gốc Trung Đạo vào /api/tu-vi/3-layer/from-birth (0-LLM, Zero-PII)."""
from __future__ import annotations

import asyncio

import api.tu_vi_3layer as mod
from engine.tinh_hoa.dinh_ly_goc import doc_dinh_ly_goc


def test_tu_vi_3layer_returns_dinh_ly_van_hanh(monkeypatch):
    valid_ids = {item["id"] for item in doc_dinh_ly_goc()}
    monkeypatch.setattr(mod, "render_3_layer", lambda _inp: {
        "muoi_hai_cung": [],
        "lop_1_chuyen_ve_anh": "",
        "lop_2_vi_sao": "",
        "lop_3_sach_co": {},
        "warnings": [],
    })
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
    # Đảm bảo khong_kiep chỉ bật khi Mệnh thực sự có Địa Không hoặc Địa Kiếp
    menh_chi = res["la_so_input"]["menh_palace"]
    menh_phu = res["la_so_input"]["phu_tinh_per_palace"].get(menh_chi, [])
    has_kk = any(s in menh_phu for s in ("dia_khong", "dia_kiep"))
    if not has_kk:
        assert all(item["id"] != "khong_kiep" for item in dls)


def test_tu_vi_3layer_dinh_ly_maps_menh_stars_and_sat(monkeypatch):
    def fake_cast(_req):
        return {
            "la_so": {
                "year_stem": "Giáp",
                "year_branch": "Tý",
                "menh_branch": "Dần",
                "than_branch": "Dần",
                "cuc_name": "Thủy Nhị Cục",
                "palaces": [{"name": "Mệnh", "branch_index": 2}],
                "chinh_tinh": {"Thiên Cơ": 2},
                "phu_tinh": {"Địa Không": 2, "Tả Phù": 2},
                "tu_hoa": {},
                "dai_van": [],
            }
        }

    captured: dict = {}
    import api.tu_vi_routes as tv_routes
    import engine.tinh_hoa.dinh_ly_matcher as matcher

    real_fn = matcher.chon_dinh_ly_van_hanh

    def spy_matcher(sd, overview=None, limit=3):
        captured["sd"] = sd
        captured["limit"] = limit
        return real_fn(sd, overview=overview, limit=limit)

    monkeypatch.setattr(tv_routes, "tu_vi_cast", fake_cast)
    monkeypatch.setattr(matcher, "chon_dinh_ly_van_hanh", spy_matcher)
    monkeypatch.setattr(mod, "render_3_layer", lambda _inp: {
        "muoi_hai_cung": [],
        "lop_1_chuyen_ve_anh": "",
        "lop_2_vi_sao": "",
        "lop_3_sach_co": {},
        "warnings": [],
    })
    res = asyncio.run(mod.render_from_birth(mod.BirthInput(
        birth_datetime_local="1990-05-15T10:30",
        gender="nam",
    )))
    assert captured["limit"] == 3
    tv = captured["sd"]["tu_vi"]
    assert tv["menh_stars"] == ["Thiên Cơ"]
    assert tv["sat_at_menh"] == ["Địa Không"]
    assert tv["sat_count_at_menh"] == 1
    assert isinstance(res.get("dinh_ly_van_hanh"), list) and 2 <= len(res["dinh_ly_van_hanh"]) <= 3
