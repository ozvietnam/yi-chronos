# -*- coding: utf-8 -*-
"""Kiểm thử SEO/GEO (`llms.txt`, `robots.txt`, `sitemap.xml`, JSON-LD) và `Cache-Control`."""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from fastapi import Response

import api.main as app_main

_ROOT = Path(__file__).resolve().parents[1]
_PUBLIC = _ROOT / "client" / "webapp" / "public"
_INDEX = _ROOT / "client" / "webapp" / "index.html"


def test_llms_txt_valid_and_safe() -> None:
    text = (_PUBLIC / "llms.txt").read_text(encoding="utf-8")
    assert text.startswith("# YI-Chronos (kinhdich.online)")
    assert "https://kinhdich.online/" in text
    assert "PUBLIC-DOMAIN" in text
    assert "đọc đồng dạng" in text.lower()
    # Cấm rò dữ liệu cá nhân, IP nội bộ, khóa bí mật hoặc tài liệu khóa.
    for forbidden in ("192.168.", ".env", "X-API-Key", "Campbell", "Kim Thuyết", "Lại Minh Thắng"):
        assert forbidden not in text
    assert "xem nhanh cơ bản miễn phí" in text.lower()
    for school in ("Tử Vi Đẩu Số", "Bát Tự", "Chu Dịch", "Kỳ Môn Độn Giáp", "Lục Hào", "Mai Hoa Dịch Số", "Hoàng Cực Kinh Thế", "Thiết Bản Thần Số", "Hà Lạc Lý Số", "Phong Thủy", "Nhân Tướng Học", "Đông Y Vận Khí"):
        assert school in text


def test_robots_and_sitemap_valid() -> None:
    robots = (_PUBLIC / "robots.txt").read_text(encoding="utf-8")
    assert "Sitemap: https://kinhdich.online/sitemap.xml" in robots
    assert "Disallow: /api/" in robots

    xml_text = (_PUBLIC / "sitemap.xml").read_text(encoding="utf-8")
    root = ET.fromstring(xml_text)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text for el in root.findall("sm:url/sm:loc", ns)]
    assert "https://kinhdich.online/" in locs
    assert "https://kinhdich.online/dai-van.html" in locs


def test_index_html_json_ld_valid() -> None:
    html = _INDEX.read_text(encoding="utf-8")
    desc = re.search(r'<meta name="description" content="([^"]+)"', html)
    assert desc is not None and len(desc.group(1)) <= 160
    m = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', html, flags=re.S)
    assert m is not None, "Thiếu khối JSON-LD trong index.html"
    data = json.loads(m.group(1))
    assert data["@context"] == "https://schema.org"
    types = {item["@type"] for item in data["@graph"]}
    assert {"WebSite", "WebApplication"} <= types
    for item in data["@graph"]:
        assert item["url"] == "https://kinhdich.online/"
        if item["@type"] == "Organization":
            assert "inLanguage" not in item
        else:
            assert item["inLanguage"] == "vi"
        assert "offers" not in item


