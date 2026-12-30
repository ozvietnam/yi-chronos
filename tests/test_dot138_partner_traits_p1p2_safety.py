"""Hồi quy Đợt 138: quét trọn 37/37 khóa ALL_REGISTRIES ở phu_the_partner_traits.py sạch P0/P1 an toàn tâm lý & định mệnh cứng."""

from __future__ import annotations

import re

from engine.tu_vi.phu_the_partner_traits import ALL_REGISTRIES

FORBIDDEN_P0_P1 = re.compile(
    r"tự sát|tự tử|chết ở xứ người|QUẢ PHỤ|TỰ KỶ|PHẠM PHÁP HÌNH SỰ|tàn tật|"
    r"VỢ HIẾP ĐÁP CHỒNG|VÌ VỢ PHÁ GIA|VỢ ĐOẠT QUYỀN CHỒNG|BẠO LIỆT|BẠO NGƯỢC|"
    r"NẠN TAI BỆNH TẬT|sinh ly|bạc đầu|GIỮA CHỪNG ĐỨT ĐOẠN|ĐỘT NHIÊN BỆNH|"
    r"SUY SỤP NHANH|có thể phẫu thuật|TÁI HÔN|2 LẦN KẾT HÔN|"
    r"DỄ YÊU NGƯỜI ĐÃ CÓ GIA ĐÌNH|THAY LÒNG ĐỔI DẠ|PHÁ TÀI|LẠC THÚ KHUÊ PHÒNG|"
    r"KEO KIỆT, BỦN XỈN|không chế chồng|\*Trung Châu",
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
