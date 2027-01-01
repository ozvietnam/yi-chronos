# -*- coding: utf-8 -*-
"""Hồi quy [376-API-01]: sạch 'Nô Bộc' ở vu-tru/luc và sạch câu nhắc nội bộ Bát Tự ở adr0002/polyphonic."""

from datetime import datetime

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api import wiki_strata12 as api_wiki
from engine.vu_tru_phai import _tu_vi


def test_vu_tru_phai_tu_vi_uses_cong_su_not_no_boc() -> None:
    cells = _tu_vi(datetime(1990, 5, 17, 8, 30))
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
    dangling = []
    for item in body.get("items") or ():
        for voice in item.get("da_thanh_truong_phai") or ():
            st = str(voice.get("statement_vi") or "").strip()
            if "KHÔNG tự ý đổi dụng thần" in st or "không tự đổi dụng thần" in st or "đã tính của máy chủ" in st:
                leaks.append((item.get("slug"), st))
            if st.endswith((",", ";")):
                dangling.append((item.get("slug"), st))
            if item.get("school") == "bat_tu" and st.count("(") != st.count(")"):
                dangling.append((item.get("slug"), st))
    assert not leaks, f"Rò câu nhắc nội bộ: {leaks[:3]}"
    assert not dangling, f"Dấu câu treo hoặc ngoặc lẻ sau khi dọn: {dangling[:3]}"

    cleaned = api_wiki._clean_public_overview_text(
        "Khi chạm biên cực vượng (>= 80%), nêu song song hai nhà và KHÔNG tự ý đổi dụng thần đã tính của máy chủ."
    )
    assert "KHÔNG tự ý đổi dụng thần" not in cleaned
    assert "đọc song song hai góc nhìn tham chiếu." in cleaned
    assert not cleaned.endswith((",", ";"))

    paren_cleaned = api_wiki._clean_public_overview_text(
        "Xem xét song song hai nhà (KHÔNG tự ý đổi dụng thần)."
    )
    assert paren_cleaned.count("(") == paren_cleaned.count(")")
    assert "KHÔNG tự ý đổi dụng thần" not in paren_cleaned
