"""ADR-0023: hội đồng ưu tiên bản dịch từ chữ Hán của Toàn Thư; bản phiên âm xếp sau; tìm đúng chuyện đang hỏi; lan đúng cạnh.

Kho thử dựng trong tmp_path nên chạy được cả ở nơi không có wiki.sqlite3.
"""
import sqlite3

import pytest

from engine.ai import expert_context as X
from engine.atomization import ghim as G
from engine.atomization.retriever import SACH_BAN_HAN, SACH_PHIEN_AM, ChunkAtomRetriever, chu_de_cua

HAN, AM, VIET = SACH_BAN_HAN, SACH_PHIEN_AM[0], "trung-chau-tu-vi-dau-so-2"
# (số ý, sách, câu hỏi, lời sách)
Y = [
    (1, AM, "Cự Môn ở Phu Thê hôn nhân ra sao?", "Cự Môn Phu Thê hôn nhân cư chi hung"),
    (2, AM, "Cự Môn Phu Thê hôn nhân?", "Cự Môn cư Phu Thê, hôn nhân tắc trở"),
    (3, VIET, "Cự Môn ở Phu Thê thế nào?", "Cự Môn ở cung Phu Thê, vợ chồng hay cãi nhau vì lời nói"),
    (4, VIET, "Cự Môn là sao gì?", "Cự Môn là sao chủ về lời nói"),
    (5, HAN, "Cự Môn an tại Phu Thê báo hiệu điều gì?", "ở Phu Thê thì chủ cách trở"),
    (6, HAN, "Cự Môn thuộc ngũ hành nào?", "Cự Môn thuộc Thủy Kim, là sao thứ hai chòm Bắc Đẩu"),
    (7, HAN, "Thiên Lương ở Phu Thê thì sao?", "Thiên Lương ở Phu Thê, gặp Cự Môn thì khác"),
    (8, HAN, "Mười hai cung của Cự Môn xếp thế nào?", "Cự Môn: Huynh Đệ, Phu Thê, Tử Tức, Tài Bạch, Tật Ách, Thiên Di"),
    (9, HAN, "Cự Môn ở Tật Ách thế nào?", "Cự Môn ở Tật Ách gặp Hình thì tàn tật"),
    (10, VIET, "Cự Môn ở Tài Bạch thì tiền bạc ra sao?", "Cự Môn ở Tài Bạch, kiếm tiền bằng miệng lưỡi"),
]


@pytest.fixture
def kho(tmp_path):
    db = tmp_path / "kho.sqlite3"
    c = sqlite3.connect(db)
    c.executescript("""
        CREATE TABLE chunks_v2 (chunk_id INTEGER PRIMARY KEY, text TEXT, book_corpus_id TEXT, page_start INTEGER, page_end INTEGER,
            atom_q_str TEXT);
        CREATE TABLE sao_noi_dung (id INTEGER PRIMARY KEY, quote_goc TEXT, dich_thuan_viet TEXT);
        CREATE TABLE atomic_questions (atom_id INTEGER PRIMARY KEY, question_text TEXT, chunk_id INTEGER, cc_id INTEGER,
            subject_identifiers TEXT, from_category TEXT, source_quote TEXT, confidence REAL, founder_verified INTEGER);
        CREATE TABLE chunk_classifications (cc_id INTEGER PRIMARY KEY, is_chu_the INTEGER, is_cong_thuc INTEGER, is_luan_giai INTEGER,
            is_to_hop INTEGER, is_kinh_nghiem INTEGER, format_style TEXT);
        CREATE TABLE atom_commentaries (commentary_id INTEGER PRIMARY KEY, atom_id INTEGER UNIQUE, han_viet_explain TEXT, viet_thuan TEXT,
            nguyen_ly TEXT, vi_du_doi_song TEXT, cross_school_notes TEXT, iron_rule_warning TEXT, founder_verified INTEGER);
        CREATE TABLE atom_relations (from_atom_id INTEGER, to_atom_id INTEGER, relation_type TEXT, from_concept_id INTEGER,
            to_concept_id INTEGER);
        CREATE VIRTUAL TABLE atomic_questions_fts USING fts5(question_text, source_quote, from_category,
            content='atomic_questions', content_rowid='atom_id', tokenize='unicode61');
    """)
    for so, sach, hoi, loi in Y:
        c.execute("INSERT INTO chunks_v2 VALUES (?,?,?,?,?,?)", (so, f"Đoạn sách. {loi}. Hết đoạn.", sach, so, so, hoi))
        c.execute("INSERT INTO atomic_questions VALUES (?,?,?,NULL,'{}','',?,0.9,0)", (so, hoi, so, loi))
    c.execute("INSERT INTO atomic_questions_fts(atomic_questions_fts) VALUES ('rebuild')")
    G.ghi_ghim(c, G.tinh_ghim_toan_kho(c))
    c.commit()
    yield c, ChunkAtomRetriever(db, embedder=lambda q: None)
    c.close()


