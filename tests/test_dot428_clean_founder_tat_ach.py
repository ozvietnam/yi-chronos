"""Kiểm thử gỡ nốt vết Founder / 'đứt gân' / 'bệnh HUNG' trong tat_ach, tang_phu_chan_doan & benh_tat_ttt (Đợt 428)."""
from __future__ import annotations

import json
from pathlib import Path

from engine.dong_y.benh_tat_ttt import analyze_benh_tat_ttt, render_benh_tat_ttt_markdown
from engine.dong_y.tang_phu_chan_doan import QUE_TANG_PHU
from engine.ha_lac.tat_ach import HAO_NGUYEN_DUONG_HEALTH, TRIGRAM_TANG_PHU

_ROOT = Path(__file__).resolve().parents[1]


def test_no_founder_comments_in_cleaned_dong_y_and_ha_lac_modules() -> None:
    for rel in (
        "engine/dong_y/benh_tat_ttt.py",
        "engine/dong_y/tang_phu_chan_doan.py",
        "engine/ha_lac/tat_ach.py",
    ):
        txt = (_ROOT / rel).read_text(encoding="utf-8")
        assert "founder" not in txt.lower(), rel


def test_no_personal_injury_or_fear_labels_in_chan_and_markdown() -> None:
    for obj in (QUE_TANG_PHU["Chấn"], TRIGRAM_TANG_PHU["Chấn"], HAO_NGUYEN_DUONG_HEALTH[5]):
        s = json.dumps(obj, ensure_ascii=False).lower()
        assert "đứt gân" not in s
        assert "dưỡng cổ vai gáy:" not in s

    res = analyze_benh_tat_ttt("mộc", ["kim"])
    md = render_benh_tat_ttt_markdown(res)
    for bad in ("bệnh HUNG", "Bệnh HUNG", "bệnh NHẸ", "Bệnh NHẸ", "kỳ thần"):
        assert bad not in md, bad
        assert bad not in res.tong_quat, bad
