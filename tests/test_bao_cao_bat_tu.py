"""Báo cáo Bát Tự miễn phí (ADR-0031): đủ mười mục, nam nữ khác chiều, không lộ chữ của máy.

Bản cũ gọi sai tên tham số rồi bắt mọi lỗi: dụng thần, đại vận, Hà Lạc rỗng ở MỌI người nhiều tháng,
màn hình in "sẽ được bổ sung sau". Nên test chạy nhiều ngày sinh và đòi có nội dung thật."""
import json
import re
from datetime import datetime, timedelta

import pytest

from engine.yi_wiki import life_overview as bc

_NGAY = [datetime(1948, 1, 3, 23, 40) + timedelta(days=701 * i, hours=5 * i) for i in range(40)]


@pytest.fixture(autouse=True)
def nam_nay(monkeypatch):
    monkeypatch.setattr(bc, "_nam_nay", lambda: 2026)


def _lap(ngay, gioi="nữ", **k):
    return bc.generate_life_overview(ngay.isoformat(), gender=gioi, name="Lan", **k)


@pytest.mark.parametrize("gioi", ["nam", "nữ"])
def test_muoi_muc_deu_co_noi_dung(gioi):
    for ngay in _NGAY:
        r = _lap(ngay, gioi)
        assert len(r["section_3_dung_than"]["loi"]) >= 2
        assert len(r["section_4_dai_van"]["vans"]) == 8
        assert len(r["section_5_ha_lac"]["chang"]) == 12 and r["section_5_ha_lac"]["tien"]["ten"]
        assert r["section_6_career"]["candidates"] and r["section_9_favorable"]["favorable"]["colors"]
        chu = json.dumps(r, ensure_ascii=False)
        assert not re.search(r"error|None|null, null|self|pressure|wealth|seal|Đệ tử|Thầy|bổ sung sau", chu.replace('"marriage": null', "")), ngay


def test_nam_nu_di_nguoc_chieu():
    for ngay in _NGAY[:12]:
        nam, nu = (_lap(ngay, g)["section_4_dai_van"]["vans"] for g in ("nam", "nữ"))
        assert nam[0]["can_chi"] != nu[0]["can_chi"]
    assert _lap(_NGAY[0], "nu") == _lap(_NGAY[0], "nữ")


def test_hai_cach_chon_dung_than_khac_nhau_thi_noi_ro():
    kq = [_lap(n)["section_3_dung_than"] for n in _NGAY]
    assert {d["chac"] for d in kq} == {True, False}
    for d in kq:
        assert any("chỉ để tham khảo" in c or "có thể khác" in c for c in d["loi"]) is not d["chac"]


def test_dung_mot_chang_dang_di():
    r = _lap(datetime(1990, 3, 14, 8))
    assert [v["dang_di"] for v in r["section_4_dai_van"]["vans"]].count(True) == 1
    assert [c["dang_di"] for c in r["section_5_ha_lac"]["chang"]].count(True) == 1


def test_loi_thi_bao_loi_khong_lo_ruot_may():
    from fastapi.testclient import TestClient
    from api.main import app
    khach = TestClient(app)
    r_lo = khach.post("/api/yi-wiki/life-overview", json={"birth_iso": "T08:00:00"})
    d_lo = r_lo.json()
    assert r_lo.status_code == 422 and set(d_lo) == {"detail"} and isinstance(d_lo["detail"], str) and d_lo["detail"].startswith("Chưa")
    r_ad = khach.post("/api/yi-wiki/auspicious-day", json={"birth_iso": "T08:00:00", "target_year": 2027, "target_month": 1})
    d_ad = r_ad.json()
    assert r_ad.status_code == 422 and set(d_ad) == {"detail"} and isinstance(d_ad["detail"], str) and d_ad["detail"].startswith("Chưa")
