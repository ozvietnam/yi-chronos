"""Security tests for api/hoang_cuc.py SVG CSP/nosniff headers and exception masking."""

from __future__ import annotations

from unittest.mock import patch

from fastapi.testclient import TestClient

import api.main as main_mod

client = TestClient(main_mod.app)


def test_hoang_cuc_svg_headers_and_error_masking() -> None:
    sentinel = "INTERNAL_HOANG_CUC_SECRET_42"

    r_strip = client.get("/api/hoang-cuc/nam-que-strip.svg?birth=1990&now=2026")
    assert r_strip.status_code == 200
    assert r_strip.headers.get("x-content-type-options") == "nosniff"
    assert "default-src 'none'" in (r_strip.headers.get("content-security-policy") or "")

    r_donam = client.get("/api/hoang-cuc/do-nam.svg?birth=1990-05-15%2008:30&gender=nam&year=2026")
    assert r_donam.status_code == 200
    assert r_donam.headers.get("x-content-type-options") == "nosniff"
    assert "default-src 'none'" in (r_donam.headers.get("content-security-policy") or "")

    with patch("engine.tu_vi.do_nam_svg.do_nam_svg", side_effect=RuntimeError(sentinel)):
        r_err = client.get("/api/hoang-cuc/do-nam.svg?birth=1990-05-15%2008:30")
        assert r_err.status_code == 400
        assert sentinel not in r_err.json()["detail"]

    with patch("api.hoang_cuc.cast_hoang_cuc", side_effect=ValueError(sentinel)):
        r_tc = client.get("/api/hoang-cuc/the-cuc?year=2026")
        assert r_tc.status_code == 400
        assert sentinel not in r_tc.json()["detail"]
