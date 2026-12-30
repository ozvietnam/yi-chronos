"""Khóa số liệu Đợt 37: đối chiếu Tứ Hóa trên 26 sách trong kho (so sánh trong bộ nhớ)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/tu_vi_lab/kiem_chung_dot_37_tu_hoa_26_sach.py"
OUT = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-37-tu-hoa-26-sach.json"


def test_dot37_reproducible_numbers() -> None:
    spec = importlib.util.spec_from_file_location("dot37_mod", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    actual = mod.build_report()
    committed_text = OUT.read_text(encoding="utf-8")
    assert json.dumps(actual, ensure_ascii=False, indent=2) + "\n" == committed_text

    assert actual["total_books"] == 26
    assert actual["full_table_books"] == 22
    assert actual["partial_only_books"] == 4
    assert actual["unanimous_stems"] == ["Giáp", "Ất", "Bính", "Đinh", "Kỷ", "Quý"]
    assert actual["split_stems"] == ["Mậu", "Canh", "Tân", "Nhâm"]

    assert [v["book_count"] for v in actual["by_stem"]["Mậu"]["variants"]] == [19, 1]
    assert [v["book_count"] for v in actual["by_stem"]["Canh"]["variants"]] == [13, 7, 1]
    assert [v["book_count"] for v in actual["by_stem"]["Tân"]["variants"]] == [16, 2, 1, 1]
    assert [v["book_count"] for v in actual["by_stem"]["Nhâm"]["variants"]] == [11, 10]
    # Kiểm chứng Toàn Thư Hán và Toàn Thư dịch ngược nhau ở can Canh
    canh = actual["by_stem"]["Canh"]["variants"]
    assert canh[0]["includes_toan_thu_dich"] and not canh[0]["includes_toan_thu_zh"]
    assert canh[1]["includes_toan_thu_zh"] and not canh[1]["includes_toan_thu_dich"]
