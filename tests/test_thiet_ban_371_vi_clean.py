# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy [371-TB-01]: bản dịch bổ sung Thiết Bản, sửa lỗi dịch/chính tả & dọn rác OCR hiển thị."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.thiet_ban.ban_dich import ap_dung_ban_dich, clean_display_zh


_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_OVR_PATH = Path(__file__).resolve().parents[1] / "engine/thiet_ban/ban_dich_bo_sung.json"


def test_ban_dich_bo_sung_371_clean_and_strict() -> None:
    data = json.loads(_OVR_PATH.read_text(encoding="utf-8"))
    assert len(data) >= 71
    for key, entry in data.items():
        corpus, seq_s = key.split(":", 1)
        seq_no = int(seq_s)
        zh_norm = entry["zh_norm"]
        vi = entry["vi"]
        assert not _CJK_RE.search(vi), f"Sót chữ Hán trong {key}: {vi}"
        assert ap_dung_ban_dich(seq_no, None, corpus=corpus, zh=zh_norm) == vi
        # Bảo toàn bất biến không ghi đè chéo bản in hoặc khi sai nguyên văn chữ Hán
        other_corpus = "thiet-ban-than-so-tujie" if corpus == "thiet-ban-than-so" else "thiet-ban-than-so"
        assert ap_dung_ban_dich(seq_no, "GOC", corpus=other_corpus, zh="KHAC") == "GOC"
        assert ap_dung_ban_dich(seq_no, "GOC", corpus=corpus, zh="SAI") == "GOC"

    # Kiểm riêng các ca lỗi dịch/chính tả/câu cứng được nêu trong Ca 371
    assert "Tam huynh đệ" not in data["thiet-ban-than-so:1483"]["vi"]
    assert "đáo thâu" not in data["thiet-ban-than-so:3023"]["vi"].lower()
    assert "tử ựu ương" not in data["thiet-ban-than-so:9718"]["vi"].lower()
    assert "hoạt phông" not in data["thiet-ban-than-so:12294"]["vi"].lower()
    assert "người mất định ở tháng tám" not in data["thiet-ban-than-so:2472"]["vi"].lower()
    assert "không coi là điều cố định" in data["thiet-ban-than-so:2472"]["vi"].lower()
    assert "khí hạo nhiên" in data["thiet-ban-than-so-tujie:2479"]["vi"].lower()


def test_clean_display_zh_strips_ocr_noise_without_breaking_clean_text() -> None:
    assert clean_display_zh("C       快乐又无边，风月春光满目前。") == "快乐又无边，风月春光满目前。"
    assert clean_display_zh("2   子死妻亡实可伤，临门二孝断肝肠。") == "子死妻亡实可伤，临门二孝断肝肠。"
    assert clean_display_zh("电   未出胎而亡父，抱天之恨。") == "未出胎而亡父，抱天之恨。"
    assert clean_display_zh("少  桃花初吐秀，朝露衬红妆。") == "桃花初吐秀，朝露衬红妆。"
    assert clean_display_zh("3   鹊噪南楼，喜事频来。") == "鹊噪南楼，喜事频来。"
    assert clean_display_zh("翰墨流芳满胸才，不遇孙吴实可哀。               特") == "翰墨流芳满胸才，不遇孙吴实可哀。"
    assert clean_display_zh("再养浩然之气且加克己之功") == "再养浩然之气且加克己之功"
    assert clean_display_zh("奇谋奇策千般遂，于橐万贯金。") == "奇谋奇策千般遂，于橐万贯金。"
    assert clean_display_zh(None) == ""
