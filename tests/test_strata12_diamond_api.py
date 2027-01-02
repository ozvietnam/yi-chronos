# -*- coding: utf-8 -*-
"""Kiểm thử Mũi Khoan Kim Cương (Lát 2): gói JSON 12 tầng, API công khai, nối lá số thật & cổng giữ đích."""
from __future__ import annotations

import sqlite3
import subprocess
import sys

from fastapi.testclient import TestClient

from api.main import app
from engine.ai import la_cho_sage as S
from engine.yi_wiki.strata12 import init_strata12_schema
from engine.yi_wiki.strata12_grounding import build_strata12_grounding_block
from engine.yi_wiki.strata12_packs import (
    get_merged_monographs,
    get_monograph_detail,
    load_all_published_cards,
    sync_all_to_sqlite,
)
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs


def test_strata12_ratchet_strict_va_5_goi_w_strata():
    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["packs_count"] >= 3
    assert report["diamond_monographs_count"] >= 4
    assert report["grounded_schools_count"] == 12
    assert len(report["work_packages"]) == 5
    assert report["current_metrics"]["pinned_coverage_pct"] == 100.0
    assert report["current_metrics"]["unpinned_leak_pct"] == 0.0
    assert report["current_metrics"]["cross_school_leak_pct"] == 0.0
    proc = subprocess.run(
        [sys.executable, "-m", "engine.yi_wiki.strata12_ratchet", "--strict"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_strata12_ratchet_bat_that_the_chua_pin(tmp_path):
    import json
    bad = {
        "pack_id": "bad_pack",
        "rule_cards": [
            {
                "card_id": "bad-unpinned",
                "monograph_slug": "bat-tu-trung-hoa-va-dao-chieu-80",
                "school": "bat_tu",
                "when_ast": {"op": "HAS_KEY", "field": "school_active"},
                "primary_statement_vi": "bad",
                "why_root_vi": "bad",
                "source_license_spdx": "PUBLIC-DOMAIN",
                "exact_span_verified": False,
                "status": "published",
                "demo_scenarios": [],
            }
        ],
    }
    (tmp_path / "bad.json").write_text(json.dumps(bad), encoding="utf-8")
    report = audit_strata12_packs(tmp_path)
    assert report["ok"] is False
    assert report["current_metrics"]["unpinned_leak_pct"] > 0.0


def test_sync_all_to_sqlite_ghi_du_6_bang():
    conn = sqlite3.connect(":memory:")
    try:
        init_strata12_schema(conn)
        counts = sync_all_to_sqlite(conn, now=1766931000)
        assert counts["roots"] == 7
        assert counts["monographs"] >= 12
        assert counts["discourse_claims"] >= 18
        assert counts["discourse_edges"] >= 10
        assert counts["image_schemas"] >= 4
        assert counts["rule_cards"] >= 12
        # Chạy lặp lại phải idempotent
        counts2 = sync_all_to_sqlite(conn, now=1766931001)
        assert counts2 == counts
    finally:
        conn.close()


def test_api_wiki_12_tang_3_endpoints_cong_khai():
    client = TestClient(app)

    r_ov = client.get("/api/wiki-12-tang/overview")
    assert r_ov.status_code == 200
    ov = r_ov.json()
    assert len(ov["axes"]) == 3
    assert sum(len(a["schools"]) for a in ov["axes"]) == 12
    assert ov["metrics"]["ratchet_ok"] is True
    assert ov["metrics"]["diamond_monographs_count"] >= 4
    assert len(ov["work_packages"]) == 5
    ov_text = str(ov)
    for tok in ("owner_hint", "target_file", "Đội Thợ", "yi-bat-tu", "yi-tu-vi", "engine/yi_wiki/packs/"):
        assert tok not in ov_text, f"overview còn lộ {tok!r}"
    import re as _re
    assert not _re.search(r"\bADR-\d+\b", ov_text), "overview còn lộ mã ADR-xxxx"

    r_det = client.get("/api/wiki-12-tang/monographs/bat-tu-trung-hoa-va-dao-chieu-80")
    assert r_det.status_code == 200
    det = r_det.json()
    assert det["is_diamond_complete"] is True
    assert len(det["lexicon_4col"]) >= 3
    assert len(det["rhetoric_unpacking"]) >= 2
    assert len(det["cross_school_projections"]) == 12
    assert "<svg" in det["rendered_svg"]

    assert client.get("/api/wiki-12-tang/monographs/khong-ton-tai").status_code == 404

    r_52 = client.post(
        "/api/wiki-12-tang/simulate-route",
        json={"school": "bat_tu", "facts": {"school_active": True, "self_party_pct": 52}},
    )
    assert r_52.status_code == 200
    d52 = r_52.json()
    assert d52["tier"] == "Bậc 1 · Đã đi đủ 12 tầng"
    assert d52["tier1_cards"][0]["is_reversed"] is False
    assert d52["retired_atom_ids"] == ["legacy-battu-cuong-nhuoc-01"]

    r_85 = client.post(
        "/api/wiki-12-tang/simulate-route",
        json={"school": "bat_tu", "facts": {"school_active": True, "self_party_pct": 85}},
    )
    assert r_85.status_code == 200
    d85 = r_85.json()
    assert d85["tier1_cards"][0]["is_reversed"] is True
    assert "KHÔNG tự ý đổi dụng thần" in d85["tier1_cards"][0]["active_statement_vi"]

    assert client.post("/api/wiki-12-tang/simulate-route", json={"school": "la", "facts": {}}).status_code == 404
    too_many = {f"k{i}": i for i in range(25)}
    assert client.post("/api/wiki-12-tang/simulate-route", json={"school": "bat_tu", "facts": too_many}).status_code == 400


def test_bat_tu_la_so_that_duong_do_vuong_80_kich_hoat_dao_chieu():
    fake_chart = {
        "gender": "nam",
        "bat_tu": {
            "tu_tru": {
                "pillars": {
                    "year": {"stem": "Canh", "branch": "Ngọ", "stem_element": "Kim", "branch_element": "Hỏa", "stem_thap_than": "Thực Thần", "hidden_stems_with_thap_than": []},
                    "month": {"stem": "Mậu", "branch": "Thân", "stem_element": "Thổ", "branch_element": "Kim", "stem_thap_than": "Tỷ Kiên", "hidden_stems_with_thap_than": []},
                    "day": {"stem": "Mậu", "branch": "Tuất", "stem_element": "Thổ", "branch_element": "Thổ", "stem_thap_than": "", "hidden_stems_with_thap_than": []},
                    "hour": {"stem": "Bính", "branch": "Thìn", "stem_element": "Hỏa", "branch_element": "Thổ", "stem_thap_than": "Thiên Ấn", "hidden_stems_with_thap_than": []},
                }
            },
            "ngu_hanh": {
                "counts": {"Thổ": 6, "Hỏa": 2},
                "day_master_assessment": {
                    "day_master_element": "Thổ",
                    "strength_label": "Vượng",
                    "do_vuong": {"ty_le_phe_minh": 84.5},
                },
            },
        },
    }
    txt = S._bat_tu(fake_chart, "Vận Bát Tự của tôi?")
    assert "Lưu ý nguyên lý cực biên (phe mình 84.5% >= 80%)" in txt
    assert "KHÔNG tự ý đổi dụng thần" in txt
    # Đảm bảo không lọt nhãn nhận diện của môn khác
    for foreign in ("12 cung", "Cung Mệnh theo Chiếu Đởm Kinh", "Quẻ Tiên thiên"):
        assert foreign not in txt

    block = build_strata12_grounding_block("Bát Tự lá này đọc sao?", "bat_tu", chart_data=fake_chart)
    assert "Đảo chiều phi tuyến" in block and "80%" in block

    # Xác nhận sửa P2: từ khóa "thời tiết" không còn kéo câu dự báo thường vào Đông Y
    assert build_strata12_grounding_block("Thời tiết Đà Nẵng mai thế nào?", "dong_y_van_khi") == ""
    assert len(get_merged_monographs()) >= 12
    assert get_monograph_detail("nhan-tuong-tam-tuong-va-hinh-khi-than") is not None
    assert len(load_all_published_cards()) >= 12


def test_tu_vi_grounding_keyword_va_w05_100_phan_tram_kim_cuong():
    from engine.yi_wiki.strata12_grounding import build_strata12_grounding_block
    from engine.yi_wiki.strata12_packs import get_merged_monographs
    from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

    tv_block = build_strata12_grounding_block("Hóa Kỵ xung cung Phu Thê thì đọc thế nào?", "tu_vi")
    assert tv_block and "TỬ VI" in tv_block
    # Không có chữ Hán thô trong khối bơm LLM (ADR-0044)
    import re
    assert not re.search(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]", tv_block)
    # Không rò sang môn khác và không kích hoạt câu hỏi đời thường chứa "độ sáng" / "độ sáng sao"
    assert build_strata12_grounding_block("Hóa Kỵ xung cung Phu Thê thì đọc thế nào?", "dong_y_van_khi") == ""
    assert build_strata12_grounding_block("Hóa Kỵ xung cung Phu Thê thì đọc thế nào?", "chu_dich") == ""
    assert build_strata12_grounding_block("Độ sáng màn hình máy tính làm mỏi mắt quá", "tu_vi") == ""
    assert build_strata12_grounding_block("Độ sáng sao màn hình và ánh sáng đèn phòng làm mỏi mắt", "tu_vi") == ""
    assert build_strata12_grounding_block("Vì sao hãm phanh gấp thế?", "tu_vi") == ""
    assert "PHONG THỦY" in build_strata12_grounding_block("Minh đường và hướng cửa nhà này thoáng không?", "phong_thuy")

    # Xác nhận W05 đã thay xong anchor tạm Đông Y và 100% chuyên khảo đạt chuẩn 12 tầng Kim Cương
    monos = get_merged_monographs()
    report = audit_strata12_packs()
    assert report["ok"] is True
    assert report["diamond_monographs_count"] == len(monos)
    tnow_monos = [m for m in monos if m.get("pack_id") == "pack_hien_truong_tnow"]
    assert tnow_monos and all(str(m.get("primary_source_url") or "").startswith("https://zh.wikisource.org/") for m in tnow_monos)
    titles_zh = {m.get("title_zh", "") for m in tnow_monos}
    assert any("黃帝內經・素問" in t for t in titles_zh)
    assert any("荀子・非相篇" in t for t in titles_zh)
    assert any("冰鑑" in t for t in titles_zh)
