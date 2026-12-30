# -*- coding: utf-8 -*-
"""Kiểm thử Wave 1: Trọn 160 hư từ *Kinh Truyện Thích Từ*, 15 quyển / 540 bộ thủ *Thuyết Văn*,
kho cổ tịch PUBLIC-DOMAIN và công cụ đồng bộ thư viện `0đ`."""
from __future__ import annotations

import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library.restored_books import get_book_content, list_books
from engine.yi_wiki.char_etymology import YI_CLASSICAL_PARTICLE_AST_GRAMMAR
from engine.yi_wiki.classical_particles_160 import (
    extract_particles_160,
    list_particles_160,
    load_kinh_truyen_160_pack,
    lookup_particle_160,
    to_lexicon_4col_rows_160,
)
from engine.yi_wiki.shuowen_15vols import (
    get_shuowen_overview,
    lookup_shuowen_char,
    search_shuowen,
)
from engine.yi_wiki.strata12_research import extract_particles_safe
from scripts.sync_pd_corpora_library_0d import (
    collect_pd_restored_books,
    sync_pd_books_to_corpora,
)

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_PUA_HANGUL_TMPL_RE = re.compile(r"[\ue000-\uf8ff\uac00-\ud7af]|\{\{(?:PUA|\?|!)\|")
_CHATBOT_INTRO_RE = re.compile(r"Chào bạn|Dưới đây là bản dịch|tôi xin trân trọng", re.I)
_FORBIDDEN_DEV_TOKENS = ("t_now", "Iron Rule", "Zero-Storage", "PUBLIC-DOMAIN", "ADR-", "PII")


