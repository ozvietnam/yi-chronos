"""ADR-0004 giai đoạn 1 — ghim nguồn. Khoá hành vi bằng DB tối thiểu dựng trong tmp_path.

Không phụ thuộc rapidfuzz: dải điểm gần đúng dùng bộ chấm giả (cham) để kết quả như nhau
trên máy dev (có rapidfuzz) và CI (difflib). Ca thật lấy từ kho chỉ dùng chuỗi rõ ràng.
"""
import sqlite3
import unicodedata

from engine.atomization import ghim as G


# ─────────────────────────────────────────────────────────────
# Chuẩn hoá + toạ độ
# ─────────────────────────────────────────────────────────────
def test_toa_do_cat_lai_dung_nguyen_van_qua_markdown_va_chu_thich():
    van = 'Mở đầu. **Thiên Phủ** là <!-- page 3 --> “kho  tàng”,\nchủ về tài lộc. Hết.'
    kq = G.ghim_vao_van('Thiên Phủ là "kho tàng", chủ về tài lộc', van)
    assert kq.ghim == "nguyen_van"
    cat = van[kq.tu:kq.den]
    assert cat.startswith("Thiên Phủ") and cat.endswith("tài lộc")
    assert G.chuan(cat) == G.chuan('Thiên Phủ là "kho tàng", chủ về tài lộc')
    assert G.lam_sach_hien_thi(cat) == "Thiên Phủ là “kho tàng”, chủ về tài lộc"


def test_nguon_nfd_van_ghim_dung_toa_do_tren_van_ban_goc():
    van = unicodedata.normalize("NFD", "Sao Thiên Tướng đắc địa tại Tỵ.")
    kq = G.ghim_vao_van("Thiên Tướng đắc địa", van)
    assert kq.ghim == "nguyen_van"
    assert unicodedata.normalize("NFC", van[kq.tu:kq.den]) == "Thiên Tướng đắc địa"


def test_chuan_bang_ban_cu_cua_cong_cu_do():
    """chuan() là MỘT nguồn: phải trùng hệt bản regex cũ (scripts/do_ghim_trich.py lần đầu)."""
    import re
    ngoac = str.maketrans({c: '"' for c in "“”「」『』《》"} | {c: "'" for c in "‘’"})

    def cu(s):
        s = unicodedata.normalize("NFC", s or "")
        s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
        s = re.sub(r"[*_#>`|\[\]]", "", s).translate(ngoac)
        return re.sub(r"[\"'\s]", "", s).lower()

    for s in ["", "A  b\tC", "**đậm** <!-- c -->x", "「天府」‘a’", "<!-- mở", "[x](y) > z | `k`",
              unicodedata.normalize("NFD", "Hỏa Tinh")]:
        assert G.chuan(s) == cu(s), s


# ─────────────────────────────────────────────────────────────
# Phân loại
# ─────────────────────────────────────────────────────────────
def _cham_co_dinh(diem):
    return lambda t, d: (float(diem), 0, min(len(t), len(d)))


NEO = "Tử Vi là đế tinh, chủ về quyền uy và phúc thọ, gặp Tả Hữu thì thành cách quân thần khánh hội."


def test_cac_dai_trang_thai():
    assert G.ghim_vao_van("", NEO).ghim == "rong"
    assert G.ghim_vao_van("Tử Vi là đế tinh", NEO).ghim == "nguyen_van"
    gd = G.ghim_vao_van("Tử Vi là đế tình", NEO, cham=_cham_co_dinh(95))
    assert gd.ghim == "gan_dung" and gd.tu is not None and gd.den > gd.tu
    assert G.ghim_vao_van("người có sao này hay làm lãnh đạo", NEO, cham=_cham_co_dinh(80)).ghim == "dien_giai"
    assert G.ghim_vao_van("người có sao này hay làm lãnh đạo", NEO, cham=_cham_co_dinh(40)).ghim == "khong_thay"
    # Đúc kết từ video: dưới ngưỡng gần đúng thì luôn là diễn giải
    assert G.ghim_vao_van("người có sao này hay làm lãnh đạo", NEO, la_video=True,
                          cham=_cham_co_dinh(40)).ghim == "dien_giai"
    # Neo chỉ có dấu trang
    assert G.ghim_vao_van("Tử Vi là đế tinh", "<!-- page 16 -->").ghim == "mat_neo"


