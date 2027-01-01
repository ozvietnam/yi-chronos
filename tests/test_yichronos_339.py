"""Kiểm thử hồi quy YICHRONOS-339: sạch mã nội bộ trên 286 chuyên khảo SVG/JSON & sách phục chế."""
from __future__ import annotations

import re

from fastapi.testclient import TestClient

from api.main import app
from api.wiki_strata12 import (
    _SKIP_CLEAN_KEYS,
    _clean_public_obj,
    clean_public_source_origin,
)
from engine.yi_library.restored_books import get_book_content, list_books
from engine.yi_wiki.strata12_packs import get_merged_monographs, get_monograph_detail

_CLIENT = TestClient(app, raise_server_exceptions=False)

_MONOGRAPH_INTERNAL_RE = re.compile(
    r"\b(?:"
    r"DONG_DANG|SINH_TA|KHAC_TA|TA_SINH|TA_KHAC|"
    r"TB_168|TC_168|YEAR_10|"
    r"metaphor_not_pr|tu_hoa_phai|tabular_verses|book_corpus_id|seq_no|"
    r"dong_nhat_vi_tri_voi_tong_luong|mat_mach_nut_goc|"
    r"life_path|lay_cung|cm_xung|t_now|ha_lac|hoang_cuc"
    r")\b|github\.com/ozvietnam/yi-chronos",
)

_RESTORED_LEXICON_BAD_RE = re.compile(
    r"github\.com/ozvietnam/yi-chronos|urn:yi:doc_gg:|\.jsonl?\b|homonym-w0[1-9]|"
    r"\b(?:ADR-\d+|W-STRATA|W0[1-9]|lay_cung|cm_xung|bat-tu-luc-hop)\b",
    re.IGNORECASE,
)
_RESTORED_ID_KEYS = frozenset({"id", "pairId", "lexiconId"})
_RESTORED_FORBIDDEN_KEYS = frozenset({"sourceFile", "pinStatus", "w01SourceId"})


