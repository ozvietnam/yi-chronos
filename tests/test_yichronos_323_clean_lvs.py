# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-319 (phần sót 31 điểm 'Lê Văn Sửu' ở Ca 323):
Khách ẩn danh trên 3 tuyến `/api/tu-vi/{cuc-list,do-hinh-co,star-profiles}`:
- Luôn có `Cache-Control: private, no-store` và `Vary`.
- 0 lần xuất hiện 'Lê Văn Sửu', 'Học Thuyết Âm Dương Ngũ Hành', 'ÂDNH', 'Quảng Tây', số trang sách hiện đại.
- Chủ trang (`owner`) vẫn xem đầy đủ chú thích học thuật.
- Kiểm `ReDoS` an toàn trên đầu vào 40.000 ký tự.
"""
from __future__ import annotations

import json
import time

from fastapi.testclient import TestClient

_FORBIDDEN_TOKENS = (
    "lê văn sửu",
    "học thuyết âm dương ngũ hành",
    "âdnh",
    "quảng tây",
    "p108",
    "p65",
    "p73",
    "p102",
    "p121",
    "p122",
    "p124",
    "p127",
    "p136",
    "p138",
    "p143",
    "p169",
    "tr. 21",
    "tr. 146",
    "tr. 190",
    "tr. 243",
    "tr. 136",
    "tr. 198",
    "tr.117",
    "bảng 3-",
    "bảng 4-",
    "hình 3-",
    "hình 4-",
)


def test_guest_redacts_modern_ngu_hanh_citations_across_3_routes(monkeypatch) -> None:
    import api.auth as auth_mod
    from api.main import app

    client = TestClient(app)

    for role_user in (None, {"user_id": "u1", "role": "user"}):
        monkeypatch.setattr(auth_mod, "get_current_user", lambda _req, _u=role_user: _u)
        for path in ("/api/tu-vi/cuc-list", "/api/tu-vi/do-hinh-co", "/api/tu-vi/star-profiles"):
            r = client.get(path)
            assert r.status_code == 200, (role_user, path, r.status_code)
            assert r.headers.get("cache-control") == "private, no-store", (path, r.headers)
            assert "Cookie" in (r.headers.get("vary") or ""), (path, r.headers)
            blob = json.dumps(r.json(), ensure_ascii=False).lower()
            hits = [tok for tok in _FORBIDDEN_TOKENS if tok in blob]
            assert not hits, (role_user, path, hits)

    monkeypatch.setattr(auth_mod, "get_current_user", lambda _req: None)
    # Giữ nguyên cổ văn public-domain (Dương Kế Châu, Tuệ Tĩnh)
    dh_guest = client.get("/api/tu-vi/do-hinh-co").json()
    assert "Dương Kế Châu" in dh_guest["dong_ho_12_canh"]["nguon"]
    assert "Tuệ Tĩnh" in json.dumps(dh_guest, ensure_ascii=False)

    sp_guest = client.get("/api/tu-vi/star-profiles").json()
    assert sp_guest["nen_tang"]["xuat_xu"]["luan_diem_tac_gia"] is None
    assert "Sách xác nhận:" not in sp_guest["nen_tang"]["tu_vi_dung_sinh_khac"]

    # Owner vẫn giữ nguyên chú thích học thuật trên cả 3 tuyến
    monkeypatch.setattr(auth_mod, "get_current_user", lambda _req: {"user_id": "own1", "role": "owner"})
    assert "Lê Văn Sửu" in client.get("/api/tu-vi/cuc-list").json()["source"]
    assert "Lê Văn Sửu" in json.dumps(client.get("/api/tu-vi/do-hinh-co").json(), ensure_ascii=False)
    assert "Lê Văn Sửu" in json.dumps(client.get("/api/tu-vi/star-profiles").json(), ensure_ascii=False)


def test_redact_modern_ngu_hanh_linear_40k() -> None:
    from api.tu_vi_routes import _redact_modern_ngu_hanh_public

    for payload in (
        {"text": "Lê Văn Sửu " + "(" * 40000 + "abc"},
        {"text": "(" + "Lê Văn Sửu " * 4000 + "x"},
    ):
        t0 = time.perf_counter()
        out = _redact_modern_ngu_hanh_public(payload)
        dt = time.perf_counter() - t0
        assert dt < 0.05, dt
        assert "lê văn sửu" not in out["text"].lower()
