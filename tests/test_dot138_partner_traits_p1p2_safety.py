"""Hồi quy Đợt 138: quét trọn 37/37 khóa ALL_REGISTRIES ở phu_the_partner_traits.py sạch P0/P1 an toàn tâm lý & định mệnh cứng."""

from __future__ import annotations

import re

from engine.tu_vi.phu_the_partner_traits import ALL_REGISTRIES

FORBIDDEN_P0_P1 = re.compile(
    r"tự sát|tự tử|chết ở xứ người|QUẢ PHỤ|TỰ KỶ|PHẠM PHÁP HÌNH SỰ|tàn tật rời xa quê hương|"
    r"VỢ HIẾP ĐÁP CHỒNG|VÌ VỢ PHÁ GIA|BẠO LIỆT|BẠO NGƯỢC|NẠN TAI BỆNH TẬT|hình khắc / sinh ly|"
    r"KHÔNG sống đến bạc đầu|GIỮA CHỪNG ĐỨT ĐOẠN|ĐỘT NHIÊN BỆNH|SUY SỤP NHANH|có thể phẫu thuật|"
    r"MẠNG TÁI HÔN|KEO KIỆT, BỦN XỈN|dễ TÁI HÔN|không chế chồng",
    re.I,
)


def test_dot138_all_37_registry_keys_safe() -> None:
    total_keys = 0
    total_items = 0
    for reg in ALL_REGISTRIES:
        for key, items in reg.items():
            total_keys += 1
            for item in items:
                total_items += 1
                for field in ("trait", "warning"):
                    val = item.get(field) or ""
                    assert not FORBIDDEN_P0_P1.search(val), (
                        f"Registry {key}.{field} còn cụm P0/P1: {val!r}"
                    )
    assert total_keys >= 37
    assert total_items > 0