def _walk_restored_hits(obj: object, path: str, out: list[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in _RESTORED_FORBIDDEN_KEYS:
                out.append(f"{path}.{k}:FORBIDDEN_KEY")
                continue
            if k in _RESTORED_ID_KEYS:
                continue
            _walk_restored_hits(v, f"{path}.{k}", out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _walk_restored_hits(v, f"{path}[{i}]", out)
    elif isinstance(obj, str):
        m = _RESTORED_LEXICON_BAD_RE.search(obj)
        if m:
            out.append(f"{path}:{m.group(0)} ({obj[max(0, m.start() - 20):m.end() + 20]})")


def _walk_monograph_hits(obj: object, path: str, out: list[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("primary_source_url", "source_url") and isinstance(v, str):
                if "github.com/ozvietnam/yi-chronos" in v.lower():
                    out.append(f"{path}.{k}={v}")
                continue
            if k == "rendered_svg" and isinstance(v, str):
                m = _MONOGRAPH_INTERNAL_RE.search(v)
                if m:
                    out.append(f"{path}.{k}:{m.group(0)}")
                continue
            if k in _SKIP_CLEAN_KEYS:
                continue
            _walk_monograph_hits(v, f"{path}.{k}", out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _walk_monograph_hits(v, f"{path}[{i}]", out)
    elif isinstance(obj, str):
        m = _MONOGRAPH_INTERNAL_RE.search(obj)
        if m:
            out.append(f"{path}:{m.group(0)}")


def test_all_monographs_clean_svg_text_and_repo_urls() -> None:
    monos = get_merged_monographs()
    assert len(monos) >= 286
    hits: list[str] = []
    for m in monos:
        slug = m["slug"]
        cleaned = _clean_public_obj(get_monograph_detail(slug))
        _walk_monograph_hits(cleaned, slug, hits)
    assert hits == [], f"Phát hiện mã nội bộ sót trong chuyên khảo: {hits[:15]}"


def test_monograph_http_boundary_hides_internal_repo_url_and_svg_tokens() -> None:
    for slug in (
        "tu-vi-tet-ban-do-do-sang-ba-sach",
        "tu-vi-tet-dang-son-metaphor-not-proof",
        "tu-vi-tet-tu-hoa-luu-nien-bon-cung",
        "bat-tu-dai-van-tram-dung-chan",
        "dong-y-to-van-khang-tac-hai-thua-nai-che",
    ):
        r = _CLIENT.get(f"/api/wiki-12-tang/monographs/{slug}")
        assert r.status_code == 200, f"{slug} -> {r.status_code}"
        data = r.json()
        assert "github.com/ozvietnam/yi-chronos" not in data.get("primary_source_url", "")
        hits: list[str] = []
        _walk_monograph_hits(data, slug, hits)
        assert hits == [], f"{slug} hits={hits}"


def test_clean_public_source_origin_cases() -> None:
    assert clean_public_source_origin("西式手相學・Cheiro (1894/1900)") == "西式手相學・Cheiro (1894/1900)"
    assert clean_public_source_origin("tuvidauso-zh/trang.jsonl (紫微斗數全書)") == "紫微斗數全書"
    assert clean_public_source_origin("mai_hoa/cau_sach.json (梅花易數)") == "梅花易數"
    assert clean_public_source_origin("van_trich_thien_tuy.json (滴天髓闡微, Wikisource)") == "滴天髓闡微, Wikisource"
    assert clean_public_source_origin("trich-thien-tuy-binh-chu (trang.jsonl)") == "Trích Thiên Tủy Bình Chú"
    assert clean_public_source_origin("trich-thien-tuy-binh-chu") == "Trích Thiên Tủy Bình Chú"
    assert clean_public_source_origin("https://example.com/path/file.jsonl") == "https://example.com/path/file.jsonl"


def test_monograph_role_labels_match_vue_contract() -> None:
    r = _CLIENT.get("/api/wiki-12-tang/monographs/bat-tu-dai-van-tram-dung-chan")
    assert r.status_code == 200
    roles = [n.get("role") for n in r.json().get("image_schema", {}).get("nodes", [])]
    assert "Đồng dạng" in roles and "DONG_DANG" not in roles and "đồng dạng" not in roles
    for m in get_merged_monographs():
        cleaned = _clean_public_obj(get_monograph_detail(m["slug"]))
        for n in cleaned.get("image_schema", {}).get("nodes", []):
            role = n.get("role")
            if isinstance(role, str):
                assert role not in {"DONG_DANG", "SINH_TA", "KHAC_TA", "TA_SINH", "TA_KHAC"}
                assert not re.fullmatch(r"ADR-\d+", role, re.IGNORECASE)
                assert role not in {"đồng dạng", "sinh ta", "khắc ta", "ta sinh", "ta khắc"}


def test_restored_book_content_http_clean_and_engine_unchanged() -> None:
    sample_slugs = [
        "bat-tu-trich-thien-tuy-nguyen-ban-pd",
        "tu-vi-dau-so-toan-thu-viet",
        "tu-vi-thuc-chung-tong-hop",
        "mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd",
        "thiet-ban-ky-mon-thuc-chung-tong-hop",
        "tinh-duyen-lien-mon-thuc-chung-tong-hop",
        "bat-tu-ngoc-chieu-dinh-chan-kinh-pd",
        "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
    ]
    # Engine layer vẫn giữ metadata gốc để không vỡ kiểm định kho dữ liệu
    raw = get_book_content("bat-tu-trich-thien-tuy-nguyen-ban-pd", public_only=True)
    assert any("sourceFile" in t and "pinStatus" in t for t in raw["lexicon_4cot"])

    for slug in sample_slugs:
        r = _CLIENT.get(f"/api/library/restored-books/{slug}/content")
        assert r.status_code == 200, f"{slug} -> {r.status_code}"
        body = r.json()
        lex = body.get("lexicon_4cot") or []
        for t in lex:
            assert "sourceFile" not in t, slug
            assert "pinStatus" not in t, slug
            assert "w01SourceId" not in t, slug
            hc = t.get("hanCo") or {}
            assert "pinStatus" not in hc, slug
            pu = hc.get("primarySourceUrl") or ""
            assert "github.com/ozvietnam/yi-chronos" not in pu.lower(), f"{slug}: {pu}"
            assert not pu.lower().endswith(".md"), f"{slug}: {pu}"
        hits: list[str] = []
        _walk_restored_hits({"lexicon_4cot": lex, "homonym_warnings": body.get("homonym_warnings") or []}, slug, hits)
        assert hits == [], f"{slug}: leaked {hits[:10]}"

    # Đảm bảo toàn bộ sách công khai đều không vỡ khi gọi qua hàm lọc biên HTTP
    from api.main import _clean_public_restored_book_content

    public_books = list_books(public_only=True)
    assert len(public_books) >= 140
    for b in public_books:
        bid = b.get("id") or b.get("book_id")
        cleaned = _clean_public_restored_book_content(get_book_content(bid, public_only=True))
        lex = cleaned.get("lexicon_4cot") or []
        hits = []
        _walk_restored_hits({"lexicon_4cot": lex, "homonym_warnings": cleaned.get("homonym_warnings") or []}, bid, hits)
        assert hits == [], f"{bid}: leaked {hits[:10]}"
        for t in lex:
            assert not ({"sourceFile", "pinStatus", "w01SourceId"} & set(t.keys())), bid
            hc = t.get("hanCo") or {}
            assert "pinStatus" not in hc, bid
            su = hc.get("sourceUrn") or ""
            assert not su.startswith(("urn:yi:doc_gg:", "urn:yi:repo:")), f"{bid}: {su}"
            assert not re.search(r"\.(?:md|py|jsonl?)\b", su, re.I), f"{bid}: {su}"
            pu = hc.get("primarySourceUrl") or ""
            assert not pu.lower().endswith(".md") and "github.com/ozvietnam/yi-chronos" not in pu.lower(), bid


def test_yichronos_339_p2_leftovers_closed() -> None:
    from api.main import _clean_public_restored_book_content

    cleaned_book = _clean_public_restored_book_content({
        "lexicon_4cot": [{
            "hanCo": {"sourceUrn": "urn:yi:repo:engine/tu_vi/an_sao.py:L1-L40", "sourceOrigin": "ok"},
        }],
        "homonym_warnings": [{
            "currentSchool": {"sourceUrn": "docs/AGENTS.md:L1-L5"},
            "otherSchool": {"sourceUrn": "urn:yi:repo:phai-tu-vi-dang-son.md"},
        }],
    })
    assert "sourceUrn" not in cleaned_book["lexicon_4cot"][0]["hanCo"]
    assert "sourceUrn" not in cleaned_book["homonym_warnings"][0]["currentSchool"]
    assert "sourceUrn" not in cleaned_book["homonym_warnings"][0]["otherSchool"]

    def _check_vi_fields(obj: object, banned_tok: str) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, str) and (k.endswith("_vi") or k == "label_vi"):
                    assert banned_tok not in v, f"{k} still contains {banned_tok}: {v}"
                else:
                    _check_vi_fields(v, banned_tok)
        elif isinstance(obj, list):
            for item in obj:
                _check_vi_fields(item, banned_tok)

    for slug, banned in (
        ("tu-vi-tet-ban-do-do-sang-ba-sach", "da_doi_chieu_3_ban"),
        ("ky-mon-bat-mon-tam-cat-tu-kinh", "cach_cuc_count"),
    ):
        r = _CLIENT.get(f"/api/wiki-12-tang/monographs/{slug}")
        assert r.status_code == 200, slug
        _check_vi_fields(r.json(), banned)


def test_wiki_when_ast_preserved_and_internal_source_urn_normalized() -> None:
    from api.wiki_strata12 import (
        _clean_public_lexicon_item,
        _clean_public_obj,
        is_internal_source_urn,
    )

    assert is_internal_source_urn("  URN:YI:REPO:docs/a.md  ")
    assert is_internal_source_urn("urn:yi:doc_gg:123")
    assert is_internal_source_urn("data/rules.JSONL")
    assert not is_internal_source_urn("urn:cts:yi:classic.001")
    assert not is_internal_source_urn(None)

    lex_internal = _clean_public_lexicon_item({"source_urn": "  URN:YI:REPO:engine/a.py ", "waves": [1]})
    assert "source_urn" not in lex_internal
    assert "waves" not in lex_internal
    lex_cts = _clean_public_lexicon_item({"source_urn": "urn:cts:yi:classic.001"})
    assert lex_cts["source_urn"] == "urn:cts:yi:classic.001"

    cleaned_ast = _clean_public_obj({
        "when_ast": {"args": [{"field": "cach_cuc_count"}]},
        "label_vi": "Số cach_cuc_count",
    })
    assert cleaned_ast["when_ast"]["args"][0]["field"] == "cach_cuc_count"
    assert "cach_cuc_count" not in cleaned_ast["label_vi"]

    r = _CLIENT.get("/api/wiki-12-tang/monographs/ky-mon-bat-mon-tam-cat-tu-kinh")
    assert r.status_code == 200
    cards = r.json().get("rule_cards") or []
    assert any(
        "cach_cuc_count" in str(c.get("when_ast") or "")
        for c in cards
        if isinstance(c, dict)
    )


def test_wiki_monographs_strip_internal_source_and_cts_urn() -> None:
    ov = _CLIENT.get("/api/wiki-12-tang/overview")
    assert ov.status_code == 200
    monos = ov.json().get("monographs") or []
    assert len(monos) >= 280
    for m in monos:
        slug = m.get("slug")
        if not slug:
            continue
        r = _CLIENT.get(f"/api/wiki-12-tang/monographs/{slug}")
        assert r.status_code == 200, slug
        assert "urn:yi:repo:" not in r.text, slug
        assert "urn:yi:doc_gg:" not in r.text, slug
