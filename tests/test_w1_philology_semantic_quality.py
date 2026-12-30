# -*- coding: utf-8 -*-
"""Kiểm thử chất lượng ngữ nghĩa Đợt 1 (540 Bộ Thủ Thuyết Văn + 160 Hư Từ + 10 Sách PD)."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from engine.yi_wiki.classical_particles_160 import load_kinh_truyen_160_pack
from engine.yi_wiki.shuowen_15vols import search_shuowen

_REPO_ROOT = Path(__file__).resolve().parents[1]
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff]")

_W1_SLUGS = (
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


def test_shuowen_540_radicals_semantic_fidelity() -> None:
    doc = json.loads(
        (_REPO_ROOT / "engine" / "yi_wiki" / "data" / "shuowen_15_volumes_540_radicals.json").read_text(
            encoding="utf-8"
        )
    )
    rads = doc["radicals"]
    assert len(rads) == 540
    by_rad = {r["radical"]: r for r in rads}

    expected_hv = {
        "一部": "Nhất",
        "丄部": "Thượng",
        "艸部": "Thảo",
        "牛部": "Ngưu",
        "口部": "Khẩu",
        "卩部": "Tiết",
        "鼠部": "Thử",
        "𥄉部": "Kiêu",
        "糸部": "Mịch",
        "先部": "Tiên",
        "斗部": "Đẩu",
    }
    for rad, hv in expected_hv.items():
        assert by_rad[rad]["han_viet"] == hv, (rad, by_rad[rad]["han_viet"])

    assert search_shuowen(q="nguu")["radicals_total"] >= 1
    assert "giám đốc" not in by_rad["𥄉部"]["nghia_viet"].lower()

    hv_counts = Counter(r["han_viet"] for r in rads)
    assert max(hv_counts.values()) <= 4, hv_counts.most_common(5)

    nv_prefixes = Counter(r["nghia_viet"][:30] for r in rads)
    assert max(nv_prefixes.values()) == 1, nv_prefixes.most_common(3)

    for r in rads:
        nv = str(r.get("nghia_viet") or "").strip()
        assert len(nv) >= 6, r["radical"]
        assert "giám đốc" not in nv.lower(), r["radical"]
        assert "đại sinh" not in nv.lower(), r["radical"]
        assert not _CJK_RE.search(nv), (r["radical"], nv)
        assert not _CJK_RE.search(str(r.get("han_viet") or "")), r["radical"]


def test_kinh_truyen_160_particles_semantic_quality() -> None:
    pack = load_kinh_truyen_160_pack()
    particles = pack["particles"]
    assert len(particles) == 160
    by_order = {int(p["order"]): p for p in particles}

    assert by_order[154]["operator"] == "NEGATIVE_MODAL"
    assert by_order[159]["operator"] == "NEGATIVE_MODAL"
    assert by_order[100]["operator"] == "CONCESSIVE_PIVOT"
    assert by_order[19]["operator"] == "UNLESS_REVERSAL"
    assert by_order[102]["operator"] == "CAUSAL_INFERENCE"
    assert by_order[126]["operator"] == "UNIVERSAL_SCOPE"

    expected_hv = {
        9: "ư",
        10: "vu",
        13: "viết",
        72: "cố",
        73: "cố",
        111: "tác",
        123: "thùy",
        144: "thệ / phệ",
    }
    for ord_id, hv in expected_hv.items():
        assert by_order[ord_id]["han_viet"] == hv, (ord_id, by_order[ord_id]["han_viet"])

    for p in particles:
        gv = str(p.get("gloss_vi") or "").strip()
        ff = str(p.get("false_friend_vi") or "").strip()
        assert len(gv) >= 12, p["order"]
        assert "nghĩa tiếng việt" not in gv.lower(), p["order"]
        assert "bẫy dịch nhầm hiện đại" not in ff.lower(), p["order"]
        assert "''" not in ff, (p["order"], ff)


def test_w1_10_pd_books_clean_vietnamese() -> None:
    rb_dir = _REPO_ROOT / "data" / "restored_books"
    for slug in _W1_SLUGS:
        md = (rb_dir / slug / "content.md").read_text(encoding="utf-8")
        assert "Yang " not in md, slug
        assert "quước" not in md, slug
        for bad in ("t_now", "Iron Rule", "Zero-Storage", "PUBLIC-DOMAIN", "ADR-", "PII"):
            assert bad not in md, (slug, bad)
        manifest = json.loads((rb_dir / slug / "manifest.json").read_text(encoding="utf-8"))
        assert manifest.get("public_domain") is True
        assert manifest.get("source_license_spdx") == "PUBLIC-DOMAIN"
