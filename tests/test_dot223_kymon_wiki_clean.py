# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 223: dọn ghi chú nháp dev & lời văn gay gắt khỏi WIKI/TASK Kỳ Môn công khai."""
from __future__ import annotations

import re

from engine.ky_mon.tasks import TASK_PROFILES
from engine.ky_mon.wiki import WIKI

_LEAK_RE = re.compile(
    r"\b(?:em\s+đã|đã\s+bias|corrected|commit\s+batch|per\s+đàm\s+liên|"
    r"lập\s+tức\s+gặp\s+xấu|mọi\s+việc\s+thất\s+bại|tách\s+bổ|page\s+\d+|"
    r"support\s+full|kinqimen\s+library|ui\s+tooltip\s+cho\s+user|"
    r"chữa\s+bệnh\s+nhanh\s+chóng)\b",
    re.I,
)


def _walk_strings(obj, path: str = ""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk_strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_strings(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


def test_kymon_wiki_has_no_dev_notes_or_alarmist_shouting() -> None:
    for path, val in _walk_strings(WIKI):
        assert not _LEAK_RE.search(val), f"Rò nội dung ở WIKI{path}: {val}"
    assert "không thay thế thăm khám hay tư vấn y tế" in WIKI["tinh"]["Thiên Tâm"]["desc"]
    assert "không thay thế tư vấn y tế hay pháp lý" in WIKI["tinh"]["Thiên Nhuế"]["desc"]
    assert WIKI["tri_nhuan_chabu"]["chabu_拆補"]["name_vn"] == "Sách Bổ"
    assert WIKI["tri_nhuan_chabu"]["zhirun_置閏"]["name_vn"] == "Trí Nhuận (Đặt nhuận)"


def test_kymon_task_profiles_clean() -> None:
    for task_name, profile in TASK_PROFILES.items():
        for k, v in profile.items():
            if isinstance(v, str):
                assert not _LEAK_RE.search(v), f"Rò nội dung ở TASK_PROFILES[{task_name}].{k}: {v}"
