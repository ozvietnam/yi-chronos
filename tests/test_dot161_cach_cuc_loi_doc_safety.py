"""Hồi quy Đợt 161 (cập nhật R2):
- cach_cuc_sach.loi_doc(), analyzer.py ('loi_sach'), cach_cuc_named.py ('loi_sach') đều lọc qua sanitize_public_text().
- Chặn cả 'gieo mình xuống sông' (linh_xuong_da_vu) lẫn 'thắt cổ' (cu_hoa_kinh) trên trọn 134 cách cục quyển 1.
"""

from __future__ import annotations

import re

from engine.tu_vi import cach_cuc_named, cach_cuc_sach as S
from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.ngu_uan import sanitize_public_text

_SELF_HARM_RE = re.compile(
    r"tự sát|tự vẫn|tự hại|tự hủy|tự huỷ|gieo mình|đầu sông|chán sống|nhảy sông|quyên sinh|thắt cổ|treo cổ|trầm mình|uống thuốc độc",
    re.I,
)


def test_cach_cuc_sach_loi_doc_zero_self_harm_all_134_entries() -> None:
    entries = S.tai()["cach"]
    assert len(entries) == 134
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
        assert not _SELF_HARM_RE.search(out), f"Còn cụm tự hại trong loi_doc({raw['ma']}): {out!r}"
        assert not _SELF_HARM_RE.search(sanitize_public_text(str(raw["vi"]))), f"Còn cụm tự hại trong loi_sach({raw['ma']})"
        if raw["ma"] == "linh_xuong_da_vu":
            assert "biến cố nặng theo điển cổ" in out
            assert "không phải điều sẽ xảy ra" in out
        if raw["ma"] == "cu_hoa_kinh":
            assert "áp lực tâm lý rất nặng" in out
            assert "không phải điều sẽ xảy ra" in out


def test_cach_theo_sach_and_analyzer_sanitize_loi_sach(monkeypatch) -> None:
    la = cast_la_so(
        lunar_month=5, lunar_day=15, hour_branch="Ngọ",
        year_stem="Canh", year_branch="Ngọ", gender="nam",
    )
    fake_rows = [
        {
            "ma": "linh_xuong_da_vu", "ten": "Linh Xương Đà Vũ", "loai": "hung",
            "cau": "", "vi": "Linh, Xương, Đà, Vũ, hạn đến thì gieo mình xuống sông.",
            "dieu_kien": "dk", "ghi_chu": None, "tan_suat": 0.00074, "trang_in": 39,
            "o_cung": "Mệnh", "la_nay": "Mệnh mẫu.", "nang": True, "bi_pha": False,
            "them_du": False, "hop_nam_sinh": False,
        },
        {
            "ma": "cu_hoa_kinh", "ten": "Cự Hỏa Kình", "loai": "hung",
            "cau": "", "vi": "Cự Môn, Hỏa Tinh, Kình Dương, sau cùng thắt cổ.",
            "dieu_kien": "dk", "ghi_chu": None, "tan_suat": 0.001, "trang_in": 53,
            "o_cung": "Mệnh", "la_nay": "Mệnh mẫu.", "nang": True, "bi_pha": False,
            "them_du": False, "hop_nam_sinh": False,
        },
    ]
    monkeypatch.setattr(S, "ghep", lambda _la: fake_rows)
    out = cach_cuc_named.cach_theo_sach(la)
    assert len(out) == 2
    for row in out:
        assert not _SELF_HARM_RE.search(row["loi_sach"])
        assert not _SELF_HARM_RE.search(row["loi_doc"])
    # Không chặn nhầm cụm 'thắt cổ chai'
    assert sanitize_public_text("nút thắt cổ chai tiến độ") == "nút thắt cổ chai tiến độ"