def test_neo_ngan_sai_mot_chu_van_la_gan_dung_khong_phai_mat_neo():
    """Ca thật (atom 1056942): neo 38 ký tự, câu trích sai 1 chữ. Bản đầu xếp nhầm mat_neo."""
    kq = G.ghim_vao_van("Thái âm hợp văn khúc ư thê cung, hàn lâm than dị",
                        "Thái âm hợp văn khúc ư thê cung, hàn lâm thanh dị")
    assert kq.ghim == "gan_dung", kq


def test_cham_difflib_du_phong_khi_thieu_rapidfuzz():
    diem, a, b = G._cham_difflib("hanlamthanhdi", "thaiamhopvankhuchanlamthandi")
    assert diem >= 90 and b - a == len("hanlamthanhdi")
    assert G._cham_difflib("dai", "ngan")[0] < 90


# ─────────────────────────────────────────────────────────────
# Toàn kho + hạ dấu có sổ
# ─────────────────────────────────────────────────────────────
def _kho_thu(path):
    conn = sqlite3.connect(str(path))
    conn.executescript(
        """
        CREATE TABLE chunks_v2 (chunk_id INTEGER PRIMARY KEY, text TEXT, book_corpus_id TEXT,
                                page_start INTEGER, page_end INTEGER, atom_q_str TEXT);
        CREATE TABLE sao_noi_dung (id INTEGER PRIMARY KEY, quote_goc TEXT, dich_thuan_viet TEXT);
        CREATE TABLE atomic_questions (atom_id INTEGER PRIMARY KEY, question_text TEXT, chunk_id INTEGER,
            subject_identifiers TEXT, from_category TEXT, source_quote TEXT, confidence REAL,
            founder_verified INTEGER, cc_id INTEGER, section_id TEXT);
        CREATE TABLE chunk_classifications (cc_id INTEGER PRIMARY KEY, is_chu_the INTEGER,
            is_cong_thuc INTEGER, is_luan_giai INTEGER, is_to_hop INTEGER, is_kinh_nghiem INTEGER,
            format_style TEXT);
        CREATE TABLE atom_commentaries (commentary_id INTEGER PRIMARY KEY, atom_id INTEGER UNIQUE,
            han_viet_explain TEXT, viet_thuan TEXT, nguyen_ly TEXT, vi_du_doi_song TEXT,
            cross_school_notes TEXT, iron_rule_warning TEXT, extracted_by TEXT, confidence REAL,
            founder_verified INTEGER);
        CREATE VIRTUAL TABLE atomic_questions_fts USING fts5(question_text);
        """
    )
    conn.executemany("INSERT INTO chunks_v2 VALUES (?,?,?,1,1,'')", [
        (1, NEO, "tu-vi-sach-a"),
        (2, "<!-- page 16 -->", "tu-vi-sach-a"),
        (3, "hôm nay mình nói về sao tử vi, ngôi sao quan trọng nhất trong mười bốn chính tinh nhé các bạn",
         "tu-vi-bon-ba-tiktok"),
        (4, "[Kho nội-dung-sao tổng hợp có nguồn]", "sao_noi_dung_synth"),
    ])
    conn.execute("INSERT INTO sao_noi_dung VALUES (7, 'Ân Quang thuộc dương hỏa, chủ vinh dự', NULL)")
    conn.executemany(
        "INSERT INTO atomic_questions (atom_id, question_text, chunk_id, source_quote, founder_verified,"
        " subject_identifiers, confidence) VALUES (?,?,?,?,?,'{}',0.9)", [
            (1, "tuvi mot", 1, "Tử Vi là đế tinh, chủ về quyền uy", 1),           # nguyên văn
            (2, "tuvi hai", 2, "gặp Tả Hữu thì thành cách quân thần khánh hội", 1),  # neo lệch → tìm lại
            (3, "tuvi ba", 1, "Tử Vi khiến người ta có uy quyền lớn", 1),         # diễn giải → hạ
            (4, "tuvi bon", 3, "Tác giả cho rằng Tử Vi là sao quan trọng nhất", 1),  # video → hạ
            (5, "tuvi nam", 4, "Ân Quang thuộc dương hỏa", 1),                    # kho nội-dung-sao
            (6, "tuvi sau", 1, "", 0),                                            # rỗng
            (7, "tuvi bay", 1, "Thất Sát gặp Kình Dương thì yểu", 1),             # bịa → hạ
            (8, "tuvi tam", 2, "Phá Quân thủ mệnh", 0),                           # mất neo
        ])
    conn.execute("INSERT INTO atomic_questions_fts(rowid, question_text) SELECT atom_id, question_text"
                 " FROM atomic_questions")
    conn.commit()
    return conn


