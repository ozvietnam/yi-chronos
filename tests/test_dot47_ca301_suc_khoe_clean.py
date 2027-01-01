# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 47 (vá Ca 301 — Sức khỏe Bát Tự × Đông Y):
Khóa sạch `Iron Rule`, `Day Master`, `paradigm`, `**` thừa trong chuỗi văn bản thuần
ở `suc_khoe_sau.py`, `lieu_phap_tuong_so.py` và `/api/dong-y/full` (`api/main.py`).
"""
from __future__ import annotations

from pathlib import Path

from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.suc_khoe_sau import analyze_suc_khoe_sau, render_suc_khoe_sau_markdown
from engine.dong_y.lieu_phap_tuong_so import tim_tuong_so

_ROOT = Path(__file__).resolve().parents[1]


def test_suc_khoe_sau_clean_for_customers() -> None:
    tu_tru = cast_bat_tu(
        birth_datetime_local="1990-03-15T08:20:00",
        gender="nữ",
        timezone="Asia/Ho_Chi_Minh",
    )["tu_tru"]
    for injury in ("đứt gân đầu gối", "xyz không khớp", ""):
        res = analyze_suc_khoe_sau(tu_tru, chan_thuong=injury, current_age=36)
        md = render_suc_khoe_sau_markdown(res)
        for plain in (res.overall_paradigm, res.iron_rule_note, res.dai_van_hoi_phuc):
            assert "**" not in plain, plain
            for bad in ("Iron Rule", "Day Master", "paradigm", "Engine ", "của Anh", "Anh hiện", "check Đại Vận", "input "):
                assert bad not in plain, (bad, plain)
        for bad in ("Iron Rule", "Day Master", "paradigm", "Anh chia sẻ", "Anh chưa nhập", "match keyword", "thông căn score", "sinh DM"):
            assert bad not in md, (bad, md)
        assert "Nguyên tắc đọc đồng dạng" in res.iron_rule_note
        assert "không thay thế chẩn đoán hay điều trị y khoa" in res.iron_rule_note.lower()
        assert isinstance(res.day_master_plain, dict)
        assert res.day_master_plain.get("tuong_thien_nhien")
        assert res.day_master_plain.get("tuong_doi_song_hien_dai")
        assert "Hình tượng đời thường:" in md
        for w in res.weakness_tang_list:
            assert isinstance(w.get("plain_dual"), dict)
            assert w["plain_dual"].get("when_low")
            assert w["plain_dual"]["when_low"] in md


def test_lieu_phap_tuong_so_warning_no_markdown_stars() -> None:
    ts = tim_tuong_so("đau đầu")
    assert "**" not in ts.iron_rule_warning
    assert "paradigm" not in ts.iron_rule_warning.lower()
    assert "Phương pháp cổ" in ts.iron_rule_warning


def test_api_dong_y_full_sources_clean() -> None:
    src = (_ROOT / "api/main.py").read_text(encoding="utf-8")
    assert "Hoàng Đế Nội Kinh (paradigm chung)" not in src
    assert "Engine YI-Chronos Bát Tự" not in src
    assert "Hoàng Đế Nội Kinh (hệ quy chiếu chung)" in src
