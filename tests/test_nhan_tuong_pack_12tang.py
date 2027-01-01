# -*- coding: utf-8 -*-
"""Kiểm thử gói 12 tầng Nhân Tướng Học, 2 bộ sách phục dựng và 4 sơ đồ giải phẫu SVG."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from engine.yi_wiki.strata12_packs import get_merged_monographs, load_diamond_packs
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[1]
PACK_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_hoc.json"
SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"
BOOKS_ROOT = ROOT / "data" / "restored_books"
FORBIDDEN_PURPLE = ("#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd")


def test_pack_nhan_tuong_12_tang_va_khong_trung_khoa():
    data = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    monos = data["monographs"]
    cards = data["rule_cards"]
    assert data["pack_id"] == "pack_nhan_tuong_hoc"
    assert len(monos) == 19
    assert len(cards) == 19

    my_slugs = {m["slug"] for m in monos}
    my_cards = {c["card_id"] for c in cards}
    assert len(my_slugs) == 19 and len(my_cards) == 19

    # Không để trùng câu đảo chiều hay câu lý giải gốc giữa các thẻ điển tịch
    revs = [c["reversed_statement_vi"] for c in cards if c.get("reversed_statement_vi")]
    assert len(revs) == len(set(revs)), "Còn câu đảo chiều trùng lặp giữa các thẻ Nhân Tướng"
    whys = [c["why_root_vi"] for c in cards if c.get("why_root_vi")]
    assert len(whys) == len(set(whys)), "Còn câu why_root_vi trùng lặp giữa các thẻ Nhân Tướng"

    for pack in load_diamond_packs():
        if pack["_source_file"] == PACK_PATH.name:
            continue
        assert not (my_slugs & {m["slug"] for m in pack.get("monographs", [])})
        assert not (my_cards & {c["card_id"] for c in pack.get("rule_cards", [])})

    for m in monos:
        assert m["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert m["primary_source_url"].startswith("https://")
        blob = json.dumps(m, ensure_ascii=False)
        assert "Hình < Khí < Thần < Tâm" in blob
        assert "PII" in blob or "sinh trắc" in blob
        for field in ("title_vi", "summary_vi", "epistemic_stop_boundary_vi"):
            val = str(m.get(field) or "")
            for bad in ("t_now", "Iron Rule", "Zero-Storage", "PII", "ADR-"):
                assert bad not in val, f"{m['slug']}.{field} còn lọt {bad!r}"

    # Quét đệ quy mọi trường văn bản hiển thị của cả gói (trừ khóa cấu trúc/URN/giấy phép SPDX)
    skip_keys = {
        "source_license_spdx", "primary_source_url", "cts_urn", "source_urn",
        "slug", "card_id", "claim_id", "from_claim_id", "to_claim_id",
        "monograph_slug", "pack_id", "work_package_id", "axis_id",
        "root_principle_id", "root_relation", "school", "kind", "epistemic_tier",
        "khi_vector", "relation", "operator", "rhetoric_operators", "schema_type",
        "field", "op", "status", "id", "claim_type", "when_ast", "unless_reversal_ast",
    }

    def _walk_prose(obj, key=None, path="$"):
        if key in skip_keys:
            return
        if isinstance(obj, dict):
            for k, v in obj.items():
                _walk_prose(v, k, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, x in enumerate(obj):
                _walk_prose(x, key, f"{path}[{i}]")
        elif isinstance(obj, str):
            for bad in ("t_now", "Iron Rule", "Zero-Storage", "PII", "ADR-", "PUBLIC-DOMAIN", "TIER_"):
                assert bad not in obj, f"{path} còn lọt {bad!r}: {obj[:80]!r}"
            import re as _re
            m_snake = _re.search(r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b", obj)
            assert not m_snake, f"{path} còn lọt snake_case {m_snake.group(0)!r}: {obj[:80]!r}"

    _walk_prose(data)


def test_hai_bo_sach_phuc_dung_day_du():
    import re as _re

    skip_keys = {
        "source_license_spdx", "primary_source_url", "cts_urn", "source_urn",
        "slug", "card_id", "claim_id", "from_claim_id", "to_claim_id",
        "monograph_slug", "pack_id", "school", "kind", "epistemic_tier",
        "khi_vector", "relation", "operator", "rhetoric_operators", "schema_type",
        "field", "op", "status", "id", "claim_type", "book_id", "schema",
    }
    bad_re = _re.compile(r"t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|ADR-|PUBLIC-DOMAIN|CITATION-ONLY|TIER_|card-nt-")
    snake_re = _re.compile(r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b")

    def _walk(obj, key=None, path="$"):
        if key in skip_keys:
            return
        if isinstance(obj, dict):
            for k, v in obj.items():
                _walk(v, k, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, x in enumerate(obj):
                _walk(x, key, f"{path}[{i}]")
        elif isinstance(obj, str):
            assert not bad_re.search(obj), f"{path} còn lọt mã cấm: {obj[:80]!r}"
            assert not snake_re.search(obj), f"{path} còn lọt snake_case: {obj[:80]!r}"

    for folder in (
        "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
        "nhan-tuong-tay-phuong-cheiro-galton",
        "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu",
        "nhan-tuong-ma-y-toan-bien-thai-thanh",
    ):
        bdir = BOOKS_ROOT / folder
        manifest = json.loads((bdir / "manifest.json").read_text(encoding="utf-8"))
        idx = json.loads((bdir / "index_12_tang.json").read_text(encoding="utf-8"))
        md = (bdir / "content.md").read_text(encoding="utf-8")
        assert manifest["public_domain"] is True
        assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert len(manifest["sources_http_200"]) >= 2
        assert len(idx["monographs"]) >= 2
        assert "Hình < Khí < Thần < Tâm" in md
        _walk(idx, path=folder)
        raw_idx = json.dumps(idx, ensure_ascii=False)
        assert "FACS trung tính" not in raw_idx
        for bad_vn in ("họ vân tay A/L/W", "hình thái học A/L/W", "phân bố A/L/W"):
            assert bad_vn not in raw_idx

    # Kiểm riêng chỉ mục 12 tầng cho ấn phẩm thứ 5 (Nhân Luân Đại Thống Phú — Khâm Định Tứ Khố Toàn Thư)
    b5 = BOOKS_ROOT / "nhan-tuong-nhan-luan-dai-thong-phu-pd"
    b5_man = json.loads((b5 / "manifest.json").read_text(encoding="utf-8"))
    b5_idx = json.loads((b5 / "index_12_tang.json").read_text(encoding="utf-8"))
    assert b5_man["public_domain"] is True
    assert b5_idx["schema"] == "strata12-v1"
    assert b5_idx["monograph_count"] == 10
    assert len(b5_idx["monographs"]) == 10
    assert len({m["slug"] for m in b5_idx["monographs"]}) == 10
    for m in b5_idx["monographs"]:
        assert m["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert m["primary_source_url"].startswith("https://zh.wikisource.org/w/index.php?oldid=")
        assert len(m["source_quote_zh"]) >= 20
    assert "định kiến giới" in b5_idx["monographs"][8]["epistemic_stop_boundary_vi"].lower()
    assert "ngũ tạng" in b5_idx["monographs"][9]["summary_vi"].lower()
    _walk(b5_idx, path="nhan-tuong-nhan-luan-dai-thong-phu-pd")

    # Kiểm riêng ấn phẩm thứ 6 (Ngọc Quản Chiếu Thần Cục — Khâm Định Tứ Khố Toàn Thư)
    b6 = BOOKS_ROOT / "nhan-tuong-ngoc-quan-chieu-than-cuc-pd"
    b6_man = json.loads((b6 / "manifest.json").read_text(encoding="utf-8"))
    b6_idx = json.loads((b6 / "index_12_tang.json").read_text(encoding="utf-8"))
    b6_md = (b6 / "content.md").read_text(encoding="utf-8")
    assert b6_man["public_domain"] is True
    assert b6_man["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert len(b6_man["sources_http_200"]) == 3
    assert b6_idx["schema"] == "strata12-v1"
    assert b6_idx["monograph_count"] == 12
    assert len(b6_idx["monographs"]) == 12
    assert len({m["slug"] for m in b6_idx["monographs"]}) == 12
    assert "Hình < Khí < Thần < Tâm" in b6_md
    assert "không gán nhãn con vật" in b6_idx["monographs"][10]["epistemic_stop_boundary_vi"].lower()
    assert b6_md.count("**Dẫn đọc & Dịch ý tiếng Việt:**") == 12
    _walk(b6_idx, path="nhan-tuong-ngoc-quan-chieu-than-cuc-pd")
    b6_pdf = ROOT / b6_man["published_pdf"]
    assert b6_pdf.is_file() and b6_pdf.read_bytes()[:5] == b"%PDF-"
    assert len(b6_pdf.read_bytes()) == b6_man["pdf_bytes"]

    # Kiểm riêng ấn phẩm thứ 7 (Nguyệt Ba Đỗng Trung Ký — Khâm Định Tứ Khố Toàn Thư)
    b7 = BOOKS_ROOT / "nhan-tuong-nguyet-ba-dong-trung-ky-pd"
    b7_man = json.loads((b7 / "manifest.json").read_text(encoding="utf-8"))
    b7_idx = json.loads((b7 / "index_12_tang.json").read_text(encoding="utf-8"))
    b7_md = (b7 / "content.md").read_text(encoding="utf-8")
    assert b7_man["public_domain"] is True
    assert b7_man["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert len(b7_man["sources_http_200"]) == 3
    assert b7_idx["schema"] == "strata12-v1"
    assert b7_idx["monograph_count"] == 10
    assert len(b7_idx["monographs"]) == 10
    assert len({m["slug"] for m in b7_idx["monographs"]}) == 10
    assert "không bằng một tấc tâm" in b7_md.lower()
    assert b7_md.count("**Dẫn đọc & Dịch ý tiếng Việt:**") == 10
    _walk(b7_idx, path="nhan-tuong-nguyet-ba-dong-trung-ky-pd")
    b7_pdf = ROOT / b7_man["published_pdf"]
    assert b7_pdf.is_file() and b7_pdf.read_bytes()[:5] == b"%PDF-"
    assert len(b7_pdf.read_bytes()) == b7_man["pdf_bytes"]

    # Kiểm riêng ấn phẩm khoa học thứ 8 (Charles Darwin 1872 / Gutenberg #1227)
    b8 = BOOKS_ROOT / "nhan-tuong-darwin-bieu-cam-1872-pd"
    b8_man = json.loads((b8 / "manifest.json").read_text(encoding="utf-8"))
    b8_idx = json.loads((b8 / "index_12_tang.json").read_text(encoding="utf-8"))
    b8_md = (b8 / "content.md").read_text(encoding="utf-8")
    assert b8_man["public_domain"] is True
    assert b8_man["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert b8_man["language_orig"] == "en"
    assert b8_idx["schema"] == "strata12-v1"
    assert b8_idx["monograph_count"] == 10
    assert len(b8_idx["monographs"]) == 10
    assert len({m["slug"] for m in b8_idx["monographs"]}) == 10
    assert "cả đứa trẻ đang khóc lẫn người đang cười" in b8_md.lower()
    assert "kafir" not in b8_md.lower() and "hindoo" not in b8_md.lower()
    assert b8_md.count("**Dẫn đọc & Dịch ý tiếng Việt:**") == 10
    _walk(b8_idx, path="nhan-tuong-darwin-bieu-cam-1872-pd")
    b8_pdf = ROOT / b8_man["published_pdf"]
    assert b8_pdf.is_file() and b8_pdf.read_bytes()[:5] == b"%PDF-"
    assert len(b8_pdf.read_bytes()) == b8_man["pdf_bytes"]

    # Kiểm riêng ấn phẩm giải phẫu thứ 9 (Sir Charles Bell 1844 / Internet Archive)
    b9 = BOOKS_ROOT / "nhan-tuong-charles-bell-giai-phau-1844-pd"
    b9_man = json.loads((b9 / "manifest.json").read_text(encoding="utf-8"))
    b9_idx = json.loads((b9 / "index_12_tang.json").read_text(encoding="utf-8"))
    b9_md = (b9 / "content.md").read_text(encoding="utf-8")
    assert b9_man["public_domain"] is True
    assert b9_man["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert b9_man["language_orig"] == "en"
    assert b9_idx["schema"] == "strata12-v1"
    assert b9_idx["monograph_count"] == 8
    assert len(b9_idx["monographs"]) == 8
    assert len({m["slug"] for m in b9_idx["monographs"]}) == 8
    for bad in ("negro", "kafir", "hindoo", "savage", "primitive", "lunatic", "idiot", "hottentot"):
        assert bad not in b9_md.lower(), f"b9 còn sót {bad!r}"
        assert bad not in json.dumps(b9_idx, ensure_ascii=False).lower(), f"b9_idx còn sót {bad!r}"
    assert b9_md.count("**Dẫn đọc & Dịch ý tiếng Việt:**") == 8
    _walk(b9_idx, path="nhan-tuong-charles-bell-giai-phau-1844-pd")
    b9_pdf = ROOT / b9_man["published_pdf"]
    assert b9_pdf.is_file() and b9_pdf.read_bytes()[:5] == b"%PDF-"
    assert len(b9_pdf.read_bytes()) == b9_man["pdf_bytes"]

    # Kiểm riêng ấn phẩm phản biện thứ 10 (The Pocket Lavater 1817 / Gutenberg #57030)
    b10 = BOOKS_ROOT / "nhan-tuong-lavater-pocket-1817-pd"
    b10_man = json.loads((b10 / "manifest.json").read_text(encoding="utf-8"))
    b10_idx = json.loads((b10 / "index_12_tang.json").read_text(encoding="utf-8"))
    b10_md = (b10 / "content.md").read_text(encoding="utf-8")
    assert b10_man["public_domain"] is True
    assert b10_man["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert b10_man["language_orig"] == "en"
    assert b10_idx["schema"] == "strata12-v1"
    assert b10_idx["monograph_count"] == 6
    assert len(b10_idx["monographs"]) == 6
    assert len({m["slug"] for m in b10_idx["monographs"]}) == 6
    for bad in ("negro", "kafir", "hindoo", "savage", "primitive", "lunatic", "idiot", "hottentot"):
        assert bad not in b10_md.lower(), f"b10 còn sót {bad!r}"
        assert bad not in json.dumps(b10_idx, ensure_ascii=False).lower(), f"b10_idx còn sót {bad!r}"
    assert b10_md.count("**Dẫn đọc & Dịch ý tiếng Việt:**") == 6
    _walk(b10_idx, path="nhan-tuong-lavater-pocket-1817-pd")
    b10_pdf = ROOT / b10_man["published_pdf"]
    assert b10_pdf.is_file() and b10_pdf.read_bytes()[:5] == b"%PDF-"
    assert len(b10_pdf.read_bytes()) == b10_man["pdf_bytes"]

    # Kiểm riêng ấn phẩm khoa học thứ 11 (Paolo Mantegazza 1890 / Internet Archive)
    b11 = BOOKS_ROOT / "nhan-tuong-mantegazza-1890-pd"
    b11_man = json.loads((b11 / "manifest.json").read_text(encoding="utf-8"))
    b11_idx = json.loads((b11 / "index_12_tang.json").read_text(encoding="utf-8"))
    b11_md = (b11 / "content.md").read_text(encoding="utf-8")
    assert b11_man["public_domain"] is True
    assert b11_man["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert b11_man["language_orig"] == "en"
    assert b11_idx["schema"] == "strata12-v1"
    assert b11_idx["monograph_count"] == 8
    assert len(b11_idx["monographs"]) == 8
    assert len({m["slug"] for m in b11_idx["monographs"]}) == 8
    for bad in ("negro", "kafir", "kaffir", "hindoo", "savage", "primitive", "lunatic", "idiot", "hottentot"):
        assert bad not in b11_md.lower(), f"b11 còn sót {bad!r}"
        assert bad not in json.dumps(b11_idx, ensure_ascii=False).lower(), f"b11_idx còn sót {bad!r}"
    assert b11_md.count("**Dẫn đọc & Dịch ý tiếng Việt:**") == 8
    _walk(b11_idx, path="nhan-tuong-mantegazza-1890-pd")
    b11_pdf = ROOT / b11_man["published_pdf"]
    assert b11_pdf.is_file() and b11_pdf.read_bytes()[:5] == b"%PDF-"
    assert len(b11_pdf.read_bytes()) == b11_man["pdf_bytes"]

    # Kiểm riêng ấn phẩm cổ học thứ 12 (Hoàng Đế Nội Kinh — Linh Khu / Wikisource)
    b12 = BOOKS_ROOT / "nhan-tuong-linh-khu-ngu-sac-pd"
    b12_man = json.loads((b12 / "manifest.json").read_text(encoding="utf-8"))
    b12_idx = json.loads((b12 / "index_12_tang.json").read_text(encoding="utf-8"))
    b12_md = (b12 / "content.md").read_text(encoding="utf-8")
    assert b12_man["public_domain"] is True
    assert b12_man["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert b12_man["language_orig"] == "zh"
    assert b12_idx["schema"] == "strata12-v1"
    assert b12_idx["monograph_count"] == 6
    assert len(b12_idx["monographs"]) == 6
    assert len({m["slug"] for m in b12_idx["monographs"]}) == 6
    assert "không thay thế xét nghiệm" in b12_md.lower()
    assert b12_md.count("**Dẫn đọc & Dịch ý tiếng Việt:**") == 6
    _walk(b12_idx, path="nhan-tuong-linh-khu-ngu-sac-pd")
    b12_pdf = ROOT / b12_man["published_pdf"]
    assert b12_pdf.is_file() and b12_pdf.read_bytes()[:5] == b"%PDF-"
    assert len(b12_pdf.read_bytes()) == b12_man["pdf_bytes"]

    # Kiểm riêng ấn phẩm tâm lý học thứ 13 (William James 1890 / Gutenberg #57634)
    b13 = BOOKS_ROOT / "nhan-tuong-william-james-1890-pd"
    b13_man = json.loads((b13 / "manifest.json").read_text(encoding="utf-8"))
    b13_idx = json.loads((b13 / "index_12_tang.json").read_text(encoding="utf-8"))
    b13_md = (b13 / "content.md").read_text(encoding="utf-8")
    assert b13_man["public_domain"] is True
    assert b13_man["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert b13_man["language_orig"] == "en"
    assert b13_man["total_pages"] == b13_man["pdf_pages"] == 9
    assert b13_idx["schema"] == "strata12-v1"
    assert b13_idx["monograph_count"] == 6
    assert len(b13_idx["monographs"]) == 6
    assert len({m["slug"] for m in b13_idx["monographs"]}) == 6
    for bad in ("negro", "kafir", "kaffir", "hindoo", "savage", "primitive", "lunatic", "idiot", "hottentot"):
        assert bad not in b13_md.lower(), f"b13 còn sót {bad!r}"
        assert bad not in json.dumps(b13_idx, ensure_ascii=False).lower(), f"b13_idx còn sót {bad!r}"
    assert "cannon–bard 1927" in b13_md.lower()
    assert b13_md.count("**Dẫn đọc & Dịch ý tiếng Việt:**") == 6
    _walk(b13_idx, path="nhan-tuong-william-james-1890-pd")
    b13_pdf = ROOT / b13_man["published_pdf"]
    assert b13_pdf.is_file() and b13_pdf.read_bytes()[:5] == b"%PDF-"
    assert len(b13_pdf.read_bytes()) == b13_man["pdf_bytes"]

    # Kiểm riêng ấn phẩm giải phẫu thực nghiệm thứ 14 (Duchenne de Boulogne 1862 / Archive.org)
    b14 = BOOKS_ROOT / "nhan-tuong-duchenne-1862-pd"
    b14_man = json.loads((b14 / "manifest.json").read_text(encoding="utf-8"))
    b14_idx = json.loads((b14 / "index_12_tang.json").read_text(encoding="utf-8"))
    b14_md = (b14 / "content.md").read_text(encoding="utf-8")
    assert b14_man["public_domain"] is True
    assert b14_man["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert b14_man["language_orig"] == "fr"
    assert b14_man["total_pages"] == b14_man["pdf_pages"] == 9
    assert b14_idx["schema"] == "strata12-v1"
    assert b14_idx["monograph_count"] == 6
    assert len(b14_idx["monographs"]) == 6
    assert len({m["slug"] for m in b14_idx["monographs"]}) == 6
    for bad in ("negro", "kafir", "kaffir", "hindoo", "savage", "primitive", "lunatic", "idiot", "hottentot"):
        assert bad not in b14_md.lower(), f"b14 còn sót {bad!r}"
        assert bad not in json.dumps(b14_idx, ensure_ascii=False).lower(), f"b14_idx còn sót {bad!r}"
    assert "nụ cười duchenne" in b14_md.lower()
    assert b14_md.count("**Dẫn đọc & Dịch ý tiếng Việt:**") == 6
    _walk(b14_idx, path="nhan-tuong-duchenne-1862-pd")
    b14_pdf = ROOT / b14_man["published_pdf"]
    assert b14_pdf.is_file() and b14_pdf.read_bytes()[:5] == b"%PDF-"
    assert len(b14_pdf.read_bytes()) == b14_man["pdf_bytes"]

    # Kiểm ấn phẩm #15–#40 (Nhân Vật Chí, Warner, Nhạc Ký, Helmholtz, Văn Vương Quan Nhân, Bain, Trang Tử, Ribot, Mạnh Tử, Sully, Luận Ngữ, Scripture, Ngọc Tảo, Mosso, Quản Tử, Titchener, Tuân Tử, Carpenter, Hoài Nam Tử, Sherrington, Trung Dung, Wundt, Đại Học, Jastrow, Mạnh Tử Dưỡng Khí, Hippocrates)
    for bid, lang, exp_pages in (
        ("nhan-tuong-nhan-vat-chi-pd", "zh", 9),
        ("nhan-tuong-francis-warner-1885-pd", "en", 9),
        ("nhan-tuong-le-ky-nhac-ky-pd", "zh", 8),
        ("nhan-tuong-helmholtz-1895-pd", "en", 8),
        ("nhan-tuong-van-vuong-quan-nhan-pd", "zh", 8),
        ("nhan-tuong-alexander-bain-1859-pd", "en", 8),
        ("nhan-tuong-trang-tu-duc-sung-phu-pd", "zh", 8),
        ("nhan-tuong-ribot-1897-pd", "en", 8),
        ("nhan-tuong-manh-tu-ly-lau-thuong-pd", "zh", 8),
        ("nhan-tuong-james-sully-1902-pd", "en", 8),
        ("nhan-tuong-luan-ngu-thai-ba-pd", "zh", 8),
        ("nhan-tuong-scripture-1902-pd", "en", 8),
        ("nhan-tuong-le-ky-ngoc-tao-pd", "zh", 8),
        ("nhan-tuong-mosso-1896-pd", "en", 8),
        ("nhan-tuong-quan-tu-noi-nghiep-pd", "zh", 8),
        ("nhan-tuong-titchener-1896-pd", "en", 8),
        ("nhan-tuong-tuan-tu-tu-than-pd", "zh", 8),
        ("nhan-tuong-carpenter-1881-pd", "en", 8),
        ("nhan-tuong-hoai-nam-tu-tinh-than-pd", "zh", 8),
        ("nhan-tuong-sherrington-1906-pd", "en", 8),
        ("nhan-tuong-le-ky-trung-dung-pd", "zh", 8),
        ("nhan-tuong-wundt-1902-pd", "en", 8),
        ("nhan-tuong-le-ky-dai-hoc-pd", "zh", 8),
        ("nhan-tuong-jastrow-1900-pd", "en", 8),
        ("nhan-tuong-mengzi-duong-khi-pd", "zh", 8),
        ("nhan-tuong-hippocrates-1849-pd", "en", 8),
        ("nhan-tuong-le-ky-khuc-le-pd", "zh", 8),
        ("nhan-tuong-montaigne-1877-pd", "en", 8),
        ("nhan-tuong-luan-ngu-huong-dang-pd", "zh", 8),
        ("nhan-tuong-bacon-1909-pd", "en", 8),
        ("nhan-tuong-mengzi-tan-tam-pd", "zh", 8),
        ("nhan-tuong-marcus-aurelius-1876-pd", "en", 8),
        ("nhan-tuong-le-ky-thieu-nghi-pd", "zh", 8),
        ("nhan-tuong-epictetus-1877-pd", "en", 8),
        ("nhan-tuong-le-ky-tri-y-pd", "zh", 8),
        ("nhan-tuong-seneca-1889-pd", "en", 8),
        ("nhan-tuong-le-ky-nho-hanh-pd", "zh", 8),
        ("nhan-tuong-cicero-1892-pd", "en", 8),
        ("nhan-tuong-le-ky-hoc-ky-pd", "zh", 8),
        ("nhan-tuong-quintilian-1903-pd", "en", 8),
        ("nhan-tuong-luan-ngu-vi-chinh-pd", "zh", 8),
        ("nhan-tuong-aristotle-1898-pd", "en", 8),
        ("nhan-tuong-mengzi-cao-tu-pd", "zh", 8),
        ("nhan-tuong-william-james-1900-pd", "en", 8),
        ("nhan-tuong-luan-ngu-hoc-nhi-pd", "zh", 8),
        ("nhan-tuong-emerson-1908-pd", "en", 8),
        ("nhan-tuong-luan-ngu-quy-thi-pd", "zh", 8),
        ("nhan-tuong-plutarch-1874-pd", "en", 8),
        ("nhan-tuong-luan-ngu-nhan-uyen-pd", "zh", 8),
        ("nhan-tuong-john-locke-1889-pd", "en", 8),
        ("nhan-tuong-luan-ngu-ve-linh-cong-pd", "zh", 8),
        ("nhan-tuong-blaise-pascal-1888-pd", "en", 8),
        ("nhan-tuong-trang-tu-dat-sinh-pd", "zh", 8),
        ("nhan-tuong-samuel-smiles-1872-pd", "en", 8),
        ("nhan-tuong-dao-duc-kinh-pd", "zh", 8),
        ("nhan-tuong-thoreau-walden-1882-pd", "en", 8),
        ("nhan-tuong-hieu-kinh-pd", "zh", 8),
        ("nhan-tuong-lubbock-pleasures-1896-pd", "en", 8),
        ("nhan-tuong-trang-tu-duong-sinh-chu-pd", "zh", 8),
        ("nhan-tuong-osler-aequanimitas-1906-pd", "en", 8),
        ("nhan-tuong-tuan-tu-khuyen-hoc-pd", "zh", 8),
        ("nhan-tuong-franklin-tu-truyen-1859-pd", "en", 8),
        ("nhan-tuong-le-ky-bieu-ky-pd", "zh", 8),
        ("nhan-tuong-adam-smith-1853-pd", "en", 8),
        ("nhan-tuong-luan-ngu-hien-van-pd", "zh", 8),
        ("nhan-tuong-gracian-1892-pd", "en", 8),
        ("nhan-tuong-luan-ngu-duong-hoa-pd", "zh", 8),
        ("nhan-tuong-aristotle-rhetoric-1857-pd", "en", 8),
        ("nhan-tuong-trang-tu-nhan-gian-the-pd", "zh", 8),
        ("nhan-tuong-spinoza-ethics-1901-pd", "en", 8),
        ("nhan-tuong-luan-ngu-shuer-pd", "zh-hant", 8),
        ("nhan-tuong-la-rochefoucauld-1896-pd", "en", 8),
        ("nhan-tuong-luan-ngu-cong-da-trang-pd", "zh", 8),
        ("nhan-tuong-la-bruyere-1885-pd", "en", 8),
        ("nhan-tuong-luan-ngu-ly-nhan-pd", "zh", 8),
        ("nhan-tuong-hazlitt-1910-pd", "en", 8),
        ("nhan-tuong-luan-ngu-bat-dat-pd", "zh", 8),
        ("nhan-tuong-samuel-johnson-1903-pd", "en", 8),
        ("nhan-tuong-manh-tu-tan-tam-ha-pd", "zh", 8),
        ("nhan-tuong-charles-lamb-1869-pd", "en", 8),
        ("nhan-tuong-luan-ngu-ung-da-pd", "zh", 8),
        ("nhan-tuong-spectator-1894-pd", "en", 8),
        ("nhan-tuong-luan-ngu-tu-han-pd", "zh", 8),
        ("nhan-tuong-john-stuart-mill-1867-pd", "en", 8),
        ("nhan-tuong-luan-ngu-tu-lo-pd", "zh", 8),
        ("nhan-tuong-stevenson-1881-pd", "en", 8),
        ("nhan-tuong-luan-ngu-tu-truong-pd", "zh", 8),
        ("nhan-tuong-chesterton-1909-pd", "en", 8),
        ("nhan-tuong-luan-ngu-tien-tien-pd", "zh", 8),
        ("nhan-tuong-david-hume-1889-pd", "en", 8),
        ("nhan-tuong-luan-ngu-vi-tu-pd", "zh", 8),
        ("nhan-tuong-chesterfield-1901-pd", "en", 8),
        ("nhan-tuong-luan-ngu-nghieu-viet-pd", "zh", 8),
        ("nhan-tuong-john-ruskin-1909-pd", "en", 8),
        ("nhan-tuong-manh-tu-ly-lau-ha-pd", "zh", 8),
        ("nhan-tuong-john-dewey-1910-pd", "en", 8),
        ("nhan-tuong-trang-tu-thu-thuy-pd", "zh", 8),
        ("nhan-tuong-holmes-1889-pd", "en", 9),
        ("nhan-tuong-manh-tu-cao-tu-ha-pd", "zh", 8),
        ("nhan-tuong-xenophon-1899-pd", "en", 8),
        ("nhan-tuong-trang-tu-tieu-dao-du-pd", "zh", 8),
        ("nhan-tuong-kempis-1884-pd", "en", 8),
        ("nhan-tuong-manh-tu-cong-ton-suu-ha-pd", "zh", 8),
        ("nhan-tuong-kropotkin-1902-pd", "en", 8),
        ("nhan-tuong-trang-tu-te-vat-luan-pd", "zh", 8),
        ("nhan-tuong-boethius-1897-pd", "en", 8),
        ("nhan-tuong-manh-tu-dang-van-cong-thuong-pd", "zh", 8),
        ("nhan-tuong-wagner-1901-pd", "en", 8),
        ("nhan-tuong-le-ky-le-van-pd", "zh", 8),
        ("nhan-tuong-palmer-1897-pd", "en", 8),
        ("nhan-tuong-tuan-tu-giai-te-pd", "zh", 8),
        ("nhan-tuong-descartes-1903-pd", "en", 8),
        ("nhan-tuong-tuan-tu-chinh-danh-pd", "zh", 8),
        ("nhan-tuong-bacon-novum-organum-1901-pd", "en", 8),
        ("nhan-tuong-tuan-tu-thien-luan-pd", "zh", 8),
        ("nhan-tuong-plato-1900-pd", "en", 8),
        ("nhan-tuong-trang-tu-dai-tong-su-pd", "zh", 8),
        ("nhan-tuong-lucretius-1880-pd", "en", 8),
        ("nhan-tuong-trang-tu-ung-de-vuong-pd", "zh", 8),
        ("nhan-tuong-faraday-1908-pd", "en", 9),
        ("nhan-tuong-trang-tu-khac-y-pd", "zh", 8),
        ("nhan-tuong-tyndall-1871-pd", "en", 8),
        ("nhan-tuong-trang-tu-thien-tinh-pd", "zh", 8),
        ("nhan-tuong-berkeley-1878-pd", "en", 8),
        ("nhan-tuong-trang-tu-thien-dao-pd", "zh", 8),
        ("nhan-tuong-huxley-1898-pd", "en", 8),
        ("nhan-tuong-trang-tu-thien-dia-pd", "zh", 8),
        ("nhan-tuong-aristotle-poetics-1895-pd", "en", 8),
        ("nhan-tuong-trang-tu-tri-bac-du-pd", "zh", 8),
        ("nhan-tuong-newman-1873-pd", "en", 8),
        ("nhan-tuong-trang-tu-thien-van-pd", "zh", 8),
        ("nhan-tuong-goethe-1883-pd", "en", 8),
        ("nhan-tuong-trang-tu-son-moc-pd", "zh", 8),
        ("nhan-tuong-bergson-1911-pd", "en", 8),
        ("nhan-tuong-trang-tu-dien-tu-phuong-pd", "zh", 8),
        ("nhan-tuong-pater-1888-pd", "en", 8),
        ("nhan-tuong-trang-tu-ngoai-vat-pd", "zh", 8),
        ("nhan-tuong-arnold-1875-pd", "en", 8),
        ("nhan-tuong-liet-tu-trong-ni-pd", "zh", 8),
        ("nhan-tuong-mach-1897-pd", "en", 8),
        ("nhan-tuong-liet-tu-thang-van-pd", "zh", 8),
        ("nhan-tuong-coleridge-1907-pd", "en", 8),
        ("nhan-tuong-liet-tu-thuyet-phu-pd", "zh", 8),
        ("nhan-tuong-kant-1890-pd", "en", 8),
        ("nhan-tuong-liet-tu-hoang-de-pd", "zh", 8),
        ("nhan-tuong-santayana-1896-pd", "en", 8),
        ("nhan-tuong-liet-tu-thien-thuy-pd", "zh", 8),
        ("nhan-tuong-white-1890-pd", "en", 8),
        ("nhan-tuong-liet-tu-chu-muc-vuong-pd", "zh", 8),
        ("nhan-tuong-reid-1823-pd", "en", 8),
        ("nhan-tuong-liet-tu-luc-menh-pd", "zh", 8),
        ("nhan-tuong-royce-1908-pd", "en", 8),
        ("nhan-tuong-liet-tu-duong-chu-pd", "zh", 8),
        ("nhan-tuong-schiller-1884-pd", "en", 9),
        ("nhan-tuong-manh-tu-luong-hue-vuong-thuong-pd", "zh", 8),
        ("nhan-tuong-burke-1823-pd", "en", 8),
        ("nhan-tuong-manh-tu-luong-hue-vuong-ha-pd", "zh", 8),
        ("nhan-tuong-lessing-1887-pd", "en", 8),
        ("nhan-tuong-manh-tu-dang-van-cong-ha-pd", "zh", 8),
        ("nhan-tuong-spencer-1898-pd", "en", 8),
        ("nhan-tuong-manh-tu-van-chuong-ha-pd", "zh", 8),
        ("nhan-tuong-walton-1897-pd", "en", 8),
        ("nhan-tuong-manh-tu-van-chuong-thuong-pd", "zh", 8),
        ("nhan-tuong-helps-1888-pd", "en", 8),
        ("nhan-tuong-trang-tu-tu-vo-quy-pd", "zh", 8),
        ("nhan-tuong-morley-1901-pd", "en", 8),
        ("nhan-tuong-trang-tu-canh-tang-so-pd", "zh", 8),
        ("nhan-tuong-maeterlinck-1898-pd", "en", 8),
        ("nhan-tuong-trang-tu-chi-lac-pd", "zh", 8),
        ("nhan-tuong-hoffding-1904-pd", "en", 8),
        ("nhan-tuong-trang-tu-tac-duong-pd", "zh", 8),
        ("nhan-tuong-bosanquet-1897-pd", "en", 8),
        ("nhan-tuong-trang-tu-ngu-ngon-pd", "zh", 8),
        ("nhan-tuong-clifford-1901-pd", "en", 8),
        ("nhan-tuong-trang-tu-ngu-phu-pd", "zh", 8),
        ("nhan-tuong-green-1883-pd", "en", 8),
        ("nhan-tuong-trang-tu-liet-ngu-khau-pd", "zh", 8),
        ("nhan-tuong-sidgwick-1907-pd", "en", 8),
        ("nhan-tuong-trang-tu-thien-ha-pd", "zh", 8),
        ("nhan-tuong-stout-1899-pd", "en", 8),
        ("nhan-tuong-trang-tu-tai-huu-pd", "zh", 8),
        ("nhan-tuong-butler-1910-pd", "en", 8),
        ("nhan-tuong-trang-tu-nhuong-vuong-pd", "zh", 8),
        ("nhan-tuong-bagehot-1873-pd", "en", 8),
        ("nhan-tuong-tuan-tu-bat-cau-pd", "zh", 8),
        ("nhan-tuong-morgan-1903-pd", "en", 9),
        ("nhan-tuong-tuan-tu-vinh-nhuc-pd", "zh", 8),
        ("nhan-tuong-cooley-1902-pd", "en", 8),
        ("nhan-tuong-tuan-tu-le-luan-pd", "zh", 8),
        ("nhan-tuong-tarde-1903-pd", "en", 8),
        ("nhan-tuong-tuan-tu-nhac-luan-pd", "zh", 8),
        ("nhan-tuong-baldwin-1906-pd", "en", 8),
        ("nhan-tuong-tuan-tu-nho-hieu-pd", "zh", 8),
        ("nhan-tuong-mcdougall-1912-pd", "en", 9),
        ("nhan-tuong-tuan-tu-vuong-che-pd", "zh", 8),
        ("nhan-tuong-lotze-1885-pd", "en", 8),
        ("nhan-tuong-tuan-tu-dai-luoc-pd", "zh", 8),
        ("nhan-tuong-lewes-1879-pd", "en", 8),
        ("nhan-tuong-tuan-tu-zheng-lun-pd", "zh", 8),
        ("nhan-tuong-amiel-1885-pd", "en", 8),
        ("nhan-tuong-trang-tu-thuyet-kiem-pd", "zh", 8),
        ("nhan-tuong-william-james-talks-1899-pd", "en", 8),
        ("nhan-tuong-tuan-tu-huu-toa-pd", "zh", 8),
        ("nhan-tuong-carlyle-1906-pd", "en", 8),
        ("nhan-tuong-tuan-tu-phap-hanh-pd", "zh", 8),
        ("nhan-tuong-herbart-1908-pd", "en", 8),
        ("nhan-tuong-tuan-tu-tu-dao-pd", "zh", 8),
        ("nhan-tuong-comenius-1907-pd", "en", 8),
        ("nhan-tuong-tuan-tu-ai-cong-pd", "zh", 8),
        ("nhan-tuong-pestalozzi-1894-pd", "en", 8),
        ("nhan-tuong-tuan-tu-nghieu-van-pd", "zh", 8),
        ("nhan-tuong-poincare-1905-pd", "en", 8),
        ("nhan-tuong-hoai-nam-tu-tu-vu-pd", "zh", 8),
        ("nhan-tuong-ellen-key-1909-pd", "en", 8),
        ("nhan-tuong-quan-tu-tam-thuat-thuong-pd", "zh", 8),
        ("nhan-tuong-john-muir-1909-pd", "en", 8),
        ("nhan-tuong-quan-tu-tam-thuat-ha-pd", "zh", 8),
        ("nhan-tuong-rousseau-1892-pd", "en", 8),
        ("nhan-tuong-hoai-nam-tu-nguyen-dao-pd", "zh", 8),
        ("nhan-tuong-montessori-1912-pd", "en", 9),
        ("nhan-tuong-le-ky-kinh-giai-pd", "zh", 8),
        ("nhan-tuong-froebel-1887-pd", "en", 8),
        ("nhan-tuong-hoai-nam-tu-thuyen-ngon-pd", "zh", 8),
        ("nhan-tuong-washington-1904-pd", "en", 8),
        ("nhan-tuong-hoai-nam-tu-thai-toc-pd", "zh", 8),
        ("nhan-tuong-dewey-1909-pd", "en", 9),
    ):
        bd = BOOKS_ROOT / bid
        bm = json.loads((bd / "manifest.json").read_text(encoding="utf-8"))
        bi = json.loads((bd / "index_12_tang.json").read_text(encoding="utf-8"))
        bmd = (bd / "content.md").read_text(encoding="utf-8")
        assert bm["public_domain"] is True
        assert bm["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert bm["language_orig"] == lang
        assert bm["total_pages"] == bm["pdf_pages"] == exp_pages
        assert bi["schema"] == "strata12-v1"
        assert bi["monograph_count"] == len(bi["monographs"]) == 6
        assert len({m["slug"] for m in bi["monographs"]}) == 6
        for bad in ("negro", "kafir", "kaffir", "hindoo", "savage", "primitive", "lunatic", "idiot", "hottentot"):
            assert bad not in bmd.lower(), f"{bid} còn sót {bad!r}"
            assert bad not in json.dumps(bi, ensure_ascii=False).lower(), f"{bid} idx còn sót {bad!r}"
        assert bmd.count("**Dẫn đọc & Dịch ý tiếng Việt:**") == 6
        _walk(bi, path=bid)
        bp = ROOT / bm["published_pdf"]
        assert bp.is_file() and bp.read_bytes()[:5] == b"%PDF-"
        assert len(bp.read_bytes()) == bm["pdf_bytes"]


def test_bon_svg_giai_phau_hop_le_va_sach_tim_ai():
    expected = (
        "tam-dinh-ngu-quan.svg",
        "long-ban-tay-cheiro.svg",
        "ba-ho-van-tay-galton.svg",
        "thap-hinh-khi-than-tam.svg",
    )
    for name in expected:
        raw = (SVG_DIR / name).read_text(encoding="utf-8")
        root = ET.fromstring(raw)
        assert root.tag.endswith("svg")
        low = raw.lower()
        for bad in FORBIDDEN_PURPLE:
            assert bad not in low, f"{name} dính màu tím cấm {bad}"
        for bad_tok in ("t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "ADR-", "PUBLIC-DOMAIN"):
            assert bad_tok not in raw, f"{name} còn lọt mã máy {bad_tok!r}"


def test_strata12_ratchet_strict_dat_voi_goi_moi():
    monos = get_merged_monographs()
    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["diamond_monographs_count"] == len(monos)
    assert report["monographs_total"] >= 147
    assert report["published_cards_count"] >= 209
    assert report["grounded_schools_count"] == 12


def test_khong_lot_ten_tep_hay_co_snake_case_trong_tnow_nhan_tuong():
    """Chặn rò tên tệp mã nguồn (.json/.py) và cờ snake_case trong lời văn Nhân Tướng."""
    import re as _re

    skip_keys = {
        "source_license_spdx", "primary_source_url", "cts_urn", "source_urn",
        "slug", "card_id", "claim_id", "from_claim_id", "to_claim_id",
        "monograph_slug", "pack_id", "work_package_id", "axis_id",
        "root_principle_id", "root_relation", "school", "kind", "epistemic_tier",
        "khi_vector", "relation", "operator", "rhetoric_operators", "schema_type",
        "field", "op", "status", "id", "claim_type", "when_ast", "unless_reversal_ast",
        "replaces_legacy_atom_ids",
    }
    leak_re = _re.compile(
        r"[a-zA-Z0-9_-]+\.(?:json|py)\b|\b[a-z][a-z0-9]*_[a-z0-9_]+\s*=\s*(?:true|false)"
    )

    def _walk(obj, key=None, path="$"):
        if key in skip_keys:
            return
        if isinstance(obj, dict):
            for k, v in obj.items():
                _walk(v, k, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, x in enumerate(obj):
                _walk(x, key, f"{path}[{i}]")
        elif isinstance(obj, str):
            m = leak_re.search(obj)
            assert not m, f"{path} còn lọt dấu vết nội bộ {m.group(0)!r}: {obj[:90]!r}"

    packs_dir = ROOT / "engine" / "yi_wiki" / "packs"
    diamond = json.loads((packs_dir / "diamond_tnow_nhan_tuong_hoc.json").read_text(encoding="utf-8"))
    _walk(diamond, path="diamond_tnow_nhan_tuong_hoc")

    hien_truong = json.loads((packs_dir / "pack_hien_truong_tnow.json").read_text(encoding="utf-8"))
    for sec in ("monographs", "rule_cards"):
        for idx, item in enumerate(hien_truong.get(sec, [])):
            if item.get("school") != "nhan_tuong_hoc":
                continue
            if "ORD-" in str(item.get("source_note_vi") or ""):
                # Gói W05/W06 giữ metadata kiểm chứng SHA-256 theo test_w06_tnow_import.py; chỉ quét câu văn
                for field in ("summary_vi", "primary_statement_vi", "reversed_statement_vi", "why_root_vi"):
                    val = item.get(field)
                    if isinstance(val, str):
                        assert not leak_re.search(val), f"pack_hien_truong_tnow.{sec}[{idx}].{field}: {val[:90]!r}"
                for j, clm in enumerate(item.get("discourse_claims", [])):
                    st = clm.get("statement_vi")
                    if isinstance(st, str):
                        assert not leak_re.search(st), f"pack_hien_truong_tnow.{sec}[{idx}].discourse_claims[{j}]: {st[:90]!r}"
            else:
                _walk(item, path=f"pack_hien_truong_tnow.{sec}[{idx}]")


def test_sach_ma_y_co_du_dan_doc_va_tu_dien_6_chuong():
    """Đảm bảo ấn phẩm #2 (Ma Y / Toàn Biên / Thái Thanh) có đủ dẫn đọc tiếng Việt 6/6 chương."""
    import re as _re

    md_path = BOOKS_ROOT / "nhan-tuong-ma-y-toan-bien-thai-thanh" / "content.md"
    txt = md_path.read_text(encoding="utf-8")
    assert txt.count("### Dẫn đọc & Dịch ý tiếng Việt") == 6
    assert txt.count("### Từ điển 4 cột") == 6
    assert txt.count("**Gợi ý tự quán sát thực tế:**") == 6
    assert txt.count("**Lưu ý đọc phản biện cổ văn") == 6
    viet_chars = len(
        _re.findall(
            r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
            txt.lower(),
        )
    )
    assert viet_chars >= 3000, f"Bản Việt quá mỏng ({viet_chars} ký tự có dấu)"
    for bad in ("t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "ADR-", "PUBLIC-DOMAIN"):
        assert bad not in txt, f"content.md còn lọt mã cấm {bad!r}"
    # Đảm bảo không dính dòng **Gợi ý... ngay sát hàng bảng Markdown hoặc danh sách ngay sát chữ đậm
    assert _re.search(r"^\|\s*[^\n]+\n\*\*Gợi ý", txt, _re.M) is None
    assert _re.search(r"^\*\*[^\n]+\n(?:[-*] |\d+\. )", txt, _re.M) is None


def test_bon_an_pham_song_ngu_du_dan_doc_va_pdf_khop_manifest():
    """Khóa hồi quy trọn bộ 4/4 ấn phẩm PDF song ngữ (Đợt 22–25): dẫn đọc, dấu Việt, fitz & manifest."""
    import re as _re
    try:
        import fitz  # type: ignore[import-not-found]
    except ImportError:
        fitz = None

    specs = (
        ("nhan-tuong-bang-giam-tam-tuong-tuan-tu", "**Dẫn đọc & Dịch ý tiếng Việt:**", 11, 3000),
        ("nhan-tuong-ma-y-toan-bien-thai-thanh", "### Dẫn đọc & Dịch ý tiếng Việt", 6, 3000),
        ("nhan-tuong-than-tuong-thiet-quan-dao-hua-phu", "**Dẫn đọc & Dịch ý tiếng Việt:**", 20, 3000),
        ("nhan-tuong-tay-phuong-cheiro-galton", "**Dẫn đọc & Tóm lược tiếng Việt:**", 13, 2200),
    )
    bad_terms = (
        "t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "ADR-",
        "PUBLIC-DOMAIN", "CITATION-ONLY", "李建军", "李建軍", "mayi_003",
    )
    viet_re = _re.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]")
    dbl_re = _re.compile(r"\b(\d+)\.\s+\1\.\s")

    for slug, marker, expected_guides, min_viet in specs:
        bdir = BOOKS_ROOT / slug
        md_txt = (bdir / "content.md").read_text(encoding="utf-8")
        man = json.loads((bdir / "manifest.json").read_text(encoding="utf-8"))
        assert md_txt.count(marker) == expected_guides, f"{slug}: lệch số mục dẫn đọc"
        viet_n = len(viet_re.findall(md_txt.lower()))
        assert viet_n >= min_viet, f"{slug}: quá ít dấu tiếng Việt ({viet_n} < {min_viet})"
        assert not _re.search(r"^\*\*[^\n]+\n(?:[-*] |\d+\. )", md_txt, _re.M), f"{slug}: thiếu dòng trống trước danh sách"

        pdf_path = ROOT / man["published_pdf"]
        assert pdf_path.is_file(), f"Thiếu PDF {pdf_path}"
        raw = pdf_path.read_bytes()
        assert raw.startswith(b"%PDF-")
        assert len(raw) == man["pdf_bytes"], f"{slug}: lệch pdf_bytes"
        if fitz is not None:
            with fitz.open(pdf_path) as doc:
                assert len(doc) == man["total_pages"], f"{slug}: lệch total_pages"
                pdf_txt = "\n".join(pg.get_text("text") for pg in doc)
            for bad in bad_terms:
                assert bad not in pdf_txt, f"{pdf_path.name}: lọt mã cấm {bad!r}"
            assert not dbl_re.findall(pdf_txt), f"{pdf_path.name}: dính danh sách đánh số kép"
