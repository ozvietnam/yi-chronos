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
    # Cấm rò dữ liệu cá nhân, IP nội bộ, khóa bí mật hoặc sách non-PD bị khóa.
    for forbidden in ("192.168.", ".env", "X-API-Key", "Campbell", "Cheiro", "Kim Thuyết", "Lại Minh Thắng"):
        assert forbidden not in text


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
    m = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', html, flags=re.S)
    assert m is not None, "Thiếu khối JSON-LD trong index.html"
    data = json.loads(m.group(1))
    assert data["@context"] == "https://schema.org"
    types = {item["@type"] for item in data["@graph"]}
    assert {"WebSite", "WebApplication"} <= types
    for item in data["@graph"]:
        assert item["url"] == "https://kinhdich.online/"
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
    (target / "_phu_thai_vi_layer3.json").write_text(
        json.dumps({"source": "Q4", "model": "test", "passages": [{"id": 1}]}),
        encoding="utf-8",
    )
    resp_ok = Response()
    out_ok = app_main.yi_publishing_phu_thai_vi(resp_ok)
    assert out_ok["status"] == "ok"
    assert out_ok["count"] == 1
    assert resp_ok.headers["Cache-Control"] == "public, max-age=3600, stale-while-revalidate=86400"


def test_eclipses_sets_private_cache_control(monkeypatch) -> None:
    monkeypatch.setattr(app_main, "_call_astro", lambda *_a, **_kw: [])
    resp = Response()
    out = app_main.eclipses_api(birth_at="1990-05-15T03:30:00Z", response=resp, span_years=40)
    assert out["ephemeris_source"] == "JPL DE440s"
    assert resp.headers["Cache-Control"] == "private, max-age=86400"