_DIEM = {G.chuan("Tử Vi khiến người ta có uy quyền lớn"): 80.0}


def _cham_thu(t, d):
    return _DIEM.get(t, 40.0), 0, min(len(t), len(d))


def test_toan_kho_phan_loai_dung_va_tat_dinh(tmp_path):
    conn = _kho_thu(tmp_path / "kho.sqlite3")
    kq = G.tinh_ghim_toan_kho(conn, cham=_cham_thu)
    assert {a: k.ghim for a, k in kq.items()} == {
        1: "nguyen_van", 2: "nguyen_van", 3: "dien_giai", 4: "dien_giai",
        5: "nguyen_van", 6: "rong", 7: "khong_thay", 8: "mat_neo"}
    assert (kq[2].nguon, kq[2].nguon_id) == ("chunks_v2", 1), "neo lệch phải ghim lại vào đoạn thật"
    assert (kq[5].nguon, kq[5].nguon_id) == ("sao_noi_dung.quote_goc", 7)
    assert NEO[kq[2].tu:kq[2].den] == "gặp Tả Hữu thì thành cách quân thần khánh hội"
    # Dựng lại = y hệt (cổng GĐ1: chạy lại ra cùng số)
    assert G.tinh_ghim_toan_kho(conn, cham=_cham_thu) == kq


def test_ha_dau_co_so_ap_dung_lai_va_khoi_phuc(tmp_path):
    conn = _kho_thu(tmp_path / "kho.sqlite3")
    G.ghi_ghim(conn, G.tinh_ghim_toan_kho(conn, cham=_cham_thu))

    def fv(a):
        return conn.execute("SELECT founder_verified FROM atomic_questions WHERE atom_id=?", (a,)).fetchone()[0]

    assert G.ha_dau(conn, "lo1", "thu") == [3, 4, 7]
    assert [fv(a) for a in (1, 2, 3, 4, 5, 7)] == [1, 1, 0, 0, 1, 0]
    assert conn.execute("SELECT count(*) FROM atom_ghim_ha_dau WHERE lo='lo1'").fetchone()[0] == 3

    # Máy chủ: DB còn dấu cũ → áp lô từ sổ đã chép sang
    conn.execute("UPDATE atomic_questions SET founder_verified=1 WHERE atom_id IN (3,4,7)")
    conn.commit()
    assert G.ap_dung_lo(conn, "lo1") == 3 and fv(3) == 0

    # Chạy lại không hạ lần nữa; CEO duyệt lại atom 3 thì giữ nguyên
    assert G.ha_dau(conn, "lo2", "thu") == []
    conn.execute("UPDATE atomic_questions SET founder_verified=1 WHERE atom_id=3")
    conn.commit()
    assert G.ha_dau(conn, "lo3", "thu") == []

    # Khôi phục: chỉ ý chưa ai sửa (4, 7); atom 3 đã duyệt lại → không đụng
    assert G.khoi_phuc(conn, "lo1") == 2
    assert [fv(a) for a in (3, 4, 7)] == [1, 1, 1]
    assert conn.execute("SELECT count(*) FROM atom_ghim_ha_dau").fetchone()[0] == 0


def test_ha_dau_ca_mot_cuon_khong_dung_cuon_khac(tmp_path):
    conn = _kho_thu(tmp_path / "kho.sqlite3")

    def fv():
        return dict(conn.execute("SELECT atom_id, founder_verified FROM atomic_questions"))

    truoc = fv()
    assert G.ha_dau_theo_sach(conn, "tu-vi-sach-a", "phien_am", "bản phiên âm") == [1, 2, 3, 7]
    assert {a for a, v in fv().items() if v != truoc[a]} == {1, 2, 3, 7}      # sách khác (4, 5) và ý chưa duyệt (6, 8) giữ nguyên
    assert G.ha_dau_theo_sach(conn, "tu-vi-sach-a", "phien_am_2", "thu") == []

    # CEO đọc lại và duyệt ý 1: lần chạy sau không hạ nữa, khôi phục cũng không đụng
    conn.execute("UPDATE atomic_questions SET founder_verified=1 WHERE atom_id=1")
    conn.commit()
    assert G.ha_dau_theo_sach(conn, "tu-vi-sach-a", "phien_am_3", "thu") == []
    assert G.khoi_phuc(conn, "phien_am") == 3
    assert fv() == truoc


