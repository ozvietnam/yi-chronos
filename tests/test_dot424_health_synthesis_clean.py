"""Kiểm thử làm sạch health_synthesis.py + HealthPanel.vue (Đợt 424):
- 0 nhãn 'Nhật chủ' rò ra output của health_synthesis.
- 0 mã tượng số chưa xác thực ('260.30', '200.60', '650' trần) hay fallback '650.30.820'.
- Cả 5/5 hành đều nhận đúng mã tượng số có thật trong lieu_phap_tuong_so.py.
"""
from __future__ import annotations

import json
import re

from engine.dong_y.health_synthesis import (
    _ELEMENT_HEALTH_PLAN,
    build_health_synthesis,
    render_synthesis_markdown,
)
from engine.dong_y.lieu_phap_tuong_so import CONG_THUC_TUONG_SO

_DATES = (
    ("1990-07-08T10:30", "mộc"),
    ("1990-07-01T10:30", "hỏa"),
    ("1990-07-02T10:30", "thổ"),
    ("1990-07-04T10:30", "kim"),
    ("1990-07-06T10:30", "thủy"),
)


def test_element_health_plan_codes_exist_in_tuong_so_formulas() -> None:
    valid_codes = {f["tuong_so"] for f in CONG_THUC_TUONG_SO if isinstance(f, dict) and f.get("tuong_so")}
    assert len(_ELEMENT_HEALTH_PLAN) == 5
    for el, plan in _ELEMENT_HEALTH_PLAN.items():
        m = re.match(r"^([0-9.]+)", plan["weak_code"])
        assert m is not None, (el, plan["weak_code"])
        code = m.group(1)
        assert code in valid_codes, (el, code, "không có trong lieu_phap_tuong_so.py")


def test_build_health_synthesis_all_5_elements_clean_no_jargon() -> None:
    for dt, expected_el in _DATES:
        res = build_health_synthesis(dt, "Asia/Ho_Chi_Minh", "nam", current_year=2027)
        assert res.day_master_element == expected_el
        assert len(res.tuong_so_uu_tien) >= 1
        md = render_synthesis_markdown(res)
        raw = json.dumps(res.to_dict(), ensure_ascii=False)
        for bad in ("Nhật chủ", "650.30.820", "260.30", "200.60", "bệnh HUNG", "Bệnh HUNG"):
            assert bad not in raw, (expected_el, bad)
            assert bad not in md, (expected_el, bad)
        assert "Bản mệnh (can ngày):" in md
    from engine.dong_y.benh_tat_ttt import KY_THAN_NGU_TANG
    kim_moc_txt = json.dumps(KY_THAN_NGU_TANG["kim_nhập_mộc"], ensure_ascii=False)
    assert "cổ vai gáy" not in kim_moc_txt
    assert "đứt gân" not in kim_moc_txt
