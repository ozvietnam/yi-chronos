# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-324 (P2 + P3):
1. `api/wiki_strata12.py`: làm sạch tên tệp `.py`/`.md`/`.json`/`.sqlite3`, `urn:yi:repo:`, `scripts/`/`docs/`,
   `_CAP_*`, tên hàm/biến nội bộ Python, `trả None`, `p_Fisher`/`p_Bonf`/`Bonferroni`/`AUROC`/`MDE=`,
   `cts_urn`/`source_quote_zh`/`card_id`/`utf16_code_unit_index`/`Z_12`/`Z_5`/`so-lieu-*`,
   và cụm vỡ (`Đông Y đợt biên soạn Nội Kinh`, `:L10-L15`, `vòng vòng 12 chi`, `trong engine.`,
   `nhóm nghiên cứu Bát Tự &.`, `tại kho đối chiếu nội bộ` bị thay nhầm ở `hiện tại.`/`nội tại.`).
   Kiểm trực tiếp overview + 4 chuyên khảo mẫu (quét toàn bộ 286 chuyên khảo chạy lúc audit).
2. `engine/yi_wiki/store.py` + `api/main.py`: dọn 4 concept `Hoàng Tuấn` (`9148`, `9149`, `9150`, `9152`)
   và giữ round-trip `/api/yi-wiki/concepts/by-name` cho đủ cả 4 concept.
