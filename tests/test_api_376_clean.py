# -*- coding: utf-8 -*-
"""Hồi quy [376-API-01]: sạch 'Nô Bộc' ở vu-tru/luc và sạch câu nhắc nội bộ Bát Tự ở adr0002/polyphonic."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api import wiki_strata12 as api_wiki
from engine.vu_tru_phai import _tu_vi
from datetime import datetime


def test_vu_tru_phai_tu_vi_uses_cong_su_not_no_boc() -> None:
    cells = _tu_vi(datetime(1988, 6, 5, 10, 30))
    labels = [c["nhan"] for c in cells]
    assert all("Nô Bộc" not in lbl for lbl in labels), labels
    assert any("Cộng sự" in lbl for lbl in labels), labels


def test_adr0002_polyphonic_strips_internal_dung_than_guard() -> None:
    app = FastAPI()
    app.include_router(api_wiki.router)
    client = TestClient(app)

    r = client.get("/api/wiki-12-tang/adr0002/polyphonic?limit=200")
    assert r.status_code == 200
    body = r.json()
    assert body["policy"] == "ADR-0002"
    leaks = []
    for item in body.get("items") or ():
        for voice in item.get("da_thanh_truong_phai") or ():
            st = str(voice.get("statement_vi") or "")
            if "KHÔNG tự ý đổi dụng thần" in st or "đã tính của máy chủ" in st:
                leaks.append((item.get("slug"), st))
    assert not leaks, f"Rò câu nhắc nội bộ: {leaks[:3]}"

    cleaned = api_wiki._clean_public_overview_text(
        "Khi chạm biên cực vượng (>= 80%), nêu song song hai nhà và KHÔNG tự ý đổi dụng thần đã tính của máy chủ."
    )
    assert "KHÔNG tự ý đổi dụng thần" not in cleaned
    assert "đọc song song hai góc nhìn tham chiếu" in cleaned