def test_kinh_truyen_160_complete_clean_and_backward_compatible():
    # Bảo toàn bất biến 36 hư từ AST lõi trong char_etymology.py
    assert len(YI_CLASSICAL_PARTICLE_AST_GRAMMAR) == 36

    pack = load_kinh_truyen_160_pack()
    assert pack["count"] == 160
    assert len(pack["particles"]) == 160

    vols = {p["volume"] for p in pack["particles"]}
    for idx_zh in ("卷一", "卷二", "卷三", "卷四", "卷五", "卷六", "卷七", "卷八", "卷九", "卷十"):
        assert idx_zh in vols, f"Thiếu {idx_zh} trong Kinh Truyện 160"

    for p in pack["particles"]:
        assert p["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert p["han_viet"] and not _CJK_RE.search(p["han_viet"]), p
        assert p["gloss_vi"] and not _CJK_RE.search(p["gloss_vi"]), p
        assert p["false_friend_vi"] and not _CJK_RE.search(p["false_friend_vi"]), p
        assert p["source_quote_zh"] and not _PUA_HANGUL_TMPL_RE.search(p["source_quote_zh"]), p
        assert p["tokens"]
        if p["order"] == 156:
            assert p["operator"] == "NEGATIVE_MODAL"

    assert not _CHATBOT_INTRO_RE.search(pack.get("prefaceVi") or "")
    assert not _PUA_HANGUL_TMPL_RE.search(pack.get("prefaceVi") or "")

    hit_yi = lookup_particle_160("以")
    assert hit_yi is not None and "以" in hit_yi["tokens"]
    assert lookup_particle_160("夫") is not None

    # Mặt nạ từ ghép không dương tính giả
    assert extract_particles_160("夫婦居宅第第一，使者特別自如，不如故人立即陳設。") == []
    domain_hits = extract_particles_160("用神臨空亡，世爻應爻伏神同觀。")
    assert all(h["token"] not in ("用", "亡") for h in domain_hits)
    real_hits = extract_particles_160("蓋聞聖人之治天下，乃以和氣致祥。")
    assert any(h["token"] == "蓋" for h in real_hits)
    assert any(h["token"] == "乃" for h in real_hits)

    # Tương thích qua strata12_research.extract_particles_safe — không tách chồng chéo span trong "是以" hay "空亡"
    merged = extract_particles_safe("雖逢空亡，惟得日辰衝起，則是以轉生。")
    merged_tokens = [(h["index"], h["token"]) for h in merged]
    assert (13, "以") not in merged_tokens and (14, "以") not in merged_tokens
    assert all(h["token"] != "亡" for h in merged)
    assert len(to_lexicon_4col_rows_160()) == 160


def test_shuowen_15_volumes_540_radicals_and_luc_thu_postface():
    ov = get_shuowen_overview()
    assert ov["volumes_total"] == 15
    assert ov["radicals_total"] == 540
    assert ov["entries_total"] >= 9800
    assert ov["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert ov["luc_thu_postface"].get("postface_zh")
    assert "指事" in "\n".join(ov["luc_thu_postface"]["postface_zh"])
    post_vi = ov["luc_thu_postface"].get("postface_vi") or ""
    assert post_vi and not _CHATBOT_INTRO_RE.search(post_vi)
    assert not _PUA_HANGUL_TMPL_RE.search(post_vi)
    assert "Phục Hy" in post_vi and "Đại Triện" in post_vi and "Dương Hùng" in post_vi

    from engine.yi_wiki.shuowen_15vols import DEFAULT_SHUOWEN_ENTRIES_GZ_PATH, _load_entries_cached, _load_volumes_cached, DEFAULT_SHUOWEN_VOLUMES_PATH
    vol_doc = _load_volumes_cached(str(DEFAULT_SHUOWEN_VOLUMES_PATH.resolve()))
    for r in vol_doc["radicals"]:
        for col in (r.get("han_viet") or "", r.get("nghia_viet") or "", r.get("head_shuowen_zh") or ""):
            assert not _PUA_HANGUL_TMPL_RE.search(col), r
        assert not _CJK_RE.search(r.get("han_viet") or ""), r
        assert not _CJK_RE.search(r.get("nghia_viet") or ""), r
    entries_all, _ = _load_entries_cached(str(DEFAULT_SHUOWEN_ENTRIES_GZ_PATH.resolve()))
    for e in entries_all:
        assert not _PUA_HANGUL_TMPL_RE.search(e.get("shuowen_zh") or ""), e["char"]

    hit_yi = lookup_shuowen_char("一")
    assert hit_yi is not None and "惟初太始" in hit_yi["primary"]["shuowen_zh"]
    hit_qi_orig = lookup_shuowen_char("气")
    assert hit_qi_orig is not None and hit_qi_orig["primary"]["radical"] == "气部"
    hit_qi_loan = lookup_shuowen_char("氣")
    assert hit_qi_loan is not None and hit_qi_loan["primary"]["radical"] == "米部"
    hit_cao = lookup_shuowen_char("艸")
    assert hit_cao is not None and hit_cao["primary"]["radical"] == "艸部"

    search_rad = search_shuowen(radical="艸部", limit=20)
    assert search_rad["entries_total"] >= 400
    search_vi = search_shuowen(q="một", limit=10)
    assert search_vi["radicals_total"] >= 1


def test_wiki_api_exposes_kinh_truyen_160_and_thuyet_van_540():
    client = TestClient(app)

    r_kt = client.get("/api/wiki-12-tang/kinh-truyen-160?limit=25")
    assert r_kt.status_code == 200
    kt_body = r_kt.json()
    assert kt_body["catalog_total"] == 160
    assert len(kt_body["items"]) == 25

    r_sw = client.get("/api/wiki-12-tang/thuyet-van-540?q=%E8%89%B8&limit=10")
    assert r_sw.status_code == 200
    sw_body = r_sw.json()
    assert sw_body["overview"]["volumes_total"] == 15
    assert sw_body["overview"]["radicals_total"] == 540
    assert sw_body["entries_total_catalog"] >= 9800

    r_lx = client.get("/api/wiki-12-tang/lexicon/search?q=giai+nghia&limit=10")
    assert r_lx.status_code == 200

    r_pdf = client.get("/api/library/restored-books/kinh-dich-thuyet-van-giai-tu-15-quyen-540-bo-thu/export-pdf")
    assert r_pdf.status_code == 200
    assert r_pdf.headers.get("content-type", "").startswith("application/pdf")
    assert r_pdf.content.startswith(b"%PDF")


def test_pd_classical_books_and_sync_tool_clean(monkeypatch, tmp_path: Path):
    pd_books = collect_pd_restored_books()
    assert len(pd_books) >= 18
    total_pd_pages = sum(b["pages"] for b in pd_books)
    assert total_pd_pages >= 450

    listed = {b["book_id"]: b for b in list_books()}
    expected_new_slugs = (
        "kinh-dich-thuyet-van-giai-tu-15-quyen-540-bo-thu",
        "kinh-dich-kinh-truyen-thich-tu-160-hu-tu",
        "bat-tu-uyen-hai-tu-binh-tuyen-tap-pd",
        "mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd",
        "luc-hao-tang-san-boc-dich-kinh-dien-pd",
        "ky-mon-dai-luc-nham-chi-nam-pd",
        "ky-mon-thai-at-kim-kinh-thuc-kinh-pd",
        "lich-hiep-ky-bien-phuong-thu-tinh-hoa-pd",
        "ha-lac-hoang-cuc-kinh-the-quan-vat-pd",
        "kinh-dich-hoang-de-noi-kinh-ngu-van-luc-khi-pd",
    )
    translated_book_slugs = set(expected_new_slugs[2:])
    client = TestClient(app)
    for slug in expected_new_slugs:
        assert slug in listed, f"Thiếu sách PD mới: {slug}"
        assert listed[slug]["public_domain"] is True
        assert listed[slug]["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert listed[slug]["is_reference_stub"] is False
        content_res = get_book_content(slug)
        assert content_res["status"] == "ok"
        md = content_res["content_md"]
        for bad in _FORBIDDEN_DEV_TOKENS:
            assert bad not in md, f"Sách {slug} rò token nội bộ: {bad}"
        assert not _CHATBOT_INTRO_RE.search(md), f"Sách {slug} sót câu dẫn LLM"
        assert not _PUA_HANGUL_TMPL_RE.search(md), f"Sách {slug} sót PUA/Hangul/Wiki template"
        if slug in translated_book_slugs:
            for ln in md.splitlines():
                s_ln = ln.strip()
                if not s_ln or s_ln.startswith(">") or s_ln.startswith("_"):
                    continue
                if s_ln.startswith("# "):
                    continue
                assert not _CJK_RE.search(s_ln), f"Sách {slug} sót chữ Hán trong đoạn Việt: {s_ln[:120]}"
    r_pdf = client.get("/api/library/restored-books/lich-hiep-ky-bien-phuong-thu-tinh-hoa-pd/export-pdf")
    assert r_pdf.status_code == 200 and r_pdf.content.startswith(b"%PDF")

    # Kiểm sync tool 0đ ghi vào DB SQLite cô lập trong tmp_path
    from engine.yi_lexicon import store

    tmp_db = tmp_path / "lex_test.sqlite3"
    monkeypatch.setattr(store, "_DB_PATH", tmp_db)
    store.bootstrap_db()
    # Chèn 1 sách copyrighted internal_only để chắc chắn tool KHÔNG đụng vào
    locked = store.add_corpus(
        name="Sach Noi Bo Bi Mat Test",
        school="common",
        tier="B",
        status="queued",
        pages_total=200,
    )
    res = sync_pd_books_to_corpora(dry_run=False)
    assert res["synced_count"] == len(pd_books)
    refetched = store.get_corpus(corpus_id=locked.corpus_id)
    assert refetched is not None and refetched.status == "queued" and refetched.pages_ingested == 0
