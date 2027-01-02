"""Kiểm thử hồi quy YICHRONOS-342: làm sạch biên HTTP cung_reading & mã lỗi phe_menh."""
from __future__ import annotations

import json
import re
import time
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api import tu_vi_routes
from api.tu_vi_routes import _clean_cung_reading_str, _sanitize_cung_reading_public


def test_cung_reading_sanitizer_strips_internal_codes():
    sample = {
        "status": "ok",
        "kind": "cung_reading",
        "palaces": {
            "Mệnh": {
                "star_schemas": {
                    "Tử Vi": {
                        "note": "Thiên Tướng (Q1 p0028 — cảnh báo health), đối chiếu p0122-p0123 và Q3 p0186.",
                    }
                },
                "q1_passages": [
                    {
                        "source": "Q1 Phú Thái Vi",
                        "page": 28,
                        "line_id": "r006-l005",
                        "reasons": ["Khớp Q1 p0028 cảnh báo", "r012-l003"],
                    }
                ],
                "q3_passages": [
                    {
                        "source": "Q3",
                        "page": 186,
                        "line_id": "r001-l002",
                        "hanviet": "Tử Vi cư Ngọ",
                    }
                ],
            }
        },
    }
    clean = _sanitize_cung_reading_public(sample)
    txt = json.dumps(clean, ensure_ascii=False)
    assert not re.search(r"\bQ[1-4]\b|\bp0\d{3}\b|\br\d{3}[-_]l\d{3}\b|\"line_id\"|cảnh báo health", txt, re.I)
    assert clean["palaces"]["Mệnh"]["q1_passages"][0]["source"] == "Phú Thái Vi"
    assert clean["palaces"]["Mệnh"]["q3_passages"][0]["source"] == "Tử Vi Đẩu Số Toàn Thư (Quyển 3)"
    assert "tr. 122–123" in clean["palaces"]["Mệnh"]["star_schemas"]["Tử Vi"]["note"]


def test_cung_reading_sanitizer_linear_time_redos():
    for s in (" " * 40000 + "(p0123)", "(" + "a" * 40000 + "Q1 p0028", "(" + " " * 40000):
        t0 = time.perf_counter()
        _clean_cung_reading_str(s)
        assert (time.perf_counter() - t0) < 0.05


def test_phe_menh_error_returns_http_503(monkeypatch):
    class _FakeAnalyzer:
        def __init__(self, *_a, **_kw):
            pass

        def phe_menh(self):
            return {"status": "error", "message": "internal provider quota error"}

    monkeypatch.setattr(
        tu_vi_routes,
        "_resolve_person_from_request",
        lambda *_a, **_kw: SimpleNamespace(person_key="demo", name="Demo"),
    )
    import engine.tu_vi.analyzer as an_mod
    monkeypatch.setattr(an_mod, "TuViAnalyzer", _FakeAnalyzer)

    app = FastAPI()
    app.include_router(tu_vi_routes.router)
    client = TestClient(app)
    r = client.post("/api/tu-vi/analyze/phe_menh", json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam"})
    assert r.status_code == 503
    assert "internal provider quota error" not in r.text


def test_cung_reading_sanitizer_replaces_no_boc_keys_and_values():
    """Đổi khóa và chuỗi 'Nô Bộc' -> 'Cộng sự' (NFD, ALL-CAPS, lũy đẳng) ở biên HTTP cung_reading."""
    import unicodedata

    sample = {
        "status": "ok",
        "kind": "cung_reading",
        "palaces": {
            "Nô Bộc": {
                "note": "chủ thê tử nô bộc và NÔ BỘC",
                "nfd": unicodedata.normalize("NFD", "cung Nô Bộc"),
                "keep": "xnô bộc và nô bộcy",
                "q1_passages": [{"source": "Q1 Phú Nô Bộc"}],
            }
        },
    }
    clean = _sanitize_cung_reading_public(sample)
    assert "Nô Bộc" not in clean["palaces"]
    assert "Cộng sự" in clean["palaces"]
    nb = clean["palaces"]["Cộng sự"]
    assert nb["note"] == "chủ thê tử Cộng sự và CỘNG SỰ"
    assert nb["nfd"] == "cung Cộng sự"
    assert nb["keep"] == "xnô bộc và nô bộcy"
    assert nb["q1_passages"][0]["source"] == "Quyển 1 Phú Cộng sự"
    assert _sanitize_cung_reading_public(clean) == clean
    # Nhanh & tuyến tính với chuỗi dài
    t0 = time.perf_counter()
    assert "nô bộc" not in _clean_cung_reading_str("Nô Bộc " * 5000).lower()
    assert (time.perf_counter() - t0) < 0.05


def test_analyze_provider_error_returns_503_and_sanitizes_no_boc(monkeypatch):
    """ProviderError ở phu_reading trả 503 (không 500); dai_van/luu_nien/luu_nguyet sạch 'Nô Bộc'."""
    from engine.ai.providers.base import ProviderError
    import engine.tu_vi.analyzer as an_mod

    class _FakeAnalyzer:
        def __init__(self, *_a, **_kw):
            pass

        def phu_reading(self, *_a):
            raise ProviderError("upstream quota secret detail")

        def dai_van_annotate(self):
            return {"cycles": [{"palace": "Nô Bộc"}]}

        def luu_nien(self, *_a):
            return {"years": [{"tieu_han_palace": "Nô Bộc"}]}

        def luu_nguyet(self, *_a):
            return {"years": [{"months": [{"palace": "Nô Bộc"}]}]}

    monkeypatch.setattr(
        tu_vi_routes,
        "_resolve_person_from_request",
        lambda *_a, **_kw: SimpleNamespace(person_key="demo", name="Demo"),
    )
    monkeypatch.setattr(an_mod, "TuViAnalyzer", _FakeAnalyzer)

    app = FastAPI()
    app.include_router(tu_vi_routes.router)
    client = TestClient(app)
    body = {"birth_datetime_local": "1993-04-18T08:30", "gender": "nam"}

    r_err = client.post("/api/tu-vi/analyze/phu_reading", json=body)
    assert r_err.status_code == 503
    assert "upstream quota secret detail" not in r_err.text

    for kind in ("dai_van", "luu_nien", "luu_nguyet"):
        r = client.post(f"/api/tu-vi/analyze/{kind}", json=body)
        assert r.status_code == 200
        assert "nô bộc" not in r.text.lower(), (kind, r.text)
        assert "Cộng sự" in r.text, (kind, r.text)

    # Kiểm nhánh GET cache cũng lọc sạch 'Nô Bộc'
    monkeypatch.setattr(an_mod, "_cache_load", lambda *_a, **_kw: {"cycles": [{"palace": "Nô Bộc"}]})
    r_get = client.get("/api/tu-vi/analyze/khach_demo/dai_van")
    assert r_get.status_code == 200
    assert "nô bộc" not in r_get.text.lower()
    assert "Cộng sự" in r_get.text
