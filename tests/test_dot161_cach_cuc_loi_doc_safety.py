"""Hồi quy Đợt 161: cach_cuc_sach.loi_doc() lọc an toàn câu chữ 'gieo mình xuống sông'
trên cách Linh Xương Đà Vũ (và toàn bộ bảng cách cục quyển 1) nhưng giữ nguyên dữ liệu gốc.
"""

from __future__ import annotations

import re

from engine.tu_vi import cach_cuc_sach as S

_SELF_HARM_RE = re.compile(
    r"tự sát|tự vẫn|tự hại|tự hủy|tự huỷ|gieo mình|đầu sông|chán sống|nhảy sông|quyên sinh",
    re.I,
)


def test_cach_cuc_sach_loi_doc_zero_self_harm_all_entries() -> None:
    entries = S.tai()["cach"]
    assert len(entries) > 100
    for raw in entries:
        k = {
            **raw,
            "la_nay": "Cung Mệnh mẫu.",
            "bi_pha": False,
            "them_du": False,
            "hop_nam_sinh": False,
            "nang": bool(raw.get("nang")),
        }
        out = S.loi_doc(k)
        assert not _SELF_HARM_RE.search(out), f"Còn cụm tự hại trong {raw['ma']}: {out!r}"
        if raw["ma"] == "linh_xuong_da_vu":
            assert "biến cố nặng theo điển cổ" in out
            assert "không phải điều sẽ xảy ra" in out
