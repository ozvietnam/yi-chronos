"""Khóa tái lập Đợt 51: kiểm toán liên tệp Q4 Chiếu Đởm Kinh & Nhập Cốt Tiên Kinh."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = ROOT / "scripts" / "tu_vi_lab" / "kiem_chung_dot_51_chieu_dom_nhap_cot.py"
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-51-chieu-dom-nhap-cot.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "29-KIEM-TOAN-Q4-CHIEU-DOM-KINH-VA-NHAP-COT-TIEN-KINH.md"


def _load_mod():
    spec = importlib.util.spec_from_file_location("kiem_chung_dot_51", SCRIPT_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_dot51_json_matches_live_recompute() -> None:
    fresh = _load_mod().build_report()
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert fresh == saved


def test_dot51_counts_and_doc_sync() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    p18, c, cc, nc = data["phi_tinh_18"], data["cung_10_rules"], data["cach_cuc_6"], data["nhap_cot_18"]

    assert p18["duong_count"] == 9 and p18["am_count"] == 9
    assert c["palace_count"] == 10
    assert c["missing_standard_palaces"] == ["Mệnh", "Tài Bạch"]
    assert c["total_raw_rows"] == 203
    assert c["noise_rows_total"] == 18
    assert c["noise_rows_inside_spillover"] == 2
    assert c["tu_vi_spillover_rows"] == 20
    assert c["pure_palace_content_rows"] == 167
    assert c["page_min"] == 279 and c["page_max"] == 286
    assert c["empty_hv"] == 0 and c["empty_lg"] == 0 and c["dup_page_line_count"] == 0
    assert c["by_palace"]["Tướng Mạo"]["raw_count"] == 38
    assert c["by_palace"]["Tướng Mạo"]["tu_vi_spillover_count"] == 20
    assert c["by_palace"]["Tướng Mạo"]["content_non_spill_non_noise"] == 12
    assert c["by_palace"]["Huynh Đệ"]["content_non_spill_non_noise"] == 32
    assert c["by_palace"]["Điền Trạch"]["content_non_spill_non_noise"] == 6

    assert cc["count"] == 6 and cc["empty_fields"] == 0
    assert nc["per_star_count"] == 18 and nc["combination_rules_count"] == 4
    assert nc["category_counts"] == {"cát": 3, "dương": 5, "hung": 7, "âm": 3}
    assert nc["cat_tinh_classification_count"] == 11
    assert nc["cat_tinh_classification_extra_star"] == "Nhật (Thái Dương)"
    assert nc["unmatched_cd18_tokens"] == []
    assert nc["ambiguous_cd18_tokens"] == {
        "Khố": ["Khố Quán", "Thiên Khốc", "Thiên Khố"],
        "Quán": ["Khố Quán", "Thiên Quán"],
    }

    doc = DOC_PATH.read_text(encoding="utf-8")
    for tok in (
        "203", "167", "18", "20", "32", "12", "Phụ Mẫu",
        "279–286", "Tướng Mạo", "Điền Trạch", "Phúc Lộc", "Khố Quán",
        "Thiên Khốc", "Nhật (Thái Dương)", "chứa chuỗi con ký tự",
    ):
        assert tok in doc, f"Missing {tok!r} in monograph 29"
