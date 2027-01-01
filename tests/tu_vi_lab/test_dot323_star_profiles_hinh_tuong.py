"""Hồi quy Đợt 323 (`decisions/0054`):
Gắn kho Hình Tượng Đời Sống Hiện Đại 2027 (`hinh_tuong_hien_dai.json`) vào
`GET /api/tu-vi/star-profiles` cho cả khách ẩn danh lẫn owner mà vẫn giữ
đúng rào chắn allowlist ẩn danh (không rò `ngu_uan`, `v3`, `luan_giai_sau`).
"""
from __future__ import annotations

import json

from fastapi.testclient import TestClient

from engine.tinh_hoa.hinh_tuong_hien_dai import TRUONG_BAT_BUOC
from engine.tu_vi import list_chinh_tinh


def test_star_profiles_exposes_hinh_tuong_public_and_owner(monkeypatch) -> None:
    import api.auth as auth_mod
    from api.main import app

    client = TestClient(app)
    expected_stars = {s.ten_vi for s in list_chinh_tinh()}
    assert len(expected_stars) == 14

    for user, expect_owner in ((None, False), ({"user_id": "own1", "role": "owner"}, True)):
        monkeypatch.setattr(auth_mod, "get_current_user", lambda _req, _u=user: _u)
        r = client.get("/api/tu-vi/star-profiles")
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "ok"
        by_name = {p["co_ban"]["ten_vi"]: p for p in body["profiles"]}
        assert expected_stars.issubset(by_name.keys())

        for star in expected_stars:
            prof = by_name[star]
            ht = prof.get("hinh_tuong")
            assert isinstance(ht, dict), (user, star, ht)
            assert set(ht.keys()) == set(TRUONG_BAT_BUOC), (user, star, ht)
            for k in TRUONG_BAT_BUOC:
                assert isinstance(ht[k], str) and ht[k].strip(), (user, star, k)
            if not expect_owner:
                assert set(prof.keys()) == {
                    "co_ban",
                    "ngu_uan",
                    "v3",
                    "sao_o_dau_thi",
                    "mieu_ham_12_chi",
                    "hinh_tuong",
                }, (user, star, prof.keys())
                assert prof["ngu_uan"] is None
                assert prof["v3"] is None
                assert prof["sao_o_dau_thi"] is None
                assert "luan_giai_sau" not in prof

        blob = json.dumps([by_name[s]["hinh_tuong"] for s in expected_stars], ensure_ascii=False).lower()
        for bad in ("lê văn sửu", "bôn ba", "vương đình chỉ", "tuvibonba", "sao_noi_dung_synth"):
            assert bad not in blob, (user, bad)


def test_star_profiles_vcd_none_and_phu_tinh_strips_extra_keys_and_whitespace(monkeypatch) -> None:
    import api.auth as auth_mod
    from api.main import app
    from engine.tinh_hoa import hinh_tuong_hien_dai as ht_mod
    from engine.tu_vi import ngu_uan as nu_mod

    monkeypatch.setattr(auth_mod, "get_current_user", lambda _req: None)
    orig_get = nu_mod.get_star_profile
    monkeypatch.setattr(
        nu_mod,
        "get_star_profile",
        lambda name: {"tom_gon": ["Linh hoạt"]} if name == "Vô Chính Diệu" else orig_get(name),
    )
    monkeypatch.setattr(nu_mod, "list_phu_tinh_with_v3", lambda: ["Hóa Kỵ"])
    monkeypatch.setattr(
        ht_mod,
        "lay_hinh_tuong_sao",
        lambda name: (
            {
                "ten": "Hóa Kỵ",
                "tuong_thien_nhien": "  Nước xoáy quanh ghềnh đá  ",
                "tuong_hien_dai_thuan": "  Người rà lỗi kỹ  ",
                "tuong_hien_dai_qua_tai": "  Người soi quá mức  ",
                "cach_cam_lai": "  Chốt rõ 1 điểm cần sửa  ",
            }
            if name == "Hóa Kỵ"
            else None
        ),
    )

    client = TestClient(app)
    r = client.get("/api/tu-vi/star-profiles")
    assert r.status_code == 200
    by_name = {p["co_ban"]["ten_vi"]: p for p in r.json()["profiles"]}
    assert "Vô Chính Diệu" in by_name
    assert by_name["Vô Chính Diệu"]["hinh_tuong"] is None

    hk = by_name["Hóa Kỵ"]["hinh_tuong"]
    assert set(hk.keys()) == set(TRUONG_BAT_BUOC)
    assert "ten" not in hk
    assert hk["tuong_thien_nhien"] == "Nước xoáy quanh ghềnh đá"
    assert all(v == v.strip() for v in hk.values())
