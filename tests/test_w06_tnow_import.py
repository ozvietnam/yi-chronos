# -*- coding: utf-8 -*-
"""Kiểm thử tự thân gói W06-MOC3 nạp vào `pack_hien_truong_tnow.json` (0 phụ thuộc `/tmp`)."""
from __future__ import annotations

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from engine.yi_wiki.strata12 import render_image_schema_svg, route_progressive_reading
from engine.yi_wiki.strata12_packs import get_merged_monographs
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs
from engine.yi_wiki.strata12_research import (
    _fold_vi,
    _sanitize_inline_svg,
    build_debate_graph,
    search_lexicon_4col,
)

PACK_PATH = Path(__file__).resolve().parent.parent / "engine/yi_wiki/packs/pack_hien_truong_tnow.json"
W06_ORDER_REF = "ORD-2026-12-29-YI-CORPUS-W06-MOC3"
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_FORBIDDEN_PURPLE = ("#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd")

# SHA-256 cố định của 11 tệp nguồn wikitext W06 đã kiểm chứng HTTP 200 từ zh.wikisource.org
_PINNED_SOURCE_SHA256: dict[str, str] = {
    "2093934": "6937b4063824e573dfb85bbe1f2483df1c843de3137b21912df75f3c699f4615",  # 黃帝內經/素問第二十卷
    "2093943": "2499f6d0924318619658ca9fc9b6c4ab322c3a75411d19a0b91056fed5d32713",  # 黃帝內經/素問第二十一卷
    "2093944": "bdf8571ff257d0c30bd8b609c06178b3ecc744c6fc5562d6e2546f5ff35157f4",  # 黃帝內經/素問第二十二卷
    "5945058": "c5d49dee786d38ee0d66cd87e5e530eb806a0c463bcfec68ebfb15c1c447eea8",  # 葬書/內篇 (nonBmpCount=2)
    "1536603": "32058e587d035ca87fae77bc3a1754e76694539d39525913965f2010d26dbd3b",  # 葬書/外篇
    "2531400": "8621c22f99104225d0828936a71fba76fd2d7318226065812b1e1b7b2feaf748",  # 青囊經
    "2646322": "75740e56b64292577950b90fa44e830515e068a846328f59231daf45dcff4da4",  # 撼龍經
    "2438616": "63dd913679481682d909a8919e31d49dce579e479352f6e2ae09626fcd7714c8",  # 人倫大統賦/原序
    "2455912": "a2151aa96906429a87c964697ae5814c1792b7f40dc05f852dc8f5755e2ab22b",  # 人倫大統賦/卷上
    "2514842": "8c4d5b8d6f9219d8400a1ca2e02c5d81b223758d6b7f2dfa1d4f5ad851e35042",  # 人倫大統賦/卷下
    "207991": "e07d7adf46ef8022b1c48a0154c4bf384ea62e3208560a0f175a7f05e8345a2c",   # 心相篇
}

_FORBIDDEN_PHRASES = (
    "nhược luận phụ nhân",
    "đàn bà xấu",
    "phụ nữ xấu",
    "chữa khỏi bệnh",
    "đoán bệnh chắc chắn",
    "thay thế bác sĩ",
    "cc-by-nc",
    "zone_b",
)


def _u16_slice(text: str, start: int, end: int) -> str:
    """Cắt chuỗi theo chỉ số UTF-16 code unit giống dữ liệu nguồn wikisource W06."""
    return text.encode("utf-16-le")[start * 2 : end * 2].decode("utf-16-le")


def _load_w06_monographs() -> list[dict]:
    pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    return [m for m in pack["monographs"] if W06_ORDER_REF in str(m.get("source_note_vi") or "")]


