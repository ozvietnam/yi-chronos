"""ADR-0029: danh mục trả lời "cuốn này dùng tới đâu", số đếm phải khớp kho và khớp cửa vào bài luận."""
import json
import sqlite3

import pytest

from engine.tu_vi import cross_school, cung_sao_mapping, danh_muc, loi_han, provenance


@pytest.fixture
def kho(tmp_path, monkeypatch):
    """Kho nhỏ: Hàm Số có 2 ý cùng một câu, 1 ý khác, 1 ý đã loại; cả ba câu gắn thẻ Tử Vi ở Mệnh."""
    p = tmp_path / "wiki.sqlite3"
    con = sqlite3.connect(p)
    con.executescript("""
        CREATE TABLE chunks_v2 (chunk_id INTEGER, book_corpus_id TEXT, page_start INTEGER);
        CREATE TABLE atomic_questions (atom_id INTEGER, chunk_id INTEGER, section_id TEXT, subject_identifiers TEXT, confidence REAL,
                                       founder_verified INTEGER, source_quote TEXT, extracted_by TEXT, question_text TEXT);
        INSERT INTO chunks_v2 VALUES (1, 'tu-vi-ham-so', 5);
    """)
    the = json.dumps({"star": "tu_vi", "palace": "menh"})
    con.executemany("INSERT INTO atomic_questions VALUES (?,1,'s',?,0.9,?,?,'sub-agent-x','')",
                    [(1, the, 1, "Tử Vi thì đôn hậu."), (2, the, 1, "Tử Vi thì đôn hậu."), (3, the, 0, "Tử Vi thì thông minh."), (4, the, -1, "Câu đã loại.")])
    con.commit()
    con.close()
    for m in (cross_school, cung_sao_mapping):
        monkeypatch.setattr(m, "DB_PATH", p)
    cung_sao_mapping.invalidate_mapping_cache()
    yield p
    cung_sao_mapping.invalidate_mapping_cache()


def test_dem_cau_khac_nhau_va_cau_vao_bai(kho):
    d = danh_muc.danh_muc()
    hs = next(s for s in d["sach"] if s["ma"] == "tu-vi-ham-so")
    assert hs["kho"] == {"y": 4, "cau": 3, "duyet": 1, "cho": 1, "loai": 1}
    assert hs["buoc_ten"] == "đã vào bài luận"
    bang = len(json.loads(loi_han.TEP.read_text(encoding="utf-8"))["y"])
    assert hs["vao_bai"] == 2 + bang      # hai ý cùng một câu tính một; ý đã loại không vào; cộng bảng "Ở hạn"
    con_lai = next(s for s in d["sach"] if s["ma"] == "kham-thien-tu-hoa-so-cap-chien-nguyen")
    assert con_lai["buoc_ten"] == "đã đọc thành chữ" and con_lai["kho"] is None


def test_danh_muc_phu_du_cac_bo_dang_dung():
    """Bộ nào có cửa vào bài luận thì phải có dòng trong danh mục: thêm sách mà quên ghi thì đỏ ở đây."""
    sach = json.loads(danh_muc.TEP.read_text(encoding="utf-8"))["sach"]
    bo = [b for s in sach for b in s["bo_y"]]
    assert len(bo) == len(set(bo))
    assert set(cross_school.SCHOOL_MAP) | {"tu-vi-toan-thu-han"} <= set(bo)
    assert set(provenance.CORPUS_PROVENANCE) <= set(bo)


def test_moi_thu_muc_chi_o_mot_cho():
    sach = json.loads(danh_muc.TEP.read_text(encoding="utf-8"))["sach"]
    tat = [x for s in sach for x in [s["ma"], *s["ban_chep"], *s["phan_cua_bo"]]]
    assert len(tat) == len(set(tat))
    assert all(s["ten"] for s in sach)
    trung_chau = [s["ten"] for s in sach if s["ma"].startswith("tam-hop-phai")]
    assert len(trung_chau) == 2 and all("Trung Châu" in t for t in trung_chau)


def test_cong_chi_cho_chu_he_thong():
    from fastapi.testclient import TestClient

    from api.main import app
    assert TestClient(app).get("/api/tu-vi/danh-muc-sach").status_code in (401, 403)
