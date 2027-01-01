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
                assert prof["ngu_uan"] is None
                assert prof["v3"] is None
                assert prof["sao_o_dau_thi"] is None
                assert "luan_giai_sau" not in prof

        blob = json.dumps([by_name[s]["hinh_tuong"] for s in expected_stars], ensure_ascii=False).lower()
        for bad in ("lê văn sửu", "bôn ba", "vương đình chỉ", "tuvibonba", "sao_noi_dung_synth"):
            assert bad not in blob, (user, bad)
