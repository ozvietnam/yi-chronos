"""Khóa hồi quy Ca 364 ([364-TS-PDF-01]) & Ca 365 P3 (`4↔8 linked:`): kiểm đầu ra thật sau lọc công khai."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_ca364_than_so_runtime_outputs_clean() -> None:
    from engine.than_so.cast import cast_than_so
    from engine.than_so.public_clean import sanitize_than_so_obj
    from engine.than_so.report_html import chart_to_html
    from scripts import build_tet_2027_handbook as tet_script

    raw_meanings = json.loads((ROOT / "data/than_so/master/number_meanings.json").read_text(encoding="utf-8"))
    nums = raw_meanings["numbers"]
    assert nums["11"]["archetype_vi"] == "Bậc Trực Giác / Khải Thị (Số Chủ bậc 2)"
    assert nums["22"]["archetype_vi"] == "Bậc Kiến Tạo Vĩ Đại (Số Chủ bậc 4)"
    assert nums["33"]["archetype_vi"] == "Bậc Thầy Chữa Lành / Đạo Sư (Số Chủ bậc 6)"
    assert "điều mới nhận ra" in nums["7"]["practice_vi"]
    assert "Số Chủ" in nums["22"]["dong_dang"]
    meanings_blob = json.dumps(nums, ensure_ascii=False)
    for bad in ("Master of 2", "Master of 4", "Master of 6", "1 insight ngắn", "các master."):
        assert bad not in meanings_blob

    chart = cast_than_so(name="Nguyen Van An", birth_date="1990-11-23", target_year=2027)
    clean_chart = sanitize_than_so_obj(chart)
    disclaimer = clean_chart["deep_reading"]["disclaimer"]
    assert "YI MƯỢN" not in disclaimer
    assert "tài liệu cổ điển" not in disclaimer
    assert "Campbell" not in disclaimer and "Decoz" not in disclaimer
    assert "Phần Thần số học mượn khung đối chiếu tâm lý (Balliett, Cheiro, Pythagoras cổ điển) — " in disclaimer

    html_out = chart_to_html(chart)
    assert "YI MƯỢN" not in html_out
    assert "tài liệu cổ điển" not in html_out
    assert "Phần Thần số học mượn khung đối chiếu tâm lý (Balliett, Cheiro, Pythagoras cổ điển)" in html_out
    assert "Master of " not in html_out

    compat = json.loads((ROOT / "data/than_so/master/compatibility_matrix.json").read_text(encoding="utf-8"))
    pair_48 = sanitize_than_so_obj(compat["pairs"]["4-8"]) if "pairs" in compat else sanitize_than_so_obj(compat["4-8"])
    assert "4↔8 linked:" not in pair_48["cheiro_vi"]
    assert "4↔8 gắn kết:" in pair_48["cheiro_vi"]
    assert "four_eight_care" not in pair_48["cheiro_vi"]

    base_md, appendix_md = tet_script._split_base_and_appendix()
    merged = base_md + "\n" + appendix_md
    for bad in (
        "Đợt 7",
        "Đợt 9",
        "Đợt 10",
        "describe_compact",
        "string_values_only",
        "warning_gt_0_65",
        "varied_names",
        "0,9574",
        "0,9538",
        "0,7955",
        "0,5934",
    ):
        assert bad not in merged, f"Rò chuỗi cũ sau khi gỡ replace chết: {bad}"
