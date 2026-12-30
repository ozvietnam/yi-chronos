"""Hồi quy Đợt 92: bỏ 'predict' / 'paradigm' trong chuỗi hiển thị không thuộc LLM của 3 mô-đun Tử Vi."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BAN_RE = re.compile(r"\b(predict|paradigm)\b", re.IGNORECASE)


def test_cung_sau_thien_luong_partner_traits_clean_copy() -> None:
    cs = (ROOT / "engine/tu_vi/cung_sau.py").read_text(encoding="utf-8")
    tl = (ROOT / "engine/tu_vi/thien_luong.py").read_text(encoding="utf-8")
    pt = (ROOT / "engine/tu_vi/phu_the_partner_traits.py").read_text(encoding="utf-8")

    # Kiểm riêng phần giá trị chuỗi (không kiểm tên khóa dict "paradigm").
    for name, text, patterns in (
        ("cung_sau.py", cs, [r'"paradigm":\s*"([^"]+)"']),
        ("thien_luong.py", tl, [r'"paradigm":\s*"([^"]+)"']),
        (
            "phu_the_partner_traits.py",
            pt,
            [r'else f"([^"]*)"', r'"note":\s*\((.*?)\),'],
        ),
    ):
        found = 0
        for pat in patterns:
            for m in re.finditer(pat, text, re.DOTALL):
                found += 1
                assert not BAN_RE.search(m.group(1)), f"Còn từ Anh trong {name}: {m.group(1)}"
        assert found >= 1, f"Không trích được chuỗi cần kiểm trong {name}"

    assert "không đoán định" in cs
    assert "không đoán định" in tl
    assert "Chưa có mô tả khớp" in pt
    assert "Lối đọc đồng dạng, không đoán định cứng." in pt
