# -*- coding: utf-8 -*-
"""Kiểm thử Mốc 6A/6B + Mốc 7 Pre-Flight (`ADR-0002`, Tìm Hán tự, lô Thiết Bản GPU, Phễu 0-PII).

Cô lập 100% bằng `tmp_path` + `monkeypatch`, `0` `pytest.skip`.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

import api.buoc_di as api_buoc_di
import api.wiki_strata12 as api_wiki
from engine.yi_wiki import adr0002_polyphonic, cjk_search, funnel_report
from scripts import export_thiet_ban_gpu_batch as tb_export


def _make_sample_wiki_db(db_path: Path) -> Path:
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE passages (
            passage_id INTEGER PRIMARY KEY,
            corpus_id TEXT,
            page_start INTEGER,
            raw_text TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE tabular_verses (
            verse_id INTEGER PRIMARY KEY,
            book_corpus_id TEXT,
            seq_no INTEGER,
            volume TEXT,
            page_pdf INTEGER,
            zh TEXT,
            vi TEXT,
            age_marks_raw TEXT,
            seq_confidence TEXT
        )
        """
    )
    conn.executemany(
        "INSERT INTO passages (corpus_id, page_start, raw_text) VALUES (?, ?, ?)",
        [
            ("trich-thien-tuy", 12, "用神者，八字之樞紐也。"),
            ("campbell-your-days-are-numbered", 1, "用神 Campbell blocked quote"),
        ],
    )
    conn.executemany(
        """
        INSERT INTO tabular_verses (
            book_corpus_id, seq_no, volume, page_pdf, zh, vi, age_marks_raw, seq_confidence
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            ("thiet-ban-than-so", 1001, "子集", 3, "乾坤定矣，用神乃明。", "Càn Khôn đã định.", "15，25，35", "vi-tri-2"),
            ("thiet-ban-than-so", 1002, "子集", 4, "歲逢寅卯，用神得地。", "", "40, 20", "vi-tri-1"),
            ("thiet-ban-than-so", 1003, "子集", 5, "春木向榮，宜順不宜逆。", "   ", "999", "vi-tri-2"),
            ("thiet-ban-than-so", 1004, "子集", 6, "Campbell 1931 leaked", "", "20", "vi-tri-2"),
            ("thiet-ban-than-so", 1005, "子集", 7, "松風入夢，清音遠聞。", "", "", "di-ban"),
        ],
    )
    conn.commit()
    conn.close()
    return db_path


def test_adr0002_classify_base_rate_bands():
    assert adr0002_polyphonic.classify_base_rate(None)["band"] == "chua_do"
    assert adr0002_polyphonic.classify_base_rate(3.5)["band"] == "hiem"
    assert adr0002_polyphonic.classify_base_rate(22.0)["band"] == "thuong_gap"
    assert adr0002_polyphonic.classify_base_rate(58.4)["band"] == "pho_bien_nen"
    assert adr0002_polyphonic.classify_base_rate(150)["base_rate_pct"] == 100.0


def test_adr0002_polyphonic_extracts_public_domain_voices():
    res = adr0002_polyphonic.list_polyphonic_topics(limit=150)
    assert res["policy"] == "ADR-0002"
    assert res["total"] > 0
    assert res["total_divergent"] > 50
    first = res["items"][0]
    assert "base_rate" in first
    assert "da_thanh_truong_phai" in first
    assert isinstance(first["da_thanh_truong_phai"], list)
    authors = [v["author_vi"] for it in res["items"] for v in it["da_thanh_truong_phai"]]
    assert any(a and a != "Cổ thư khuyết danh" for a in authors)
    assert "campbell" not in json.dumps(res, ensure_ascii=False).lower()


def test_export_thiet_ban_audit_accepts_fullwidth_comma():
    assert tb_export.audit_age_marks("51，52")["status"] == "ok"
    assert tb_export.audit_age_marks("17，18、20")["status"] == "ok"


def test_adr0002_tan_bien_benh_nang_guard_uses_real_file():
    guard = adr0002_polyphonic.get_tan_bien_benh_nang_guard()
    assert guard["policy"] == "ADR-0002"
    assert guard["total_rules"] >= 700
    assert guard["benh_nang_count"] == 103
    assert guard["default_display_mode"] == "collapsed_with_base_rate"
    assert guard["force_probabilistic_framing"] is True
    assert guard["hide_raw_absolutist_headline"] is True
    assert len(guard["guarded_rule_ids"]) == guard["benh_nang_count"]


def test_adr0002_tan_bien_guard_missing_file_is_safe(tmp_path: Path):
    guard = adr0002_polyphonic.get_tan_bien_benh_nang_guard(tmp_path / "missing.json")
    assert guard["benh_nang_count"] == 0
    assert guard["default_display_mode"] == "collapsed_with_base_rate"
    assert guard["force_probabilistic_framing"] is True


def test_cjk_search_unified_with_sqlite_and_campbell_block(tmp_path: Path):
    db = _make_sample_wiki_db(tmp_path / "wiki.sqlite3")
    # Mặc định fail-closed: không mở passages/tabular_verses khi không truyền include_private_passages=True.
    res_pub = cjk_search.search_cjk_unified("用神", limit=10, db_path=db)
    assert res_pub["sources_available"] == {
        "lexicon_4col": True,
        "passages": False,
        "tabular_verses": False,
    }
    assert res_pub["counts"]["passages"] == 0
    assert res_pub["counts"]["tabular_verses"] == 0

    res = cjk_search.search_cjk_unified("用神", limit=10, db_path=db, include_private_passages=True)
    assert res["is_cjk"] is True
    assert res["sources_available"] == {
        "lexicon_4col": True,
        "passages": True,
        "tabular_verses": True,
    }
    assert res["counts"]["passages"] == 1
    assert res["counts"]["tabular_verses"] == 2
    dumped = json.dumps(res, ensure_ascii=False).lower()
    assert "campbell" not in dumped
    assert "your-days-are-numbered" not in dumped


def test_cjk_search_blocks_campbell_in_real_lexicon_fields(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(
        cjk_search,
        "search_lexicon_4col",
        lambda **_kw: {
            "items": [
                {"han_co": "數", "viet_han_viet": "Số", "viet_giai_nghia": "Hợp lệ PD"},
                {"han_co": "占", "viet_giai_nghia": "Trích Campbell 1931"},
                {"han_co": "命", "false_friend_vi": "your-days-are-numbered"},
                {"han_co": "卜", "source_origin": "campbell-archive"},
            ]
        },
    )
    res = cjk_search.search_cjk_unified("數", limit=10, db_path=tmp_path / "missing.sqlite3")
    assert [x["han_co"] for x in res["lexicon_items"]] == ["數"]


def test_cjk_search_graceful_without_db_and_sql_injection_safe(tmp_path: Path):
    missing_db = tmp_path / "nonexistent.sqlite3"
    res = cjk_search.search_cjk_unified("用神", limit=5, db_path=missing_db, include_private_passages=True)
    assert res["sources_available"]["lexicon_4col"] is True
    assert res["sources_available"]["passages"] is False
    assert res["sources_available"]["tabular_verses"] is False
    assert res["counts"]["passages"] == 0
    assert res["counts"]["tabular_verses"] == 0

    db = _make_sample_wiki_db(tmp_path / "wiki2.sqlite3")
    inj = cjk_search.search_cjk_unified("' OR 1=1 --", limit=5, db_path=db, include_private_passages=True)
    assert inj["counts"]["passages"] == 0
    assert inj["counts"]["tabular_verses"] == 0


def test_cjk_search_cleans_iron_rule_and_paradigm_in_passages(tmp_path: Path):
    import sqlite3

    db = tmp_path / "dirty.sqlite3"
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE passages (passage_id INTEGER PRIMARY KEY, corpus_id TEXT, page_start INTEGER, raw_text TEXT)"
    )
    conn.execute(
        "INSERT INTO passages VALUES (1, 'kinh-dich-tron-bo-ngo-tat-to', 4, ?)",
        (
            'Quẻ Mông. **Quẻ tâm pháp gốc của Master-Apprentice paradigm**. '
            'Gốc của Iron Rule #4 quy tắc TÂM. "Mông" = mờ tối.',
        ),
    )
    conn.execute(
        "INSERT INTO passages VALUES (2, 'kinh-dich-tron-bo-ngo-tat-to', 60, ?)",
        ("Mọi sự phải có đốt — Trình Di paradigm",),
    )
    conn.execute(
        "INSERT INTO passages VALUES (3, 'kinh-dich-tron-bo-ngo-tat-to', 99, ?)",
        ("Iron Rule #4 only.",),
    )
    conn.commit()
    conn.close()

    res = cjk_search.search_cjk_unified("Mông", limit=10, db_path=db, include_private_passages=True)
    assert res["counts"]["passages"] == 1
    p = res["passages"][0]
    assert "Iron Rule" not in p["excerpt_zh"]
    assert "paradigm" not in p["excerpt_zh"].lower()
    assert "Master-Apprentice" not in p["excerpt_zh"]
    assert "Quẻ Mông." in p["excerpt_zh"]

    res2 = cjk_search.search_cjk_unified("paradigm", limit=10, db_path=db, include_private_passages=True)
    assert res2["counts"]["passages"] == 2
    assert all("paradigm" not in row["excerpt_zh"].lower() for row in res2["passages"])
    assert any("— Trình Di" in row["excerpt_zh"] for row in res2["passages"])

    res3 = cjk_search.search_cjk_unified("Iron Rule", limit=10, db_path=db, include_private_passages=True)
    assert res3["counts"]["passages"] == 1
    assert "Iron Rule" not in res3["passages"][0]["excerpt_zh"]


def test_export_thiet_ban_gpu_batch_and_age_audit(tmp_path: Path):
    db = _make_sample_wiki_db(tmp_path / "tb.sqlite3")
    out_jsonl = tmp_path / "batch.jsonl"
    rep_json = tmp_path / "report.json"

    rep = tb_export.export_batch(db, out_jsonl=out_jsonl, report_json=rep_json)
    assert rep["policy"] == "0-PII"
    assert rep["total_rows"] == 5
    assert rep["translated_rows"] == 1
    # 1002 (""), 1003 ("   "), 1005 (""); 1004 bị chặn Campbell
    assert rep["exported_untranslated_rows"] == 3
    assert rep["age_check_counts"]["anomaly"] == 2
    assert rep["age_check_counts"]["empty"] == 1
    assert rep["age_issue_counts"]["thu_tu_tuoi_khong_tang"] == 1
    assert rep["age_issue_counts"]["tuoi_ngoai_dai_1_120"] == 1

    lines = [json.loads(line) for line in out_jsonl.read_text(encoding="utf-8").splitlines()]
    assert [r["seq_no"] for r in lines] == [1002, 1003, 1005]
    assert all(r["policy"] == "0-PII" for r in lines)
    assert rep_json.is_file()


def test_funnel_report_computes_drop_off_and_zero_pii():
    summary = {
        "tu_ngay": "2026-12-01",
        "buoc": [
            {"ma": "mo_trang", "ten": "Mở trang", "luot": 100, "dien_thoai": 60},
            {"ma": "xem_la_so", "ten": "Nhập ngày sinh, bấm xem", "luot": 70, "dien_thoai": 40},
            {"ma": "thay_la_so", "ten": "Lá số hiện ra", "luot": 65, "dien_thoai": 38},
            {"ma": "mo_dang_ky", "ten": "Mở ô đăng ký", "luot": 25, "dien_thoai": 15},
            {"ma": "dang_ky", "ten": "Tạo xong tài khoản", "luot": 15, "dien_thoai": 9},
            {"ma": "mo_doc_thu", "ten": "Mở đọc thử Phần 1", "luot": 12, "dien_thoai": 7},
            {"ma": "mo_van_nam", "ten": "Bấm mở Vận năm nay (19 xu)", "luot": 6, "dien_thoai": 3},
            {"ma": "nhan_van_nam", "ten": "Nhận bài Vận năm nay", "luot": 5, "dien_thoai": 2},
            {"ma": "mo_bai_xu", "ten": "Mở trang bài trả xu", "luot": 4, "dien_thoai": 2},
            {"ma": "mo_nap_qr", "ten": "Mở hộp quét QR nạp xu", "luot": 3, "dien_thoai": 1},
            {"ma": "nap_thanh_cong", "ten": "Nạp xu thành công", "luot": 2, "dien_thoai": 1},
            {"ma": "nhan_bai_xu", "ten": "Nhận bài trả xu", "luot": 2, "dien_thoai": 1},
            {"ma": "tai_pdf_99", "ten": "Tải PDF Sổ tay 99 xu", "luot": 1, "dien_thoai": 1},
        ],
        "nguon": [{"nguon": "direct", "luot": 80, "thay_la_so": 50}],
        "gop_y": [{"ngay": "2026-12-20", "danh_gia": "de_hieu", "loi": "dễ đọc", "o_dau": "trang-chu"}],
    }
    rep = funnel_report.build_funnel_report_from_summary(summary)
    assert rep["policy"] == "0-PII"
    assert rep["tong_luot_mo_trang"] == 100
    assert len(rep["stages"]) == 13
    assert rep["diem_roi_lon_nhat"]["from_ma"] == "thay_la_so"
    assert rep["diem_roi_lon_nhat"]["to_ma"] == "mo_dang_ky"
    assert rep["diem_roi_lon_nhat"]["roi_so_luot"] == 40
    assert "email" not in json.dumps(rep, ensure_ascii=False).lower()


def test_api_routes_m6_and_m7_preflight(tmp_path: Path, monkeypatch):
    db = _make_sample_wiki_db(tmp_path / "api_wiki.sqlite3")
    monkeypatch.setattr(cjk_search, "DEFAULT_WIKI_DB_PATH", db)
    monkeypatch.setattr(api_buoc_di, "require_owner", lambda req: {"role": "owner"})
    monkeypatch.setattr(
        funnel_report.buoc_di,
        "tong_ket",
        lambda so_ngay=30: {
            "tu_ngay": "2026-12-01",
            "buoc": [{"ma": "mo_trang", "ten": "Mở trang", "luot": 10, "dien_thoai": 5}],
            "nguon": [],
            "gop_y": [],
        },
    )

    app = FastAPI()
    app.include_router(api_wiki.router)
    app.include_router(api_buoc_di.router)
    client = TestClient(app)

    r_poly = client.get("/api/wiki-12-tang/adr0002/polyphonic?limit=5")
    assert r_poly.status_code == 200
    assert r_poly.json()["policy"] == "ADR-0002"
    for _it in r_poly.json()["items"]:
        for _dt in _it.get("da_thanh_truong_phai") or ():
            _sv = str(_dt.get("statement_vi") or "")
            assert "PUBLIC-DOMAIN" not in _sv and "primary_source_url" not in _sv, _sv
    first_slug = r_poly.json()["items"][0]["slug"]

    r_mono = client.get(f"/api/wiki-12-tang/monographs/{first_slug}")
    assert r_mono.status_code == 200
    assert "adr0002_context" in r_mono.json()
    mono_body = r_mono.json()
    assert all("replaces_legacy_atom_ids" not in c for c in (mono_body.get("rule_cards") or ()))
    _svg = str(mono_body.get("rendered_svg") or "")
    for _bad in ("0-LLM SVG", "PHASE_WAVE_12", "PUBLIC-DOMAIN", "ADR-0002", "rule-"):
        assert _bad not in _svg, (_bad, _svg)

    r_dg = client.get(f"/api/wiki-12-tang/monographs/{first_slug}/debate-graph")
    assert r_dg.status_code == 200
    _dg_boundary = str(r_dg.json().get("epistemic_stop_boundary_vi") or "")
    assert "ADR-" not in _dg_boundary and "PUBLIC-DOMAIN" not in _dg_boundary, _dg_boundary

    r_guard = client.get("/api/wiki-12-tang/adr0002/tan-bien-guard")
    assert r_guard.status_code == 200
    assert r_guard.json()["benh_nang_count"] == 103

    import re as _re
    import time as _time

    from api.wiki_strata12 import _clean_public_overview_text, _clean_public_svg

    r_ov = client.get("/api/wiki-12-tang/overview")
    assert r_ov.status_code == 200
    for mono in r_ov.json().get("monographs", []):
        tv = str(mono.get("title_vi") or "")
        sv = str(mono.get("summary_vi") or "")
        for _bad in ("``", "PUBLIC-DOMAIN", "NGUYEN_VAN", "DUNG_SINH_THE", "TT_161", "TT_162"):
            assert _bad not in tv and _bad not in sv, (mono.get("slug"), _bad, tv, sv)
        assert not _re.search(r"(?<![.\d])\.\.(?![.\d])", sv), (mono.get("slug"), sv)

    assert _clean_public_overview_text("Quy tắc (ADR-0002) mới (PR #12) .") == "Quy tắc mới."
    assert _clean_public_overview_text("Thử. (Kế thừa nguyên văn abc).") == "Thử."
    assert _clean_public_overview_text("Dải 1..8 và dấu...") == "Dải 1..8 và dấu..."
    assert _clean_public_overview_text("W02 · rule-cd-01 · PUBLIC-DOMAIN") == "đợt biên soạn · tư liệu công cộng"
    assert _clean_public_overview_text("bản TT_161 ghi nhận") == "bản 161 ô rõ ghi nhận"
    assert _clean_public_overview_text("bản TT_162 ghi nhận") == "bản 162 ô ghi nhận"
    assert (
        _clean_public_overview_text("Ngoại lệ W06 (dy-w06-rule-01) neo đúng UTF-16 [2510, 2520].")
        == "Ngoại lệ đợt biên soạn neo đúng UTF-16 [2510, 2520]."
    )
    assert _clean_public_overview_text("Nguyên văn W05 dy-rule-06.") == "Nguyên văn đợt biên soạn."
    assert (
        _clean_public_overview_text("Nguyên văn NGUYEN_VAN từ gói W06 (ORD-2026-12-28-YI-CORPUS-W06-TNOW, neo UTF-16).")
        == "Nguyên văn từ gói đợt biên soạn (neo UTF-16)."
    )
    assert "Sơ đồ nhịp 12 pha · dựng tự động" in _clean_public_svg("<svg><text>PHASE_WAVE_12 · 0-LLM SVG</text></svg>")
    assert "ADR-0002" not in _clean_public_svg('<svg aria-label="Đa thanh ADR-0002"><text>x</text></svg>')
    assert _clean_public_svg('<svg><text x="1" y="2"/><text x="3" y="4">hello</text></svg>') == (
        '<svg><text x="1" y="2"/><text x="3" y="4">hello</text></svg>'
    )
    r_hl = client.get("/api/wiki-12-tang/monographs/tu-vi-hoa-linh-tam-phai-da-thanh")
    assert r_hl.status_code == 200
    assert "ADR-0002" not in str(r_hl.json().get("rendered_svg") or "")
    for _payload in (" " * 40000 + "(Kế thừa nguyên văn abc", "a" + " " * 40000 + "b", "(Kế thừa nguyên văn " * 10000):
        # Dùng trần 0.5s (ReDoS bậc 2 trên 200k ký tự mất nhiều giây) để tránh nhiễu 0.1002s–0.1007s trên runner CI.
        _t0 = _time.perf_counter()
        _clean_public_overview_text(_payload)
        assert (_time.perf_counter() - _t0) < 0.5, f"ReDoS regression len={len(_payload)}"

    # Khách ẩn danh, user thường, hoặc lỗi xác thực đều fail-closed (0 passages / 0 tabular_verses).
    from unittest.mock import patch

    for auth_patch in (
        patch("api.auth.get_current_user", return_value=None),
        patch("api.auth.get_current_user", return_value={"user_id": 2, "role": "user"}),
        patch("api.auth.get_current_user", side_effect=RuntimeError("auth down")),
    ):
        with auth_patch:
            r_pub = client.get("/api/wiki-12-tang/cjk-search?q=用神&limit=5")
        assert r_pub.status_code == 200
        body = r_pub.json()
        assert body["passages"] == [] and body["tabular_verses"] == []
        assert body["counts"]["passages"] == 0 and body["counts"]["tabular_verses"] == 0
        assert body["sources_available"]["passages"] is False
        assert body["sources_available"]["tabular_verses"] is False
        assert r_pub.headers.get("cache-control") == "private, no-store"
        assert "Cookie" in (r_pub.headers.get("vary") or "")

    with patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}):
        r_cjk = client.get("/api/wiki-12-tang/cjk-search?q=用神&limit=5")
    assert r_cjk.status_code == 200
    assert r_cjk.json()["counts"]["passages"] == 1
    assert r_cjk.json()["counts"]["tabular_verses"] == 2
    assert r_cjk.headers.get("cache-control") == "private, no-store"
    assert "Cookie" in (r_cjk.headers.get("vary") or "")

    r_funnel = client.get("/api/admin/buoc/report?so_ngay=30")
    assert r_funnel.status_code == 200
    assert r_funnel.json()["policy"] == "0-PII"
    assert r_funnel.json()["tong_luot_mo_trang"] == 10


def test_admin_funnel_report_blocks_unauthenticated():
    app = FastAPI()
    app.include_router(api_buoc_di.router)
    client = TestClient(app)
    r = client.get("/api/admin/buoc/report?so_ngay=30")
    assert r.status_code in (401, 403)
