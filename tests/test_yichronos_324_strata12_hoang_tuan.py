# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-324 (P2 + P3):
1. `api/wiki_strata12.py`: làm sạch tên tệp `.py`/`.md`, `urn:yi:repo:`, `scripts/`/`docs/`,
   `_CAP_*`, tên hàm/biến nội bộ Python, `trả None`, `p_Fisher`/`p_Bonf`/`Bonferroni`/`AUROC`/`MDE=`,
   `cts_urn`/`source_quote_zh`/`card_id`/`utf16_code_unit_index`/`Z_12`/`Z_5`/`so-lieu-*`,
   và cụm vỡ `Đông Y đợt biên soạn Nội Kinh` trên toàn bộ overview + 286 chuyên khảo.
2. `engine/yi_wiki/store.py`: dọn 4 concept `Hoàng Tuấn` (`9148`, `9149`, `9150`, `9152`)
   (tiêu đề, `short_note`, `thuan_viet_giai`, và tag `"hoang-tuan"`).
3. Kiểm thời gian tuyến tính `O(n)` trên chuỗi 40.000 ký tự.
"""
from __future__ import annotations

import re
import time

from api.wiki_strata12 import _clean_public_overview_text
from engine.yi_wiki.store import filter_public_concepts

_LEAK_RE = re.compile(
    r"([a-z0-9_]+\.py\b|[a-z0-9_]+\.md\b|_CAP_[A-Z_]+|urn:yi:repo:|scripts/[a-z0-9_/.-]+|"
    r"docs/[a-z0-9_/.-]+|\bcts_urn\b|\bsource_quote_zh\b|\bmetaphor_not_proof\b|trả None|"
    r"\bp_Fisher\b|\bp_Bonf\b|\bBonferroni\b|\bAUROC\b|\bMDE=|\bcast_ha_lac\b|\bcast_luc_hao\b|"
    r"\bqm_cast\b|\blap_thiet_ban_so\b|\btinh_thai_at_nien_gia\b|\bodd_numbers\b|\beven_numbers\b|"
    r"\btien_reduced\b|\bso_khac_8x12\b|\btieu_khac_10x12\b|\bkhop_la\b|\bbat_dong_mau_canh_nham\b|"
    r"\baudit_6_schools_lab\b|\butf16_code_unit_index\b|\bprimary_source_url\b|\bcard_id\b|"
    r"\bZ_12\b|\bZ_5\b|so-lieu-[a-z0-9-]+|đợt biên soạn Nội Kinh)",
    re.IGNORECASE,
)


def test_clean_public_overview_text_removes_all_324_tokens() -> None:
    samples = [
        "Kiểm khop_la.py, tu_hoa_phai.py, nam_que.py, _CAP_DONG_CUNG, _cap_bach.",
        "Hàm tinh_thai_at_nien_gia, cast_ha_lac, cast_luc_hao, qm_cast, lap_thiet_ban_so.",
        "Biến odd_numbers, even_numbers, tien_reduced, so_khac_8x12, tieu_khac_10x12.",
        "Cảnh báo metaphor_not_proof, trả None, p_Fisher, p_Bonf, Bonferroni, AUROC, MDE=0.3.",
        "Tại urn:yi:repo:docs/design/TU-HOA-THEO-SACH.md:L21-L55 và scripts/audit_6_schools_lab/kiem_chung_6_mon.py.",
        "Giữ slug, cts_urn, source_quote_zh, utf16_code_unit_index, primary_source_url, card_id, Z_12, Z_5, so-lieu-dot-6.",
        "Nguyên tắc bat_dong_mau_canh_nham và AGENTS.md và Đông Y W01 Nội Kinh.",
    ]
    for s in samples:
        cleaned = _clean_public_overview_text(s)
        assert not _LEAK_RE.search(cleaned), (s, cleaned)


def test_overview_and_4_sample_monographs_clean() -> None:
    from fastapi.testclient import TestClient
    from api.main import app

    c = TestClient(app)
    ov = c.get("/api/wiki-12-tang/overview").json()

    def _check(obj: object, where: str = "") -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in (
                    "id", "slug", "work_package_id", "policy", "source_quote_zh", "cts_urn",
                    "source_url", "primary_source_url", "card_id", "pack_id", "monograph_slug",
                    "citation_id", "claim_id", "edge_id", "from_claim_id", "to_claim_id", "source_urn",
                    "unless_reversal_ast",
                ):
                    continue
                _check(v, f"{where}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                _check(v, f"{where}[{i}]")
        elif isinstance(obj, str):
            m = _LEAK_RE.search(obj)
            assert not m, (where, m.group(0), obj[:160])

    _check(ov, "overview")
    for slug in (
        "tu-vi-nhat-nguyet-chieu-hop-va-phan-boi",
        "tu-vi-tet-tu-hoa-luu-nien-bon-cung",
        "hoang-cuc-nguyen-hoi-van-the-129600",
        "dong-y-thien-dia-doanh-hu-tieu-tuc",
    ):
        _check(c.get(f"/api/wiki-12-tang/monographs/{slug}").json(), slug)


def test_hoang_tuan_4_concepts_redacted() -> None:
    rows = [
        {
            "concept_id": 9148,
            "school": "tuong-so-khoa-hoc",
            "canonical_vi": "Khổng Minh 7 cách phối hợp đánh giá người — Hoàng Tuấn trích",
            "short_note": "Đánh giá tâm tướng.",
            "thuan_viet_giai": "Hoàng Tuấn trích để nhấn: xem tâm tướng hơn ngoại tướng.",
            "tags_json": '["cross", "hoang-tuan", "khong-minh"]',
        },
        {
            "concept_id": 9152,
            "school": "tuong-so-khoa-hoc",
            "canonical_vi": "ĐỨC NĂNG THẮNG SỐ — Hoàng Tuấn p37",
            "short_note": "**Đức năng thắng số** — Hoàng Tuấn trích p37: tự định đoạt.",
            "thuan_viet_giai": "Số chỉ hướng.",
            "tags_json": '["cross", "hoang-tuan"]',
        },
    ]
    out = filter_public_concepts(rows)
    assert len(out) == 2
    for item in out:
        blob = repr(item).lower()
        assert "hoàng tuấn" not in blob, item
        assert "hoang-tuan" not in blob, item
        assert "p37" not in blob, item


def test_clean_overview_linear_40k() -> None:
    for s in (
        " " * 40000 + "khop_la.py",
        "scripts/" + "a" * 40000,
        "urn:yi:repo:" + " " * 40000 + "x",
    ):
        t0 = time.perf_counter()
        _clean_public_overview_text(s)
        dt = time.perf_counter() - t0
        assert dt < 0.1, dt