CAU = "Cự Môn ở cung Phu Thê nói gì về hôn nhân?"


def test_phien_am_luon_dung_sau_sach_khac(kho):
    ra = kho[1].search_atom_fts(CAU, limit=10)
    am = [a.source_book in SACH_PHIEN_AM for a in ra]
    assert any(am) and am == sorted(am), "ý phiên âm trúng nhiều chữ hơn vẫn phải đứng cuối"
    assert ra[0].atom_id in (3, 5, 7)


def test_hoi_hai_chuyen_khac_nhau_thi_ra_hai_bo_cau_khac_nhau(kho):
    r = kho[1]
    hon, tien = (r.search_atom_fts(f"Cự Môn {x}", limit=2, school=VIET)[0].atom_id for x in ("ở Phu Thê thế nào?", "thì tiền bạc ra sao?"))
    assert (hon, tien) == (3, 10)
    assert "Tài Bạch" in chu_de_cua("Tôi muốn hỏi chuyện tiền bạc") and chu_de_cua("Cự Môn là sao gì?") == []
    # Thiếu câu đúng chuyện thì vẫn lấy thêm câu chỉ đúng sao, không để hội đồng tay trắng
    assert len(r.search_atom_fts("Cự Môn thì tiền bạc ra sao?", limit=3, school=VIET)) == 3


def test_ban_chu_han_chon_dung_cau(kho):
    r = kho[1]
    assert [a.atom_id for a in r.tim_ban_han(CAU, limit=5)] == [5], "không lấy câu về Thiên Lương, câu liệt kê cung, câu lạc chuyện"
    assert r.tim_ban_han("Cự Môn ở Tật Ách nói gì về sức khỏe?") == [], "câu bệnh nặng không được đứng đầu"
    assert r.tim_ban_han("Tham Lang ở Phu Thê ra sao?") == [] and r.tim_ban_han("Cự Môn là sao gì?") == []


def test_hoi_dong_nhan_ban_chu_han_o_dong_dau(kho, monkeypatch):
    monkeypatch.setattr(X, "_retriever", lambda: kho[1])
    dong = [d for d in X.build_expert_context(CAU, "tu_vi", limit=3).splitlines() if d.startswith("  >")]
    assert dong[0] == "  > ở Phu Thê thì chủ cách trở"
    assert not any("cư chi hung" in d or "tắc trở" in d for d in dong), "đủ sách khác thì không lấy bản phiên âm"
    # Thầy của môn khác không bị chèn câu Tử Vi
    monkeypatch.setattr(kho[1], "tim_ban_han", lambda *a, **k: pytest.fail("chỉ dùng cho thầy Tử Vi"))
    assert X.build_expert_context(CAU, "hoang_cuc", limit=3) == ""
    assert X.build_expert_context(CAU, "mai_hoa", limit=3) == "", "môn không có kệ sách riêng thì không mượn câu Tử Vi"


def test_lan_canh_theo_khai_niem_khong_nham_so(kho):
    """Cột to_atom_id chứa số KHÁI NIỆM. Bản cũ coi là số của ý: khái niệm số 9 thành ý số 9, không liên quan."""
    c, r = kho
    c.executemany("INSERT INTO atom_relations VALUES (?,?,?,?,?)", [
        (3, 9, "làm-rõ", None, 9), (10, 9, "làm-rõ", None, 9), (2, 9, "làm-rõ", None, 9),       # ba ý cùng gắn khái niệm 9
        (4, 9, "nói-về", None, 9),                                                             # cạnh yếu, không lan
        (6, 9, "thuộc-về", 6, 9),                                                              # khái niệm 6 với khái niệm 9
    ])
    c.commit()
    assert [a.atom_id for a in r.expand_via_relations([3], CAU, limit=5)] == [10, 2]
    assert r.expand_via_relations([], CAU) == []
