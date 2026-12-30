"""Hồi quy: _detect_hoa_ki nhận khóa 'Kỵ' (theo cast_la_so) & _load_pack_cached không thrash khi scope='all'."""

from __future__ import annotations

from fastapi.testclient import TestClient

import api.nhan_tuong_routes as nt_routes
from api.main import app
from engine.tu_vi.phu_the.nen import _detect_hoa_ki, chiem_phu_the


def test_detect_hoa_ki_accepts_ky_key_and_warns() -> None:
    from engine.tu_vi.an_sao import cast_la_so

    ls = cast_la_so(
        lunar_month=4, lunar_day=15, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam"
    )
    assert ls["tu_hoa"]["Kỵ"] == "Thái Dương"
    phu_the_idx = ls["chinh_tinh"]["Thái Dương"]
    assert _detect_hoa_ki(ls, phu_the_idx) == ["Thái Dương"]
    res = chiem_phu_the(ls, gender="nam")
    assert any("Thái Dương Hóa Kỵ tại Phu Thê" in w for w in res["canh_bao"])


def test_nhan_tuong_pack_cache_avoids_thrash_on_scope_all() -> None:
    nt_routes._load_pack_cached.cache_clear()
    client = TestClient(app)
    r1 = client.get("/api/nhan-tuong/sach-12-tang?scope=all&limit=36")
    r2 = client.get("/api/nhan-tuong/sach-12-tang?scope=all&limit=36")
    r3 = client.get("/api/nhan-tuong/sach-12-tang?scope=core&limit=19")
    assert r1.status_code == 200 and r2.status_code == 200 and r3.status_code == 200
    assert len(r1.json()["monographs"]) == 36
    assert len(r3.json()["monographs"]) == 19
    info = nt_routes._load_pack_cached.cache_info()
    assert info.maxsize == 4
    # Lượt r1 nạp 3 gói (miss=3), lượt r2 (3 hit) + r3 (1 hit) = 4 hits, 0 eviction
    assert info.hits >= 4
    assert info.misses == 3
