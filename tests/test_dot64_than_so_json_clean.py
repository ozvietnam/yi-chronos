# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 64 (đóng phiếu QA `01a2c883`):
- Sạch `predict`, `compiled`, `public-domain`, `map về`, `quan-sát`, `anh nên`,
  `Paradigm thời đại` trong dữ liệu Thần Số `data/than_so/master/*.json` và
  `engine/yi_wiki/tam_nguyen_cuu_van.py`.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

_FORBIDDEN_RE = re.compile(
    r"(\bpredict\b|\bcompiled\b|public-domain|map về|quan-sát|anh nên|Paradigm thời đại|"
    r"quan-vật-trace-tính|gần paradigm|lucky charm|money=9)",
    re.IGNORECASE,
)


def _walk_user_strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            # Bỏ qua trường chú thích kỹ thuật / khóa nội bộ không trả cho người đọc
            if k in {"doc", "school_boundary_m2", "sources_catalog", "forbid"}:
                continue
            yield from _walk_user_strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_user_strings(v, f"{path}[{i}]")


def test_than_so_master_json_user_strings_clean() -> None:
    leaks = []
    for rel in (
        "data/than_so/master/cycles.json",
        "data/than_so/master/chaldean_compound_numbers.json",
        "data/than_so/master/core_numbers.json",
        "data/than_so/master/cross_bind_dong_phuong.json",
        "data/than_so/master/cheiro_birth_numbers.json",
        "data/than_so/master/karmic_debt.json",
        "data/than_so/master/number_meanings.json",
        "data/than_so/master/interpretation_principles.json",
    ):
        data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for p, s in _walk_user_strings(data, rel):
            m = _FORBIDDEN_RE.search(s)
            if m:
                leaks.append(f"{p}: {m.group(0)!r} in {s[:80]!r}")
    assert not leaks, "\n".join(leaks)


def test_tam_nguyen_cuu_van_clean_note() -> None:
    from engine.yi_wiki.tam_nguyen_cuu_van import build_context

    out = build_context(2026)
    assert "Paradigm thời đại" not in out
    assert "KHÔNG predict" not in out
    assert "Quy chiếu thời đại, KHÔNG dự đoán cát/hung cá nhân." in out