def test_phu_thai_vi_cache_control_success_and_error(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(app_main, "PUBLISHING_PROJECT_ROOT", tmp_path)
    resp_err = Response()
    out_err = app_main.yi_publishing_phu_thai_vi(resp_err)
    assert out_err["status"] == "error"
    assert resp_err.headers["Cache-Control"] == "no-store"

    target = tmp_path / "data" / "yi_publishing" / "translations" / "tuvidauso-zh"
    target.mkdir(parents=True)
    (target / "_phu_thai_vi_layer3.json").write_text("[1, 2, 3]", encoding="utf-8")
    resp_bad = Response()
    out_bad = app_main.yi_publishing_phu_thai_vi(resp_bad)
    assert out_bad["status"] == "error"
    assert resp_bad.headers["Cache-Control"] == "no-store"

    (target / "_phu_thai_vi_layer3.json").write_text(
        json.dumps({"source": "Q4", "model": "test", "passages": [{"id": 1}]}),
        encoding="utf-8",
    )
    resp_ok = Response()
    out_ok = app_main.yi_publishing_phu_thai_vi(resp_ok)
    assert out_ok["status"] == "ok"
    assert out_ok["count"] == 1
    assert resp_ok.headers["Cache-Control"] == "public, max-age=3600, stale-while-revalidate=86400"


def test_eclipses_and_llms_via_testclient(monkeypatch) -> None:
    from fastapi.testclient import TestClient

    monkeypatch.setattr(app_main, "_call_astro", lambda *_a, **_kw: [])
    client = TestClient(app_main.app)

    r_ok = client.get("/api/eclipses?birth_at=1990-05-15T03:30:00Z&span_years=40")
    assert r_ok.status_code == 200
    assert r_ok.json()["ephemeris_source"] == "JPL DE440s"
    assert r_ok.headers.get("cache-control") == "private, max-age=86400"

    r_bad = client.get("/api/eclipses?birth_at=not-a-date")
    assert r_bad.status_code == 422
    assert r_bad.headers.get("cache-control") is None

    if (_ROOT / "client" / "webapp" / "dist" / "llms.txt").exists():
        r_llms = client.get("/llms.txt")
        assert r_llms.status_code == 200
        assert r_llms.headers["content-type"].startswith("text/plain")
        assert r_llms.headers.get("cache-control") == "public, max-age=3600"


def test_dai_van_html_seo_and_contrast() -> None:
    html = (_PUBLIC / "dai-van.html").read_text(encoding="utf-8")
    assert '<link rel="canonical" href="https://kinhdich.online/dai-van.html"/>' in html
    assert '<link rel="icon" type="image/svg+xml" href="/favicon.svg"/>' in html
    assert 'poster="/chia-se.png"' in html
    assert "aspect-ratio:16 / 9" in html
    assert (_PUBLIC / "chia-se.png").exists()
    assert 'og:image" content="https://kinhdich.online/chia-se.png"' in html
    assert 'og:image:width" content="1200"' in html
    assert 'og:image:height" content="630"' in html
    desc = re.search(r'<meta name="description" content="([^"]+)"', html)
    assert desc is not None and len(desc.group(1)) <= 160
    m = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', html, flags=re.S)
    assert m is not None
    data = json.loads(m.group(1))
    assert data["@type"] == "WebPage"
    assert data["url"] == "https://kinhdich.online/dai-van.html"
    for bad in ("Times New Roman", "AI-driven", "Engine kiểm chứng"):
        assert bad not in html
    assert not re.search(r"#5a6670", html, flags=re.I)
    assert 'href="/"' in html


def test_wiki12_static_endpoints_set_cache_control_on_200_only(monkeypatch) -> None:
    from fastapi.testclient import TestClient

    import api.wiki_strata12 as ws

    monkeypatch.setattr(ws, "list_polyphonic_topics", lambda **_kw: {"items": []})
    monkeypatch.setattr(ws, "get_tan_bien_benh_nang_guard", lambda: {"enabled": True})
    monkeypatch.setattr(
        ws,
        "search_cjk_unified",
        lambda **_kw: {"lexicon_items": [], "passages": [], "tabular_verses": []},
    )
    monkeypatch.setattr(ws, "search_lexicon_4col", lambda **_kw: {"items": []})
    monkeypatch.setattr(ws, "lookup_char_etymology_safe", lambda *_a, **_kw: [])
    monkeypatch.setattr(ws, "extract_particles_safe", lambda *_a, **_kw: [])
    monkeypatch.setattr(ws, "list_kinh_truyen_160_safe", lambda **_kw: {"items": []})
    monkeypatch.setattr(
        ws,
        "search_shuowen_safe",
        lambda **_kw: {"radicals": [], "entries": []},
    )
    monkeypatch.setattr(ws, "get_shuowen_overview_safe", lambda: {"total": 540})

    def _fake_graph(slug: str):
        if slug == "missing":
            return None
        if slug == "locked":
            raise PermissionError("locked")
        return {"nodes": []}

    def _fake_pdf(slug: str):
        if slug == "missing":
            return None
        if slug == "locked":
            raise PermissionError("locked")
        if slug == "broken":
            raise RuntimeError("pdf down")
        return (b"%PDF-1.4\n%%EOF\n", "ok.pdf")

    monkeypatch.setattr(ws, "build_debate_graph", _fake_graph)
    monkeypatch.setattr(ws, "render_monograph_pdf", _fake_pdf)

    client = TestClient(app_main.app)
    expected_cc = ws._STATIC_CATALOG_CACHE_CONTROL
    for url in (
        "/api/wiki-12-tang/adr0002/polyphonic",
        "/api/wiki-12-tang/adr0002/tan-bien-guard",
        "/api/wiki-12-tang/lexicon/search?q=a",
        "/api/wiki-12-tang/kinh-truyen-160",
        "/api/wiki-12-tang/thuyet-van-540",
        "/api/wiki-12-tang/monographs/demo/debate-graph",
        "/api/wiki-12-tang/monographs/demo/export-pdf",
    ):
        r = client.get(url)
        assert r.status_code == 200, url
        assert r.headers.get("cache-control") == expected_cc, url
        if url.endswith("/export-pdf"):
            assert r.headers.get("content-disposition") == 'attachment; filename="ok.pdf"'
            assert r.headers.get("x-content-type-options") == "nosniff"

    # cjk-search trả passages từ wiki.sqlite3 nên TUYỆT ĐỐI không gắn Cache-Control public.
    r_cjk = client.get("/api/wiki-12-tang/cjk-search?q=a")
    assert "public" not in (r_cjk.headers.get("cache-control") or "")

    # 403 / 404 / 503 / 422 không được gắn Cache-Control public.
    for err_url, code in (
        ("/api/wiki-12-tang/monographs/missing/debate-graph", 404),
        ("/api/wiki-12-tang/monographs/locked/debate-graph", 403),
        ("/api/wiki-12-tang/monographs/missing/export-pdf", 404),
        ("/api/wiki-12-tang/monographs/locked/export-pdf", 403),
        ("/api/wiki-12-tang/monographs/broken/export-pdf", 503),
        ("/api/wiki-12-tang/thuyet-van-540?volume=99", 422),
    ):
        r_err = client.get(err_url)
        assert r_err.status_code == code, err_url
        assert "public" not in (r_err.headers.get("cache-control") or ""), err_url