# ─────────────────────────────────────────────────────────────
# Đường truy xuất: sage + giao diện
# ─────────────────────────────────────────────────────────────
def test_retriever_va_expert_context_tach_loi_sach_voi_dien_giai(tmp_path):
    from engine.ai.expert_context import _fmt
    from engine.atomization.retriever import ChunkAtomRetriever

    db = tmp_path / "kho.sqlite3"
    conn = _kho_thu(db)
    # Chưa có bảng ghim → hành vi cũ, không vỡ
    hits = {h.atom_id: h for h in ChunkAtomRetriever(db).search_atom_fts("tuvi", limit=20)}
    assert hits[1].la_loi_sach is None and hits[3].la_loi_sach is None
    assert "  > Tử Vi khiến người ta" in _fmt([hits[3]], limit=3)

    G.ghi_ghim(conn, G.tinh_ghim_toan_kho(conn, cham=_cham_thu))
    r = ChunkAtomRetriever(db)
    hits = {h.atom_id: h for h in r.search_atom_fts("tuvi", limit=20)}
    assert hits[2].la_loi_sach is True
    assert hits[2].nguyen_van == "gặp Tả Hữu thì thành cách quân thần khánh hội"
    assert hits[5].nguyen_van == "Ân Quang thuộc dương hỏa", "đọc lại từ bảng sao_noi_dung"
    assert hits[3].la_loi_sach is False and hits[3].nguyen_van is None

    body = _fmt([hits[2], hits[3]], limit=3)
    assert "  > gặp Tả Hữu thì thành cách quân thần khánh hội" in body
    assert "  ~ (diễn giải, KHÔNG phải nguyên văn sách) Tử Vi khiến người ta" in body
    # Đường theo id (vector / lan cạnh) cũng mang trường ghim
    by_id = {h.atom_id: h for h in r._fetch_by_ids([2, 3], "q")}
    assert by_id[2].la_loi_sach is True and by_id[3].la_loi_sach is False


def test_chi_tiet_atom_cho_giao_dien_mang_truong_ghim(tmp_path):
    from engine.tu_vi.cross_school import _fetch_atom_details

    conn = _kho_thu(tmp_path / "kho.sqlite3")
    conn.row_factory = sqlite3.Row
    truoc = {d["atom_id"]: d for d in _fetch_atom_details(conn, [1, 3])}
    assert truoc[1]["la_loi_sach"] is None and "ghim_van" not in truoc[1]
    G.ghi_ghim(conn, G.tinh_ghim_toan_kho(conn, cham=_cham_thu))
    sau = {d["atom_id"]: d for d in _fetch_atom_details(conn, [1, 3])}
    assert sau[1]["la_loi_sach"] is True and sau[1]["nguyen_van"] == "Tử Vi là đế tinh, chủ về quyền uy"
    assert sau[3]["la_loi_sach"] is False and sau[3]["ghim"] == "dien_giai"


def test_tach_y_ghim_ngay_khi_ghi(tmp_path):
    """ADR-0004 điểm 5: ý mới vào kho có trạng thái ghim ngay."""
    from engine.atomization.atomizer import Atomizer

    conn = _kho_thu(tmp_path / "kho.sqlite3")
    conn.execute("INSERT INTO atomic_questions (atom_id, question_text, chunk_id, source_quote,"
                 " founder_verified) VALUES (20,'moi',1,'quyền uy và phúc thọ',0),"
                 " (21,'moi2',1,'chẳng có trong đoạn này đâu nhé bạn',0)")
    conn.commit()
    Atomizer._ghim_atoms(conn, 1, [20, 21], [{"source_quote": "quyền uy và phúc thọ"},
                                             {"source_quote": "chẳng có trong đoạn này đâu nhé bạn"}])
    rows = dict(conn.execute("SELECT atom_id, ghim FROM atom_ghim"))
    assert rows[20] == "nguyen_van" and rows[21] in G.KHONG_GHIM
