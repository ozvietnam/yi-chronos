# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 222: làm mềm lời giải Liên Hoa & sửa lỗi 'Bất thành' lọt vào Điểm mạnh."""
from __future__ import annotations

import re

from engine.lien_hoa import cast_lien_hoa, luan_su
from engine.lien_hoa.luan_su_deeper import composed_synthesis

_ALARMIST_RE = re.compile(
    r"chết|số phận không có vợ/chồng|tình trạng nguy|không có cơ may thu hồi vốn|"
    r"hiếm hoi|người bần bần cùng hoài|dễ gặp hại",
    re.I,
)


def test_lien_hoa_192_reachable_softened_prose_and_no_contradiction() -> None:
    seen_marriage = 0
    seen_health = 0
    seen_children = 0
    seen_travel = 0
    checked = 0

    for p in range(1, 25):
        for t in range(1, 9):
            for gender in ("nam", "nữ"):
                checked += 1
                spread = cast_lien_hoa(number_right_hand=p, number_left_hand=t, gender=gender)
                ls = luan_su(spread)
                all_readings = [r.to_dict() for r in ls.domain_readings] + spread["luan_su_deeper"]["extra_domain_readings"]

                for r in all_readings:
                    assert not _ALARMIST_RE.search(r["explanation"]), (
                        f"Lời giải còn gay gắt ({p},{t},{gender},{r['domain']}): {r['explanation']}"
                    )
                    if r["domain"] == "marriage" and r["verdict"] == "Bất thành / bất thường":
                        seen_marriage += 1
                        assert "101/192 (52,60%)" in r["explanation"]
                    elif r["domain"] == "health" and r["verdict"] == "Bệnh nặng, ít cơ may":
                        seen_health += 1
                        assert "28/192 (14,58%)" in r["explanation"]
                        assert "chẩn đoán y khoa" in r["explanation"]
                    elif r["domain"] == "children" and r["verdict"] == "Hiếm con / muộn con":
                        seen_children += 1
                        assert "62/192 (32,29%)" in r["explanation"]
                        assert "không phải kết luận y khoa" in r["explanation"]
                    elif r["domain"] == "travel" and r["verdict"] == "Hiểm nguy":
                        seen_travel += 1
                        assert "44/192 (22,92%)" in r["explanation"]

                syn = composed_synthesis(spread, all_readings)
                parts = syn.split("\n\n")
                assert len(parts) == 3
                p2 = parts[1]
                strength_part, weakness_part = p2.split("Điểm yếu:", 1)
                assert "Bất thành / bất thường" not in strength_part, (
                    f"Lỗi mâu thuẫn ({p},{t},{gender}): 'Bất thành' lọt vào Điểm mạnh: {p2}"
                )
                assert "Hôn nhân (Bất thành / bất thường)" not in (
                    strength_part if "Hôn nhân (Bất thành / bất thường)" in weakness_part else ""
                )
                assert "Rủi ro kiện tụng, không có quan bảo hộ" not in strength_part
                has_lawsuit_risk = any(
                    r["domain"] == "lawsuit" and r["verdict"] == "Rủi ro kiện tụng, không có quan bảo hộ"
                    for r in all_readings
                )
                if has_lawsuit_risk and len(
                    [r for r in all_readings if any(k in r["verdict"].lower() for k in ("hao", "nguy", "kém", "thất", "bất thành", "khốn", "hiểm", "bệnh nặng", "hạn chế", "hiếm", "rủi ro"))]
                ) <= 3:
                    assert "Rủi ro kiện tụng, không có quan bảo hộ" in weakness_part

    assert checked == 384
    assert seen_marriage == 202
    assert seen_health == 56
    assert seen_children == 124
    assert seen_travel == 88
