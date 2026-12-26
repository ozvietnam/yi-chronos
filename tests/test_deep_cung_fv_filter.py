"""doc_tien_trinh._pull CHỈ trả nội dung ĐÃ DUYỆT ĐỐI KHÁNG (founder_verified=1).

Đóng lỗ liêm chính route trả phí deep_cung (2026-07-03): trước lọc, route có thể
trưng dòng bịa (fv=-1). Sau lọc → chỉ dùng nội dung quote-có-trong-sách + dịch-không-bịa.

Chạy trên một kho mẫu dựng trong thư mục tạm, nên kiểm thật ở mọi môi trường (kể cả CI không
có kho wiki). Bản đối chiếu với kho thật: tests/test_deep_cung_fv_filter_real_db.py.
"""
from __future__ import annotations

import sqlite3

import pytest

from engine.tu_vi.doc_tien_trinh import _pull

_ROWS = [
    # sao_vi, lop, cung, founder_verified, dich_thuan_viet, quote_goc, nguon_book, nguon_loc
    ("Tử Vi", "def", None, 1, "đã duyệt", "紫微原文", "Toàn Thư", "q1-tr12"),
    ("Tử Vi", "def", None, -1, "dòng bịa", "không có trong sách", "Toàn Thư", "?"),
    ("Tử Vi", "def", None, 0, "dòng đang treo", "chưa đối chiếu", "Toàn Thư", "?"),
    ("Tử Vi", "def", None, 1, "", "đã duyệt nhưng chưa dịch", "Toàn Thư", "q1-tr13"),
    ("Tử Vi", "def", None, 1, None, "đã duyệt nhưng chưa dịch", "Toàn Thư", "q1-tr14"),
    ("Thiên Cơ", "def", None, -1, "chỉ có dòng bịa", "x", "Toàn Thư", "?"),
    ("Thiên Cơ", "def", None, 0, "chỉ có dòng treo", "x", "Toàn Thư", "?"),
    ("Thái Dương", "def", None, 1, "duyệt 1", "a", "Toàn Thư", "q1"),
    ("Thái Dương", "def", None, 1, "duyệt 2", "b", "Toàn Thư", "q2"),
    ("Thái Dương", "def", None, 1, "duyệt 3", "c", "Toàn Thư", "q3"),
    ("Tử Vi", "cung", "Mệnh", 1, "ở Mệnh, đã duyệt", "命宮原文", "Toàn Thư", "q2-tr5"),
    ("Tử Vi", "cung", "Mệnh", -1, "ở Mệnh, dòng bịa", "x", "Toàn Thư", "?"),
    ("Tử Vi", "cung", "Mệnh", 0, "ở Mệnh, dòng treo", "x", "Toàn Thư", "?"),
    ("Tử Vi", "cung", "Tài Bạch", 1, "ở Tài Bạch, đã duyệt", "財帛原文", "Toàn Thư", "q2-tr9"),
    ("Thiên Cơ", "cung", "Mệnh", 1, "sao khác ở Mệnh", "y", "Toàn Thư", "q2-tr6"),
]


@pytest.fixture()
def cur(tmp_path):
    conn = sqlite3.connect(tmp_path / "wiki.sqlite3")
    conn.execute(
        "CREATE TABLE sao_noi_dung (id INTEGER PRIMARY KEY, sao_vi TEXT, lop TEXT, cung TEXT, founder_verified INTEGER, "
        "dich_thuan_viet TEXT, quote_goc TEXT, nguon_book TEXT, nguon_loc TEXT)"
    )
    conn.executemany("INSERT INTO sao_noi_dung VALUES (NULL, ?, ?, ?, ?, ?, ?, ?, ?)", _ROWS)
    conn.commit()
    yield conn.cursor()
    conn.close()


def test_pull_chi_tra_founder_verified_1(cur):
    """Định nghĩa của sao: chỉ dòng đã duyệt VÀ đã có bản dịch; dòng bịa (-1), dòng treo (0) bị loại."""
    assert _pull(cur, "Tử Vi", "def") == [
        {"dich": "đã duyệt", "quote_goc": "紫微原文", "nguon_book": "Toàn Thư", "nguon_loc": "q1-tr12"}
    ]


def test_pull_bo_qua_sao_chi_co_dong_bi_loai(cur):
    """Sao chỉ toàn dòng chưa duyệt → trả rỗng (thà im lặng còn hơn trưng dòng bịa)."""
    assert _pull(cur, "Thiên Cơ", "def") == []


def test_pull_theo_cung_cung_chi_tra_dong_da_duyet_cua_dung_cung(cur):
    assert [item["dich"] for item in _pull(cur, "Tử Vi", "cung", "Mệnh")] == ["ở Mệnh, đã duyệt"]
    assert [item["dich"] for item in _pull(cur, "Tử Vi", "cung", "Tài Bạch")] == ["ở Tài Bạch, đã duyệt"]
    assert _pull(cur, "Tử Vi", "cung", "Phu Thê") == []


def test_pull_moi_trich_deu_kem_nguon(cur):
    """Quote-or-silence: trích nào cũng phải mang theo câu gốc và chỗ lấy."""
    for sao, lop, cung in [("Tử Vi", "def", None), ("Thái Dương", "def", None), ("Tử Vi", "cung", "Mệnh")]:
        items = _pull(cur, sao, lop, cung)
        assert items
        for item in items:
            assert set(item) == {"dich", "quote_goc", "nguon_book", "nguon_loc"}
            assert all(item.values())


def test_pull_toi_da_hai_trich_moi_sao(cur):
    assert len(_pull(cur, "Thái Dương", "def")) == 2