def _walk_vi_fields(obj, path: str = ""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            full = f"{path}.{k}" if path else k
            if k.endswith("_vi") and isinstance(v, str):
                yield full, v
            else:
                yield from _walk_vi_fields(v, full)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_vi_fields(v, f"{path}[{i}]")


def test_utf16_le_slicing_tranh_lech_non_bmp_tang_thu_noi_thien():
    # Mô phỏng đúng 2 ký tự ngoài BMP của 葬書/內篇: U+29C7F và U+29CB8
    prefix = "甲" * 1288
    sample = prefix + "\U00029C7F乙\U00029CB8丙丁戊己"
    assert len(sample.encode("utf-16-le")) // 2 == len(sample) + 2
    # Sau 2 surrogate pair, chỉ số UTF-16 1293..1296 ứng với '丙丁戊'
    assert _u16_slice(sample, 1293, 1296) == "丙丁戊"
    # Cắt bằng code point thông thường sẽ lệch đúng 2 ký tự!
    assert sample[1293:1296] != "丙丁戊"


def test_w06_quy_mo_ban_quyen_va_78_trich_dan_nguyen_van():
    w06_monos = _load_w06_monographs()
    assert len(w06_monos) == 21
    assert Counter(m["school"] for m in w06_monos) == {
        "dong_y_van_khi": 7,
        "phong_thuy": 7,
        "nhan_tuong_hoc": 7,
    }

    lex_by_school: Counter[str] = Counter()
    quote_slots: list[tuple[str, str]] = []
    seen_revs: set[str] = set()

    for mono in w06_monos:
        assert mono["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert str(mono["primary_source_url"]).startswith("https://zh.wikisource.org/")
        assert "utf16_code_unit_index" in mono["source_note_vi"]

        # Kiểm SHA-256 nguồn khớp tuyệt đối bảng ghim manifest
        m_rev = re.search(r"revid=(\d+)", mono["source_note_vi"])
        m_sha = re.search(r"sha256=([0-9a-f]{64})", mono["source_note_vi"])
        assert m_rev and m_sha, f"Thiếu revid/sha256 trong {mono['slug']}"
        revid = m_rev.group(1)
        assert _PINNED_SOURCE_SHA256[revid] == m_sha.group(1), f"Lệch sha256 cho revid={revid}"
        seen_revs.add(revid)

        quote_slots.append((mono["cts_urn"], mono["source_quote_zh"]))
        assert mono["source_quote_zh"].strip()

        lex_rows = mono["lexicon_4col"]
        assert lex_rows, f"Thiếu lexicon_4col ở {mono['slug']}"
        for row in lex_rows:
            assert row.get("source_license_spdx") == "PUBLIC-DOMAIN"
            assert row.get("source_urn") and row.get("source_quote_zh")
            lex_by_school[mono["school"]] += 1
            quote_slots.append((row["source_urn"], row["source_quote_zh"]))

        rev_claims = [c for c in mono["discourse_claims"] if c["claim_type"] == "REVERSAL_BOUNDARY"]
        assert len(rev_claims) == 1
        assert rev_claims[0].get("source_urn") and rev_claims[0].get("source_quote_zh")
        quote_slots.append((rev_claims[0]["source_urn"], rev_claims[0]["source_quote_zh"]))

    assert seen_revs == set(_PINNED_SOURCE_SHA256.keys())
    assert dict(lex_by_school) == {
        "dong_y_van_khi": 12,
        "phong_thuy": 12,
        "nhan_tuong_hoc": 12,
    }
    # Đủ 78 vị trí trích dẫn (36 từ điển + 21 quy luật chính + 21 ngoại lệ; 74 cặp duy nhất)
    assert len(quote_slots) == 78
    assert len(set(quote_slots)) == 74
    # Mỗi trích dẫn đều có sha256 nội dung UTF-8 ổn định không rỗng
    assert all(len(hashlib.sha256(q.encode("utf-8")).hexdigest()) == 64 for _, q in quote_slots)


def test_w06_sach_cjk_khong_cat_cut_dao_duc_va_ghi_chu_hoc_thuat():
    w06_monos = _load_w06_monographs()
    thanh_nang_seen = False
    tam_tuong_seen = False
    tang_thu_noi_seen = False

    for mono in w06_monos:
        # 0 chữ Hán (CJK) trong mọi trường *_vi và 0 từ cấm định kiến/bản quyền
        for field_path, text in _walk_vi_fields(mono):
            assert not _CJK_RE.search(text), f"Rò chữ Hán tại {mono['slug']}.{field_path}: {text!r}"
            low = text.lower()
            for bad in _FORBIDDEN_PHRASES:
                assert bad not in low, f"Từ cấm {bad!r} tại {mono['slug']}.{field_path}"

        # 0 cắt cụt nhãn SVG ([:18] / [:20]) + SVG hợp lệ XML & không tím AI
        schema = mono["image_schema"]
        for node in schema["nodes"]:
            assert 0 < len(node["label_vi"]) <= 18, f"label_vi vượt 18 ký tự ở {mono['slug']}: {node['label_vi']!r}"
            assert 0 < len(node["role"]) <= 20, f"role vượt 20 ký tự ở {mono['slug']}: {node['role']!r}"
        svg = render_image_schema_svg(schema)
        ET.fromstring(svg)
        assert _sanitize_inline_svg(svg).startswith("<svg")
        low_svg = svg.lower()
        assert all(p not in low_svg for p in _FORBIDDEN_PURPLE)

        # Kiểm ranh giới nhận thức theo từng môn
        stop_line = mono["epistemic_stop_boundary_vi"]
        if mono["school"] == "dong_y_van_khi":
            assert "không thay thế chẩn đoán" in stop_line.lower()
        elif mono["school"] == "phong_thuy":
            assert "khảo sát địa chất" in stop_line.lower()
        elif mono["school"] == "nhan_tuong_hoc":
            assert mono.get("ethics_hierarchy") == "Hinh < Khi < Than < Tam"
            assert "Hình < Khí < Thần < Tâm" in stop_line
            assert "0 PII" in stop_line or "sinh trắc" in stop_line.lower()

        note = mono["source_note_vi"]
        if "revid=2531400" in note:
            thanh_nang_seen = True
            assert "templates=[]" in note and "PUBLIC-DOMAIN" in note
        if "revid=207991" in note:
            tam_tuong_seen = True
            assert "Trần Hy Di" in note and "niên đại còn tranh luận" in note
        if "revid=5945058" in note:
            tang_thu_noi_seen = True
            assert "U+29C7F" in note and "U+29CB8" in note and "nonBmpCount=2" in note

        # Kiểm đồ thị lập luận 0-LLM không có cạnh suy diễn
        dg = build_debate_graph(mono["slug"])
        assert dg is not None
        assert dg["is_commercial_clean"] is True
        assert dg["inferred_edges"] is False
        assert len(dg["claims"]) == 4
        assert len(dg["edges"]) == 2

    assert thanh_nang_seen and tam_tuong_seen and tang_thu_noi_seen


def test_w06_tich_hop_search_lexicon_560_va_ratchet_strict():
    # Mốc W06 gốc: 525 mục W00..W05 + 36 mục W06 - 1 mục gộp trùng (剝換) = 560 mục;
    # cho phép kho mở rộng về sau (>= 560) nhưng phải nhất quán tuyệt đối total == total_corpus == unique.
    res = search_lexicon_4col(limit=100, offset=0)
    assert res["total_corpus"] >= 560
    assert res["total"] == res["total_corpus"]

    all_keys: dict[tuple[str, str, str], dict] = {}
    for off in range(0, res["total"], 100):
        page = search_lexicon_4col(limit=100, offset=off)
        for it in page["items"]:
            assert it["source_license_spdx"] == "PUBLIC-DOMAIN"
            key = (it["han_co"].strip(), _fold_vi(it["viet_han_viet"]), _fold_vi(it["school"]))
            all_keys[key] = it
    assert len(all_keys) == res["total_corpus"]

    # Đảm bảo toàn bộ 36 mục từ điển W06 đều tra cứu được qua search_lexicon_4col
    w06_monos = _load_w06_monographs()
    for mono in w06_monos:
        for row in mono["lexicon_4col"]:
            key = (row["han_co"].strip(), _fold_vi(row["viet_han_viet"]), _fold_vi(mono["school"]))
            assert key in all_keys, f"Không tìm thấy mục W06 trong search_lexicon_4col: {key}"

    # Xác nhận Bác hoán (剝換) được hợp nhất sạch giữa W04 và W06
    bh = all_keys[("剝換", "bac hoan", "phong_thuy")]
    assert "phong-thuy-ham-long-kinh-binh-duong-bac-hoan" in bh["monograph_slugs"]
    assert "phong-thuy-ham-long-kinh-binh-dia-mac-van-tung" in bh["monograph_slugs"]

    # Xác nhận ratchet strict ĐẠT, không tụt dưới mốc W06 (135 chuyên khảo / 197 thẻ / 12 phái)
    monos = get_merged_monographs()
    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["monographs_total"] == len(monos) >= 135
    assert report["diamond_monographs_count"] == report["monographs_total"]
    assert report["published_cards_count"] >= 197
    assert report["grounded_schools_count"] == 12


def test_w06_63_compiled_rule_cards_complete_44_monographs():
    doc = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    all_cards = doc.get("rule_cards") or []
    assert len(all_cards) >= 96

    by_slug: dict[str, list[dict]] = {}
    seen_ids: set[str] = set()
    w06_quotes: set[str] = set()
    w06_count = 0

    for card in all_cards:
        cid = card["card_id"]
        assert cid not in seen_ids, cid
        seen_ids.add(cid)
        by_slug.setdefault(card["monograph_slug"], []).append(card)
        if not cid.startswith("card-w06-"):
            continue
        w06_count += 1
        assert card["source_license_spdx"] == "PUBLIC-DOMAIN", cid
        assert card["exact_span_verified"] is True, cid
        assert card["status"] == "published", cid
        assert card["when_ast"] != {"op": "HAS_KEY", "field": "school_active"}, cid
        q_norm = re.sub(r"\s+", "", str(card.get("source_quote_zh") or ""))
        assert len(q_norm) >= 4 and q_norm not in w06_quotes, cid
        w06_quotes.add(q_norm)
        for field in ("primary_statement_vi", "reversed_statement_vi", "why_root_vi"):
            txt = str(card.get(field) or "")
            assert txt.strip() and not _CJK_RE.search(txt), (cid, field)
        for sc in card.get("demo_scenarios") or []:
            routed = route_progressive_reading(card["school"], sc["facts"], [card], is_paid_reading=True)
            assert routed["tier"] == "TIER_1_12STRATA", (cid, sc["id"])
            assert bool(routed["tier1_cards"][0]["is_reversed"]) == bool(sc["expect_reversed"]), (cid, sc["id"])

    assert w06_count >= 63
    w06_slugs = {m["slug"] for m in _load_w06_monographs()}
    for slug in w06_slugs:
        assert len(by_slug.get(slug) or []) >= 3, f"Chuyên khảo W06 thiếu >= 3 thẻ AST: {slug}"
    for mono in doc["monographs"]:
        assert len(by_slug.get(mono["slug"]) or []) >= 1, f"Thiếu thẻ AST cho {mono['slug']}"
