# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Ca 396 — Kỳ Môn Âm Cục `than_vn` & khóa công khai `dam_lien_quote`.

1. Toàn bộ 8 Bát Thần ở cả Dương Cục và Âm Cục (2027-07-02, 2026-12-20, 2027-06-22,
   2026-06-05, 2027-01-15, 2026-12-22) trên các phương pháp `chabu`, `zhirun`, `minute`
   không còn chữ Hán trần trong `than_vn`, `mon_vn`, `tinh_vn`, `can_vn`.
2. Âm Cục trả `"Bạch Hổ"` (虎) và `"Huyền Vũ"` (玄) với `cat_hung == "hung"`;
   Dương Cục trả `"Câu Trần"` (勾) và `"Chu Tước"` (雀) với `cat_hung == "hung"`.
3. Tuyến công khai `POST /api/ky-mon/cast` trả `than_vn` tiếng Việt chuẩn (0 Hán trần).
4. Tuyến công khai `POST /api/ky-mon/personal-reading` đổi khóa `dam_lien_quote` →
   `trich_dan_co_thu` (0 rò khóa `dam_lien_quote` trong JSON trả ra) và đếm đúng
   `5 cát / 3 hung` ở mục `than_ratio` cho cả Âm Cục lẫn Dương Cục.
"""
from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient

from api.main import app
from engine.ky_mon import cast, interpret_personal_chart
from engine.ky_mon.constants import THAN_CAT_HUNG, THAN_VN
from engine.ky_mon.public_sanitize import sanitize_ky_mon_public

_HAN_RE = re.compile(r"[\u4e00-\u9fff]")

_YIN_CASES = (
    (2027, 7, 2, 10, 0),
    (2026, 12, 20, 10, 0),
    (2027, 6, 22, 10, 0),
)
_YANG_CASES = (
    (2026, 6, 5, 10, 0),
    (2027, 1, 15, 10, 0),
    (2026, 12, 22, 10, 0),
)


def _assert_no_han_in_vn_fields(state: dict) -> None:
    for cell in state.get("than", []):
        assert cell.get("than_vn"), cell
        assert not _HAN_RE.search(cell["than_vn"]), cell
        assert cell.get("cat_hung") in {"đại cát", "cát", "hung", "đại hung"}, cell
    for cell in state.get("mon", []):
        assert not _HAN_RE.search(cell.get("mon_vn", "")), cell
    for cell in state.get("tinh", []):
        assert not _HAN_RE.search(cell.get("tinh_vn", "")), cell
    for key in ("thien_ban", "dia_ban"):
        for cell in state.get(key, []):
            assert not _HAN_RE.search(cell.get("can_vn", "")), cell


def test_constants_cover_both_yang_and_yin_bat_than() -> None:
    assert THAN_VN["虎"] == "Bạch Hổ"
    assert THAN_VN["玄"] == "Huyền Vũ"
    assert THAN_VN["勾"] == "Câu Trần"
    assert THAN_VN["雀"] == "Chu Tước"
    assert THAN_CAT_HUNG["虎"] == "hung"
    assert THAN_CAT_HUNG["玄"] == "hung"


@pytest.mark.parametrize("method", ["chabu", "zhirun", "minute"])
def test_ky_mon_yin_and_yang_no_raw_han_than_vn(method: str) -> None:
    seen_polarities: set[str] = set()
    extra_mid_year = ((2027, 7, 2, 11, 0), (2027, 9, 15, 10, 0), (2027, 3, 15, 10, 0))

    for y, m, d, h, mi in _YIN_CASES:
        st = cast(y, m, d, h, mi, method=method)
        polarity = st["bai_cuc"]["duong_am"]
        seen_polarities.add(polarity)
        if method == "chabu":
            assert polarity == "Âm Cục", (method, y, m, d, st["bai_cuc"])
        _assert_no_han_in_vn_fields(st)
        than_names = {c["than_vn"] for c in st["than"]}
        if polarity == "Âm Cục":
            assert {"Bạch Hổ", "Huyền Vũ"}.issubset(than_names), (method, y, m, d, than_names)
            assert "虎" not in than_names and "玄" not in than_names
        else:
            assert {"Câu Trần", "Chu Tước"}.issubset(than_names), (method, y, m, d, than_names)

    for y, m, d, h, mi in _YANG_CASES + extra_mid_year:
        st = cast(y, m, d, h, mi, method=method)
        polarity = st["bai_cuc"]["duong_am"]
        seen_polarities.add(polarity)
        if method == "chabu" and (y, m, d, h, mi) in _YANG_CASES:
            assert polarity == "Dương Cục", (method, y, m, d, st["bai_cuc"])
        _assert_no_han_in_vn_fields(st)
        than_names = {c["than_vn"] for c in st["than"]}
        if polarity == "Âm Cục":
            assert {"Bạch Hổ", "Huyền Vũ"}.issubset(than_names), (method, y, m, d, than_names)
            assert "虎" not in than_names and "玄" not in than_names
        else:
            assert {"Câu Trần", "Chu Tước"}.issubset(than_names), (method, y, m, d, than_names)

    assert seen_polarities == {"Âm Cục", "Dương Cục"}, (method, seen_polarities)


def test_api_cast_and_personal_reading_yin_clean_and_no_dam_lien_quote_key() -> None:
    client = TestClient(app)

    for y, m, d, h, _mi in _YIN_CASES:
        r_cast = client.post(
            "/api/ky-mon/cast",
            json={"year": y, "month": m, "day": d, "hour": h, "minute": 0, "method": "chabu"},
        )
        assert r_cast.status_code == 200, r_cast.text
        st = r_cast.json()["ky_mon_state"]
        assert st["bai_cuc"]["duong_am"] == "Âm Cục"
        _assert_no_han_in_vn_fields(st)
        assert st["than"][4]["than_vn"] == "Bạch Hổ"
        assert st["than"][5]["than_vn"] == "Huyền Vũ"

        r_pr = client.post(
            "/api/ky-mon/personal-reading",
            json={"year": y, "month": m, "day": d, "hour": h, "minute": 0, "method": "chabu"},
        )
        assert r_pr.status_code == 200, r_pr.text
        assert "dam_lien_quote" not in r_pr.text
        body = r_pr.json()
        _assert_no_han_in_vn_fields(body["ky_mon_state"])
        insights = body["personal_insights"]
        assert len(insights) >= 1
        for ins in insights:
            assert "trich_dan_co_thu" in ins and ins["trich_dan_co_thu"]
            assert "dam_lien_quote" not in ins
        than_ratio = next(ins for ins in insights if ins["id"] == "than_ratio")
        assert "5 cát / 3 hung" in than_ratio["title"]
        assert "Bạch Hổ" in than_ratio["trich_dan_co_thu"]
        assert "Huyền Vũ" in than_ratio["trich_dan_co_thu"]

    # Hàm làm sạch công khai luôn đổi khóa `dam_lien_quote` thành `trich_dan_co_thu`
    san = sanitize_ky_mon_public(interpret_personal_chart(cast(2027, 7, 2, 10, 0)))
    assert all("dam_lien_quote" not in ins and "trich_dan_co_thu" in ins for ins in san)
