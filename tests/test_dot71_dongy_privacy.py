"""Khóa Đợt 71 — gỡ sạch triệu chứng cá nhân gán cứng và nhãn nội bộ ở Đông Y & Hội Tụ."""
from __future__ import annotations

import json
import re

from engine.bat_tu.cast import cast_bat_tu
from engine.cross_paradigm.narrate import _build_system_prompt, _hard_guard_note
from engine.dong_y.health_monthly_view import (
    build_monthly_health_view,
    render_monthly_view_markdown,
)
from engine.dong_y.weekly_planner import build_weekly_plan, render_weekly_markdown

FORBIDDEN_RE = re.compile(
    r"(của Anh|Mộc Anh|cho Anh|3 triệu chứng|nửa đầu trái|đau đầu trái|"
    r"Show off|đu trend tiền nhanh|Iron Rule|NGUYÊN TẮC PARADIGM)",
    re.I,
)


def _assert_clean(text: str, label: str) -> None:
    m = FORBIDDEN_RE.search(text)
    assert m is None, f"{label} còn chuỗi cấm: {m.group(0)!r}"


def test_health_monthly_view_and_weekly_planner_have_no_personal_symptoms() -> None:
    # Nhật chủ Mộc từng bị gán cứng 3 triệu chứng cá nhân
    bt = cast_bat_tu(birth_datetime_local="1985-03-14T09:30:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
    tu_tru = bt["tu_tru"]
    mv = build_monthly_health_view(tu_tru, current_year=2026)
    _assert_clean(json.dumps(mv, ensure_ascii=False), "build_monthly_health_view")
    _assert_clean(render_monthly_view_markdown(mv), "render_monthly_view_markdown")

    wp = build_weekly_plan("1985-03-14T09:30:00", "Asia/Ho_Chi_Minh", start_date="2027-02-06")
    _assert_clean(json.dumps(wp, ensure_ascii=False, default=str), "build_weekly_plan")
    _assert_clean(render_weekly_markdown(wp), "render_weekly_markdown")


def test_cross_paradigm_narrate_prompt_clean() -> None:
    prompt = _build_system_prompt({"gender": "nam", "tuoi": 32}, {})
    _assert_clean(prompt, "cross_paradigm.narrate._build_system_prompt")
    guard = _hard_guard_note(["test"])
    assert "VI PHẠM PARADIGM" not in guard
    assert "VI PHẠM NGUYÊN TẮC" in guard
    assert "của em" not in guard
    assert "của bạn vận hành" in guard


def test_phu_uc_route_no_show_off() -> None:
    from engine.bat_tu import phu_uc_route
    for name in dir(phu_uc_route):
        val = getattr(phu_uc_route, name)
        if name.startswith("PATH_") and isinstance(val, dict):
            _assert_clean(json.dumps(val, ensure_ascii=False), f"phu_uc_route.{name}")
