"""Hồi quy Đợt 166:
1. `TuViAnalyzer.discover_cach_cuc()` lọc lại cả bản lưu đệm (cache) cũ cho `y_nghia` & `loi_sach`
   (không sửa bản ghi đệm gốc, giữ nguyên cụm lành tính `'thắt cổ chai'`), và đường tính mới sạch 100%.
2. `danh_muc.danh_muc()` mở SQLite bằng `Path(...).resolve().as_uri() + '?mode=ro'` nên chạy ổn định
   kể cả khi đường dẫn chứa khoảng trắng và ký tự `#`.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from unittest.mock import patch

from engine.tu_vi import cross_school, cung_sao_mapping, danh_muc
from engine.tu_vi.analyzer import Person, TuViAnalyzer

_SELF_HARM_RE = re.compile(
    r"tự sát|tự vẫn|tự hại|tự hủy|tự huỷ|gieo mình|nhảy sông|tự tử|quyên sinh|treo cổ|trầm mình|uống thuốc độc|\bthắt cổ\b(?!\s+chai\b)",
    re.I,
)


def _dummy_analyzer() -> TuViAnalyzer:
    person = Person(
        person_key="test_dot166",
        name="Mẫu kiểm thử",
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )
    return TuViAnalyzer(person)


def test_discover_cach_cuc_sanitizes_stale_cache_without_mutating_input() -> None:
    stale = {
        "person_key": "test_dot166",
        "cach_cucs": [
            {
                "ten": "Cách mẫu A",
                "y_nghia": "Cổ văn nói: sau cùng thắt cổ, đồng thời giữ cụm thắt cổ chai.",
                "loi_sach": "Dễ gieo mình xuống sông khi quá bế tắc.",
                "bi_pha": False,
                "nang": True,
            }
        ],
    }
    an = _dummy_analyzer()
    with patch.object(an, "_doc", return_value=stale):
        out = an.discover_cach_cuc()

    item = out["cach_cucs"][0]
    assert not _SELF_HARM_RE.search(item["y_nghia"]), f"Sót ở y_nghia: {item['y_nghia']!r}"
    assert not _SELF_HARM_RE.search(item["loi_sach"]), f"Sót ở loi_sach: {item['loi_sach']!r}"
    assert "thắt cổ chai" in item["y_nghia"]
    # Không làm biến đổi trực tiếp dict gốc do _doc() trả về
    assert "thắt cổ," in stale["cach_cucs"][0]["y_nghia"]


def test_discover_cach_cuc_fresh_path_clean() -> None:
    an = _dummy_analyzer()
    with patch.object(an, "_doc", return_value=None), patch.object(an, "_luu"):
        out = an.discover_cach_cuc()

    assert out["tong_so_cach"] >= 100
    for c in out["cach_cucs"]:
        assert not _SELF_HARM_RE.search(c["y_nghia"]), f"Sót y_nghia ở {c['ten']}: {c['y_nghia']!r}"
        assert not _SELF_HARM_RE.search(c["loi_sach"]), f"Sót loi_sach ở {c['ten']}: {c['loi_sach']!r}"


def test_danh_muc_handles_path_with_spaces_and_hash(tmp_path: Path) -> None:
    weird_dir = tmp_path / "kho sach #1"
    weird_dir.mkdir(parents=True)
    db_file = weird_dir / "wiki sample.sqlite3"
    con = sqlite3.connect(db_file)
    try:
        con.execute("CREATE TABLE chunks_v2 (chunk_id INTEGER PRIMARY KEY, book_corpus_id TEXT)")
        con.execute(
            "CREATE TABLE atomic_questions (atom_id INTEGER PRIMARY KEY, chunk_id INTEGER, founder_verified INTEGER, source_quote TEXT)"
        )
        con.execute("INSERT INTO chunks_v2 VALUES (1, 'tu-vi-ham-so')")
        con.execute("INSERT INTO atomic_questions VALUES (10, 1, 1, 'Câu mẫu đối chứng.')")
        con.commit()
    finally:
        con.close()

    with (
        patch.object(cross_school, "DB_PATH", db_file),
        patch.object(cung_sao_mapping, "DB_PATH", db_file),
        patch.object(danh_muc, "_vao_bai", return_value={"tu-vi-ham-so": 1}),
    ):
        res = danh_muc.danh_muc()

    assert res["tong"]["bo"] >= 1
    ham_so = next(s for s in res["sach"] if s["ma"] == "tu-vi-ham-so")
    assert ham_so["kho"] == {"y": 1, "cau": 1, "duyet": 1, "cho": 0, "loai": 0}
    assert ham_so["vao_bai"] == 1