3. Kiểm thời gian tuyến tính `O(n)` trên chuỗi 40.000 ký tự (chống ReDoS Python/JS).
"""
from __future__ import annotations

import re
import time

from api.wiki_strata12 import _clean_public_overview_text
from engine.yi_wiki.store import filter_public_concepts, resolve_public_concept_name

_LEAK_RE = re.compile(
    r"([a-z0-9_-]+\.(?:py|md|json|sqlite3?)\b|_CAP_[A-Z_]+|urn:yi:repo:|scripts/[a-z0-9_/.-]+|"
    r"docs/[a-z0-9_/.-]+|\bcts_urn\b|\bsource_quote_zh\b|\bmetaphor_not_proof\b|trả None|"
    r"\bp_Fisher\b|\bp_Bonf\b|\bBonferroni\b|\bAUROC\b|\bMDE=|\bcast_ha_lac\b|\bcast_luc_hao\b|"
    r"\bqm_cast\b|\blap_thiet_ban_so\b|\btinh_thai_at_nien_gia\b|\bodd_numbers\b|\beven_numbers\b|"
    r"\btien_reduced\b|\bso_khac_8x12\b|\btieu_khac_10x12\b|\bkhop_la\b|\bbat_dong_mau_canh_nham\b|"
    r"\baudit_6_schools_lab\b|\butf16_code_unit_index\b|\bprimary_source_url\b|\bcard_id\b|"
    r"\bZ_12\b|\bZ_5\b|so-lieu-[a-z0-9-]+|đợt biên soạn Nội Kinh|"
    r":L\d+(?:-L\d+)?|vòng vòng 12 chi|trong engine\.|bản engine hiện ghi rõ|"
    r"nhóm nghiên cứu Bát Tự &\.|bất đồng mẫu Canh/Nhâm=true|5 bảng PHAI|"
    r"Kiểm tra bằng\s+và|theo\s+và\s+hồ sơ|qua\s+và\s+hồ sơ|"
    r"hiện tại kho đối chiếu nội bộ|nội tại kho đối chiếu nội bộ|\bma=\d+|"
    r"Vòng vòng ngũ hành|Trích trực tiếp từ và \(TN21|đợt biên soạn \)|pytest 24/24 EXIT=0)",
    re.IGNORECASE,
)


def test_clean_public_overview_text_removes_all_324_tokens() -> None:
    samples = [
        "Kiểm khop_la.py, tu_hoa_phai.py, nam_que.py, _CAP_DONG_CUNG, _cap_bach.",
        "Hàm tinh_thai_at_nien_gia, cast_ha_lac, cast_luc_hao, qm_cast, lap_thiet_ban_so.",
        "Biến odd_numbers, even_numbers, tien_reduced, so_khac_8x12, tieu_khac_10x12.",
        "Cảnh báo metaphor_not_proof, trả None, p_Fisher, p_Bonf, Bonferroni, AUROC, MDE=0.3.",
        "Tại urn:yi:repo:docs/design/TU-HOA-THEO-SACH.md:L21-L55 và scripts/audit_6_schools_lab/kiem_chung_6_mon.py.",
        "Tệp lẻ so-hoa.py:L10-L15 và do_sang_toan_thu_zh.json, so-di-ban-toan-thu-101.json, toan_thu_q3.json, tan_bien_cung.json, wiki.sqlite3.",
        "Giữ slug, cts_urn, source_quote_zh, utf16_code_unit_index, primary_source_url, card_id, Z_12, Z_5, so-lieu-dot-6.",
        "Nguyên tắc bat_dong_mau_canh_nham=true và AGENTS.md và Đông Y W01 Nội Kinh.",
        "Giữ nguyên tiền đề hiện tại. Củng cố nội tại. Kiểm tra trực tiếp tại.",
    ]
    for s in samples:
        cleaned = _clean_public_overview_text(s)
        assert not _LEAK_RE.search(cleaned), (s, cleaned)
    assert "hiện tại." in _clean_public_overview_text("Về tiền đề hiện tại.")
    assert "nội tại." in _clean_public_overview_text("Củng cố nội tại.")
    assert "tại kho đối chiếu nội bộ." in _clean_public_overview_text("Kiểm toán trực tiếp tại.")
    assert "tài liệu" not in _clean_public_overview_text("Sổ so-di-ban-toan-thu-101.json").lower() or "101 ca" in _clean_public_overview_text("Sổ so-di-ban-toan-thu-101.json")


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
        "tu-vi-di-ban-dao-cuc-toan-thu",
        "tu-vi-hoa-linh-tam-phai-da-thanh",
        "tu-vi-khong-vong-hai-chieu-tuan-triet",
        "ta-cuu-cung-va-luu-thai-at",
        "bat-tu-thuc-chung-tn1-tn11",
    ):
        _check(c.get(f"/api/wiki-12-tang/monographs/{slug}").json(), slug)


def test_hoang_tuan_4_concepts_redacted_and_roundtrip() -> None:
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
            "concept_id": 9149,
            "school": "tuong-so-khoa-hoc",
            "canonical_vi": "Cụm từ biểu tượng Hà Lạc — Hoàng Tuấn dataset",
            "short_note": "Cụm từ Hán-Việt.",
            "thuan_viet_giai": "Bộ sưu tập cụm từ Hà Lạc.",
            "tags_json": '["ha-lac", "hoang-tuan", "dataset"]',
        },
        {
            "concept_id": 9150,
            "school": "tuong-so-khoa-hoc",
            "canonical_vi": "Số Mùa cụ thể — Hoàng Tuấn (Xuân Phân/Hạ Chí/Thu Phân/Đông Chí)",
            "short_note": "Bảng số mùa.",
            "thuan_viet_giai": "mà Hoàng Tuấn dùng khi tính quẻ Hà Lạc: ví dụ Hạ Chí.",
            "tags_json": '["ha-lac", "hoang-tuan", "tiet-khi"]',
        },
        {
            "concept_id": 9152,
            "school": "tuong-so-khoa-hoc",
            "canonical_vi": "ĐỨC NĂNG THẮNG SỐ — Hoàng Tuấn p37",
            "short_note": "**Đức năng thắng số** — câu cổ nhân, Hoàng Tuấn trích p37: tự định đoạt.",
            "thuan_viet_giai": "Số chỉ hướng.",
            "tags_json": '["cross", "hoang-tuan"]',
        },
    ]
    out = filter_public_concepts(rows)
    assert len(out) == 4
    for orig, item in zip(rows, out):
        blob = repr(item).lower()
        assert "hoàng tuấn" not in blob, item
        assert "hoang-tuan" not in blob, item
        assert "p37" not in blob, item
        assert "câu cổ nhân, Trích cổ văn:" not in str(item.get("short_note") or ""), item
        assert resolve_public_concept_name(item["canonical_vi"]) == orig["canonical_vi"], (
            item["canonical_vi"],
            orig["canonical_vi"],
        )


def test_clean_overview_linear_40k() -> None:
    for s in (
        " " * 40000 + "khop_la.py",
        "scripts/" + "a" * 40000,
        "urn:yi:repo:" + " " * 40000 + "x",
        "a-" * 20000 + "!",
        "so-lieu-" + "a-" * 20000 + "!",
        "urn:yi:repo:" + "a/" * 20000 + "!",
    ):
        t0 = time.perf_counter()
        _clean_public_overview_text(s)
        dt = time.perf_counter() - t0
        assert dt < 0.1, (s[:30], dt)
