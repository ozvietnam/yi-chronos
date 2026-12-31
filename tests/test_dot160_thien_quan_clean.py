"""Hồi quy Đợt 160: làm sạch hiển thị công khai ở get_archetype() của thien_quan_typology.py
mà vẫn giữ nguyên dữ liệu thô data/tu_vi/thien_quan_36_archetypes.json để đối chiếu cổ tịch.
"""

from __future__ import annotations

import re

from engine.tu_vi.thien_quan_typology import HOUR_BRANCHES, KHAC_LEVELS, get_archetype


def test_get_archetype_all_36_clean_public_labels() -> None:
    count = 0
    for hour in HOUR_BRANCHES:
        for khac in KHAC_LEVELS:
            a = get_archetype(hour, khac)
            assert a is not None, f"Thiếu hình mẫu ({hour}, {khac})"
            count += 1
            cung = a["cung_name"]
            kpm = a["khac_phu_mau"]
            assert isinstance(cung, str) and cung
            assert "(unnamed)" not in cung.lower()
            assert "(chưa định danh" not in cung.lower()
            assert not re.search(r"p\d{3,}|r\d{3,}", cung), f"Lộ mã trang/dòng ở cung_name: {cung!r}"
            assert isinstance(kpm, str) and kpm
            assert "_" not in kpm, f"Còn snake_case ở khac_phu_mau: {kpm!r}"
            assert "?" not in kpm, f"Còn suy đoán dấu ? ở khac_phu_mau: {kpm!r}"
            assert kpm != "None"
    assert count == 36