def test_yichronos_341b_than_so_public_endpoints_and_html_clean() -> None:
    """Chặn rò Campbell/Decoz/worldnumerology/YI-CHRONOS/schema v2/Method A/Moon–Neptune."""
    from fastapi.testclient import TestClient

    from api.main import app
    from engine.than_so import cast_than_so
    from engine.than_so.compatibility import analyze_compatibility
    from engine.than_so.public_clean import sanitize_than_so_obj
    from engine.than_so.report_html import chart_to_html, compatibility_to_html

    bad_re = re.compile(
        r"campbell|decoz|worldnumerology|lynsreadings|affinitynumerology|tracuuthansohoc|"
        r"yi-chronos|schema v\d+|method a|method facts|không publish|"
        r"moon[–-]neptune|sun[–-]uranus|series 2–7|series 1–4|tích chập|43\.046\.721|9\^8|tổ hợp đều|"
        r"chuẩn yi|main line|cornerstone|capstone|first vowel|essence|duality|missing_ocr|"
        r"\(~L\d+\)|jordan|goodwin",
        re.IGNORECASE,
    )

    def _scan_values(obj, path, hits):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k == "inventory_p0":
                    continue
                _scan_values(v, f"{path}.{k}", hits)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                _scan_values(v, f"{path}[{i}]", hits)
        elif isinstance(obj, str):
            m = bad_re.search(obj)
            if m:
                hits.append(f"{path}:{m.group(0)} in {obj[max(0, m.start()-20):m.end()+25]!r}")

    client = TestClient(app)
    hits: list[str] = []

    # OpenAPI docstring sạch Decoz
    openapi = client.get("/openapi.json")
    assert openapi.status_code == 200
    for ep in ("/api/than-so/cast", "/api/than-so/report-pdf", "/api/than-so/compatibility", "/api/than-so/compatibility-pdf", "/api/than-so/glossary"):
        ep_txt = json.dumps(openapi.json()["paths"][ep], ensure_ascii=False)
        assert not re.search(r"decoz|campbell", ep_txt, re.IGNORECASE), f"openapi {ep}: {ep_txt}"

    # Glossary sạch
    r_gl = client.get("/api/than-so/glossary")
    assert r_gl.status_code == 200
    _scan_values(r_gl.json(), "glossary", hits)

    # Edge-case domain & relationship_type fallback
    from engine.than_so.public_clean import format_relationship_type_vi, sanitize_than_so_text
    assert "worldnumerology" not in sanitize_than_so_text("worldnumerology").lower()
    assert ".com" not in sanitize_than_so_text("lynsreadings.com").lower()
    assert ".com" not in sanitize_than_so_text("affinitynumerology.com").lower()
    assert "decoz" not in format_relationship_type_vi("decoz_test").lower()
    for legacy, expected in (
        (
            "tích chập chính xác toàn bộ 9^8 = 43.046.721 tổ hợp đều theo trọng số hiện hành",
            "trên toàn bộ phân bố lý thuyết theo trọng số hiện hành",
        ),
        (
            "tích chập chính xác toàn bộ 9^8 = 43.046.721 theo trọng số hiện hành",
            "trên toàn bộ phân bố lý thuyết theo trọng số hiện hành",
        ),
        (
            "tích chập chính xác toàn bộ 9^8 = 43.046.721",
            "trên toàn bộ phân bố lý thuyết",
        ),
        (
            "tính đầy đủ trên toàn bộ 43.046.721 tổ hợp đều",
            "trên toàn bộ phân bố lý thuyết",
        ),
        (
            "tính đầy đủ trên toàn bộ 9^8 tổ hợp đều",
            "trên toàn bộ phân bố lý thuyết",
        ),
        (
            "tính đầy đủ trên toàn bộ 9^8",
            "trên toàn bộ phân bố lý thuyết",
        ),
        (
            "tính đầy đủ trên toàn bộ 43.046.721 điểm",
            "trên toàn bộ phân bố lý thuyết điểm",
        ),
        (
            "trên tích chập chính xác toàn bộ 9^8 = 43.046.721",
            "trên toàn bộ phân bố lý thuyết",
        ),
    ):
        cleaned = sanitize_than_so_text(legacy)
        assert cleaned == expected, (legacy, cleaned, expected)
    for intact in (
        "tính đầy đủ trên toàn bộ báo cáo",
        "tích chập chính xác toàn bộ dữ liệu",
        "tính đầy đủ trên toàn bộ tổ hợp đều đặn",
        "tính đầy đủ trên toàn bộ phân bố lý thuyết",
        "tổ hợp đều đặn",
    ):
        assert sanitize_than_so_text(intact) == intact, intact

    r_cast = client.post(
        "/api/than-so/cast",
        json={"name": "Nguyen Van An", "birth_date": "1988-06-05", "current_name": "An Nguyen", "include_dong_phuong": True},
    )
    assert r_cast.status_code == 200
    _scan_values(r_cast.json(), "cast", hits)

    for b_pair in (("1990-05-15", "1992-03-03"), ("1988-06-05", "1990-05-15")):
        r_compat = client.post(
            "/api/than-so/compatibility",
            json={
                "name_a": "Nguyen Van An",
                "birth_date_a": b_pair[0],
                "name_b": "Tran Thi Binh",
                "birth_date_b": b_pair[1],
                "relationship_type": "partner",
            },
        )
        assert r_compat.status_code == 200
        assert r_compat.json().get("relationship_type") == "đối tác"
        _scan_values(r_compat.json(), f"compat_{b_pair[0]}", hits)

    r_rel_bad = client.post(
        "/api/than-so/compatibility",
        json={
            "name_a": "Nguyen Van An",
            "birth_date_a": "1988-06-05",
            "name_b": "Tran Thi Binh",
            "birth_date_b": "1990-05-15",
            "relationship_type": "decoz_test",
        },
    )
    assert r_rel_bad.status_code == 200
    assert "decoz" not in r_rel_bad.json().get("relationship_type", "").lower()

    ch_html = chart_to_html(cast_than_so(name="Nguyen Van An", birth_date="1990-05-15", target_year=2027))
    cp_html = compatibility_to_html(
        analyze_compatibility(
            name_a="Nguyen Van An",
            birth_date_a="1988-06-05",
            name_b="Tran Thi Binh",
            birth_date_b="1990-05-15",
            relationship_type="partner",
        )
    )
    cp_html_36 = compatibility_to_html(
        analyze_compatibility(
            name_a="A",
            birth_date_a="1990-01-02",
            name_b="B",
            birth_date_b="1990-01-05",
            relationship_type="partner",
        )
    )
    assert "loại: đối tác" in cp_html and "loại: partner" not in cp_html
    assert "Expression" not in ch_html
    for label, html_txt in (("chart_html", ch_html), ("compat_html", cp_html), ("compat_html_36", cp_html_36)):
        m = bad_re.search(html_txt)
        if m:
            hits.append(f"{label}:{m.group(0)}")

    # Quét toàn bộ ma trận tương hợp 1..9 × 1..9 và file master qua bộ lọc công khai
    for rel in (
        "data/than_so/master/compatibility_matrix.json",
        "data/than_so/master/cheiro_birth_numbers.json",
        "data/than_so/master/cycles.json",
        "data/than_so/master/karmic_debt.json",
        "data/than_so/master/letter_maps.json",
        "data/than_so/master/interpretation_principles.json",
        "data/than_so/master/balliett_tone_color.json",
        "data/than_so/master/chaldean_compound_numbers.json",
        "data/than_so/master/core_numbers.json",
        "data/than_so/master/cross_bind_dong_phuong.json",
        "data/than_so/master/number_meanings.json",
        "data/than_so/master/pythagorean_spec.json",
    ):
        raw = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        _scan_values(sanitize_than_so_obj(raw), rel, hits)

    assert hits == [], "\n".join(hits[:20])

    # Chống hồi quy ReDoS bậc hai O(n^2) trên đầu vào 40.000 ký tự
    import time

    for payload in (" " * 40000 + "a", " " * 40000 + "(~L12)", " " * 40000 + "(~L"):
        t0 = time.perf_counter()
        sanitize_than_so_text(payload)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        assert elapsed_ms < 100.0, f"sanitize_than_so_text chậm {elapsed_ms:.1f}ms trên 40k ký tự"
    assert sanitize_than_so_text("Xem sách (~L5372).") == "Xem sách."
