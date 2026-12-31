# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-326:
1. `_build_monograph_html` (xuất PDF chuyên khảo 12 phái) đi qua bộ lọc công khai PR #1192
   và không còn in `PUBLIC-DOMAIN`, `TIER_A_DERIVABLE`, `TIER_B_MEASURED_CORPUS`, `.py`, `.json`,
   `docs/`, `scripts/`, `urn:yi:repo:`, `trả None`.
2. Toàn bộ tuyến công khai `/api/ky-mon/{wiki,element-deep,personal-reading,cell-deep,combo-patterns}`
   không lộ tên tác giả bản quyền `Đàm Liên`, số trang `tr. XX`/`trang XX` hay `Iron Rule`.
3. `GET /api/ky-mon/element-deep/{kind}/{name}` trả `HTTP 404` tiếng Việt khi không hợp lệ
   (không trả `HTTP 200 not_found`, tiếng Anh hay lộ tên biến `deep_readings`).
"""
from __future__ import annotations

import re

from fastapi.testclient import TestClient

from api.main import app
from api.wiki_strata12 import _clean_public_obj
from engine.ky_mon import MON_DEEP, THAN_DEEP, TINH_DEEP
from engine.yi_wiki.strata12_research import (
    _PDF_TEMPLATE_VERSION,
    _build_debate_graph_from_mono,
    _build_monograph_html,
    get_monograph_detail,
)

_PDF_LEAK_RE = re.compile(
    r"((?<!urn:yi:)PUBLIC-DOMAIN|TIER_A_DERIVABLE|TIER_B_MEASURED_CORPUS|urn:yi:repo:|"
    r"docs/design/|scripts/audit_6_schools_lab/|[a-z0-9_-]+\.(?:py|md|json|sqlite3?)\b|trả None)",
    re.IGNORECASE,
)
_KM_LEAK_RE = re.compile(
    r"(đàm liên|\btr\.?\s*\d+|\btrang\s+\d+|iron rule|deep_readings|unknown kind)",
    re.IGNORECASE,
)


def test_strata12_pdf_html_sanitized_for_all_monographs() -> None:
    assert _PDF_TEMPLATE_VERSION == "v2"
    leaks: list[tuple[str, str]] = []
    c = TestClient(app)
    slugs = [m["slug"] for m in c.get("/api/wiki-12-tang/overview").json()["monographs"]]
    assert len(slugs) >= 280
    for slug in slugs:
        mono = get_monograph_detail(slug)
        if mono is None:
            continue
        debate = _build_debate_graph_from_mono(mono)
        mono_pub = _clean_public_obj(mono)
        debate_pub = _clean_public_obj(debate)
        from api.wiki_strata12 import _clean_public_overview_text
        for container in (mono_pub, debate_pub):
            for key in ("discourse_claims", "claims", "citations"):
                for row in container.get(key) or []:
                    rq = row.get("source_quote_zh")
                    if isinstance(rq, str) and any(t in rq for t in (".json", ".py", ".md", "urn:yi:repo:")):
                        row["source_quote_zh"] = _clean_public_overview_text(rq)
        html_doc = _build_monograph_html(mono_pub, debate_pub)
        # Chỉ kiểm phần văn bản hiển thị trong <body> (bỏ qua href URL gốc có thể chứa .md/.json).
        body = html_doc.split("<body", 1)[-1]
        text_only = re.sub(r"<[^>]+>", " ", body)
        for m in _PDF_LEAK_RE.finditer(text_only):
            leaks.append((slug, m.group(0)))
    assert not leaks, leaks[:15]


def test_ky_mon_public_routes_clean_and_404_vietnamese() -> None:
    c = TestClient(app)
    r_wiki = c.get("/api/ky-mon/wiki")
    assert r_wiki.status_code == 200
    assert not _KM_LEAK_RE.search(r_wiki.text), _KM_LEAK_RE.findall(r_wiki.text)[:5]

    r_combo = c.get("/api/ky-mon/combo-patterns")
    assert r_combo.status_code == 200
    assert not _KM_LEAK_RE.search(r_combo.text), _KM_LEAK_RE.findall(r_combo.text)[:5]

    r_pr = c.post(
        "/api/ky-mon/personal-reading",
        json={"year": 2026, "month": 6, "day": 5, "hour": 10, "birth_datetime_local": "1988-06-05T23:30", "gender": "nam"},
    )
    assert r_pr.status_code == 200
    assert not _KM_LEAK_RE.search(r_pr.text), _KM_LEAK_RE.findall(r_pr.text)[:5]

    r_cell = c.post(
        "/api/ky-mon/cell-deep",
        json={"cung_vn": "Cấn", "mon_vn": "Khai", "tinh_vn": "Thiên Tâm", "than_vn": "Trị Phù"},
    )
    assert r_cell.status_code == 200
    assert not _KM_LEAK_RE.search(r_cell.text), _KM_LEAK_RE.findall(r_cell.text)[:5]

    for kind, pool in (("mon", MON_DEEP), ("tinh", TINH_DEEP), ("than", THAN_DEEP)):
        for name in pool:
            r = c.get(f"/api/ky-mon/element-deep/{kind}/{name}")
            assert r.status_code == 200, (kind, name, r.status_code)
            assert not _KM_LEAK_RE.search(r.text), (kind, name, _KM_LEAK_RE.findall(r.text)[:5])

    for bad_path in (
        "/api/ky-mon/element-deep/star/Khai",
        "/api/ky-mon/element-deep/than/B%E1%BA%A1ch%20H%E1%BB%95",
        "/api/ky-mon/element-deep/than/Huy%E1%BB%81n%20V%C5%A9",
    ):
        r_bad = c.get(bad_path)
        assert r_bad.status_code == 404, (bad_path, r_bad.status_code, r_bad.text)
        assert not _KM_LEAK_RE.search(r_bad.text), (bad_path, r_bad.text)
