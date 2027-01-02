# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-326 (V2):
1. `_sanitize_monograph_pair_for_pdf` + `_build_monograph_html` (xuất PDF chuyên khảo 12 phái)
   dùng chung helper với `_cached_render_pdf`, kiểm toàn bộ HTML (gồm cả `<style>` `@bottom-left`)
   và không còn `PUBLIC-DOMAIN`, `TIER_A_DERIVABLE`, `TIER_B_MEASURED_CORPUS`, `TIER_C_HERITAGE_CONSENSUS`,
   `.py`, `.md`, `.json`, `docs/`, `scripts/`, `urn:yi:repo:`, `trả None`, `hien=48, phuc_than=12, missing=0`.
2. Toàn bộ tuyến công khai `/api/ky-mon/{wiki,element-deep,personal-reading,cell-deep,combo-patterns}`
   sạch `Đàm Liên`, `dam-lien`, `restoration_path`, `tr. XX`/`trang XX`, `Iron Rule`, `Chương I/II`,
   giữ `source_book.goc_nhin_dong_dieu`, không rỗng `viec_thuan`, không viết thường sau dấu chấm.
3. `sanitize_ky_mon_text` chạy tuyến tính `O(n)` trên chuỗi 40.000 khoảng trắng (chống ReDoS).
4. `GET /api/ky-mon/element-deep/{kind}/{name}` trả `HTTP 404` tiếng Việt khi không hợp lệ.
"""
from __future__ import annotations

import re
import time

from fastapi.testclient import TestClient

from api.main import app
from engine.ky_mon import MON_DEEP, THAN_DEEP, TINH_DEEP
from engine.ky_mon.public_sanitize import sanitize_ky_mon_text
from engine.yi_wiki.strata12_research import (
    _PDF_TEMPLATE_VERSION,
    _build_debate_graph_from_mono,
    _build_monograph_html,
    _sanitize_monograph_pair_for_pdf,
    get_monograph_detail,
)

_PDF_LEAK_RE = re.compile(
    r"((?<!urn:yi:)PUBLIC-DOMAIN|TIER_A_DERIVABLE|TIER_B_MEASURED_CORPUS|"
    r"TIER_C_HERITAGE_CONSENSUS|TIER_C_HEURISTIC|urn:yi:repo:|"
    r"docs/design/|scripts/audit_6_schools_lab/|[a-z0-9_-]+\.(?:py|md|json|sqlite3?)\b|"
    r"trả None|hien=48, phuc_than=12, missing=0)",
    re.IGNORECASE,
)
_KM_LEAK_RE = re.compile(
    r"(đàm liên|dam-lien|restoration_path|cuu_tinh_note_dam_lien|dam_lien_quote|\btr\.?\s*\d+|\btrang\s+\d+|"
    r"iron rule|deep_readings|unknown kind|chương [ivx\d]+|\(sách tham chiếu\))",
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
        mono_pub, debate_pub = _sanitize_monograph_pair_for_pdf(mono, debate)
        html_doc = _build_monograph_html(mono_pub, debate_pub)
        # Kiểm TOÀN BỘ HTML (gồm cả `<style>` `@bottom-left`!). Chỉ bỏ thẻ href URL gốc.
        no_href = re.sub(r'href="[^"]*"', "", html_doc)
        text_all = re.sub(r"<[^>]+>", " ", no_href)
        for m in _PDF_LEAK_RE.finditer(text_all):
            leaks.append((slug, m.group(0)))
    assert not leaks, leaks[:15]


def test_ky_mon_public_routes_clean_and_404_vietnamese() -> None:
    c = TestClient(app)
    r_wiki = c.get("/api/ky-mon/wiki")
    assert r_wiki.status_code == 200
    assert not _KM_LEAK_RE.search(r_wiki.text), _KM_LEAK_RE.findall(r_wiki.text)[:5]
    wiki = r_wiki.json()["wiki"]
    assert "goc_nhin_dong_dieu" in wiki["source_book"]
    assert "paradigm_alignment" not in wiki["source_book"]
    assert "restoration_path" not in wiki["source_book"]
    assert "cuu_tinh_note_dam_lien" not in wiki
    assert wiki["tinh"]["Thiên Trụ"]["viec_thuan"]
    assert wiki["tinh"]["Thiên Anh"]["viec_thuan"]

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
            assert ". cổ thư Kỳ Môn" not in r.text, (kind, name, r.text[:160])

    for bad_path in (
        "/api/ky-mon/element-deep/star/Khai",
        "/api/ky-mon/element-deep/than/B%E1%BA%A1ch%20H%E1%BB%95",
        "/api/ky-mon/element-deep/than/Huy%E1%BB%81n%20V%C5%A9",
    ):
        r_bad = c.get(bad_path)
        assert r_bad.status_code == 404, (bad_path, r_bad.status_code, r_bad.text)
        assert not _KM_LEAK_RE.search(r_bad.text), (bad_path, r_bad.text)


def test_sanitize_ky_mon_text_linear_40k_and_edge_cases() -> None:
    for s in (
        " " * 40000 + "(Đàm Liên",
        "Đàm Liên Chương " + " " * 40000 + "x",
        "Đàm Liên" + " " * 40000 + "x",
        "(" + " " * 40000 + "tr. 12",
        "a" + " " * 40000 + "x tr. 1",
    ):
        t0 = time.perf_counter()
        sanitize_ky_mon_text(s)
        dt = time.perf_counter() - t0
        assert dt < 0.05, (s[:24], dt)

    assert "thuộc Kim" in sanitize_ky_mon_text("Khai Môn (xem thêm Đàm Liên tr. 51, thuộc Kim) là cửa tốt.")
    assert "nguyên tắc đọc đồng dạng" in sanitize_ky_mon_text("theo đàm liên chương 2 tr. 51 và iron rule #4")
    assert "tr." not in sanitize_ky_mon_text("Xem thêm ở tr. 55 hoặc trang 120.")
    assert ". Cổ thư Kỳ Môn" in sanitize_ky_mon_text("Sao tiểu hung. Đàm Liên dặn rõ: thận trọng.")
