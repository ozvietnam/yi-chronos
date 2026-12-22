"""ADR-0006 — dịch lại từ chữ Hán: tách trang, cổng kiểm bản dịch, nạp vào kho và khôi phục.

Không gọi máy dịch, không cần mạng, không đụng kho thật: mọi thứ dựng trong tmp_path.
"""
import importlib.util
import json
import sqlite3
import sys
from pathlib import Path

import pytest

from engine.atomization import ghim as G

GOC = Path(__file__).resolve().parents[1]


def _nap_module(ten: str):
    spec = importlib.util.spec_from_file_location(ten, GOC / "scripts" / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


D = _nap_module("dich_lai_tu_chu_han")
N = _nap_module("nap_ban_dich_lai")


# ───────────────────────── tách trang ─────────────────────────
def test_doc_trang_tach_me_quet_khi_page_idx_quay_ve_0(tmp_path):
    (tmp_path / "s_middle.json").write_text(json.dumps({"pdf_info": [{"page_idx": i} for i in (0, 1, 2, 0, 1)]}))
    (tmp_path / "s_content_list.json").write_text(json.dumps([
        {"type": "text", "text": "甲", "page_idx": 0}, {"type": "text", "text": "乙", "page_idx": 2},
        {"type": "text", "text": "丙", "page_idx": 0}, {"type": "text", "text": "丁", "page_idx": 1}]))
    trang = D.doc_trang(tmp_path)
    assert {p: [k["text"] for k in v] for p, v in trang.items()} == {1: ["甲"], 3: ["乙"], 4: ["丙"], 5: ["丁"]}


def test_lam_sach_bo_dau_trang_so_trang_giu_de_muc_va_ten_hinh():
    khoi = [{"type": "text", "text": "O皇极经世书今说"}, {"type": "text", "text": "观物内篇十二 二六九"},
            {"type": "text", "text": "〇四九0 五 0"}, {"type": "text", "text": ""},
            {"type": "text", "text": "第十四节 是知我亦人也", "text_level": 2},
            {"type": "text", "text": "是知我亦人也，人亦我也，我与人皆物也。"},
            {"type": "image", "image_caption": ["图1-2 经世天地四象图一"]}, {"type": "image", "image_caption": []},
            {"type": "table", "table_caption": [], "table_body": "<table><tr><td>乾</td></tr></table>"}]
    assert [(d["loai"], d["zh"][:6]) for d in D.lam_sach(khoi)] == [
        ("de_muc", "第十四节 是"), ("doan", "是知我亦人也"), ("hinh", "图1-2 经"), ("bang", "<table")]


def test_noi_cau_keo_phan_con_lai_cua_cau_ve_trang_truoc():
    trang = {1: [{"loai": "doan", "zh": "此所以能用天下之目，为己之目，其目无所不观矣；用天下之"}],
             2: [{"loai": "doan", "zh": "耳，为己之耳。"}, {"loai": "doan", "zh": "下一段。"}],
             3: [{"loai": "doan", "zh": "独立的一段。"}]}
    D.noi_cau(trang)
    assert trang[1][0]["zh"].endswith("用天下之耳，为己之耳。")
    assert [d["zh"] for d in trang[2]] == ["下一段。"]          # đoạn đã kéo hết thì bỏ
    assert trang[3][0]["zh"] == "独立的一段。"                    # trang trước kết câu thì không kéo


# ───────────────────────── cổng kiểm bản dịch ─────────────────────────
@pytest.mark.parametrize("zh, vi, mong", [
    ("是知我亦人也，人亦我也，我与人皆物也。", "Vậy biết ta cũng là người, người cũng là ta, ta với người đều là vật.", None),
    ("是知我亦人也，人亦我也，我与人皆物也。", "Biết rằng tao cũng là người, người cũng là tao.", "xưng hô sai giọng"),
    ("邵氏伯温以为：镜子为人工制造，故照物时或有差。", "Ông cho rằng gương do người làm nên soi vật có khi lệch.", "thiếu tên «Bá Ôn»"),
    ("乌足以尽天下之物哉，此所以不如水也。", "Sao đủ để 尽 hết vật trong thiên hạ, vì thế không bằng nước.", "chữ Hán ngoài ngoặc"),
    ("故君子之患,在蔽于我，众人之患，在蔽于物。", "Lưu ý: câu này nói về cái ta. Cái lo của quân tử là bị cái ta che.", "lời người dịch"),
    ("天地万物之理，吾心与天下之人所同然者也，故能以一心观万心。", "Lý.", "độ dài lệch"),
    ("此节论「一」字之义。", "Tiết này bàn nghĩa chữ «nhất» (一).", None),               # chữ Hán trong ngoặc là hợp lệ
])
def test_kiem_bat_dung_loi_da_gap(zh, vi, mong):
    co = D.kiem([{"loai": "doan", "zh": zh, "vi": vi}])
    assert (co == []) if mong is None else any(mong in c for c in co), co


def test_ghep_bao_lech_so_doan_va_ghi_tep_song_ngu(tmp_path, capsys):
    (tmp_path / "p0001.han.json").write_text(json.dumps({"trang": 1, "doan": [{"loai": "doan", "zh": "道为天地之本。"}]}))
    (tmp_path / "p0002.han.json").write_text(json.dumps({"trang": 2, "doan": [{"loai": "doan", "zh": "甲。"}, {"loai": "doan", "zh": "乙。"}]}))
    (tmp_path / "p0001.vi.json").write_text(json.dumps({"may": "thu", "doan": ["Đạo là gốc của trời đất."], "ngo_quet": []}))
    (tmp_path / "p0002.vi.json").write_text(json.dumps({"doan": ["chỉ một đoạn"]}))
    assert D.ghep(tmp_path, [1, 2, 3]) == 2                       # trang 2 lệch số đoạn, trang 3 chưa có
    ra = capsys.readouterr().out
    assert "tr.2: LỆCH SỐ ĐOẠN" in ra and "tr.3: CHƯA CÓ" in ra
    d = json.loads((tmp_path / "p0001.json").read_text())
    assert d["doan"][0] == {"loai": "doan", "zh": "道为天地之本。", "vi": "Đạo là gốc của trời đất."} and d["co"] == []
    assert not (tmp_path / "p0002.json").exists()


# ───────────────────────── nạp vào kho + khôi phục ─────────────────────────
CU = "<!-- page 7 -->\n\nCon quạ nào đủ để tận hết vật trong thiên hạ. Nước chứa đựng hình của muôn vật."
MOI = [{"loai": "de_muc", "zh": "第十三节 夫鉴之所以能为明者", "vi": "Tiết 13. Gương sở dĩ sáng được"},
       {"loai": "doan", "zh": "乌足以尽天下之物哉。", "vi": "Sao đủ để xét hết vật trong thiên hạ."}]


@pytest.fixture()
def kho(tmp_path):
    conn = sqlite3.connect(tmp_path / "wiki.sqlite3")
    conn.executescript("""
        CREATE TABLE chunks_v2 (chunk_id INTEGER PRIMARY KEY, book_corpus_id TEXT, page_start INTEGER, text TEXT, atom_q_str TEXT);
        CREATE TABLE chunk_classifications (cc_id INTEGER PRIMARY KEY, chunk_id INTEGER, founder_verified INTEGER DEFAULT 0);
        CREATE TABLE atomic_questions (atom_id INTEGER PRIMARY KEY, chunk_id INTEGER, cc_id INTEGER, question_text TEXT,
                                       source_quote TEXT, founder_verified INTEGER DEFAULT 0);
    """)
    G.dam_bao_bang(conn)
    conn.execute("INSERT INTO chunks_v2 VALUES (10, 'sach', 7, ?, 'câu hỏi cũ')", (CU,))
    conn.execute("INSERT INTO chunks_v2 VALUES (11, 'sach', 8, 'trang khác, không đụng', NULL)")
    conn.execute("INSERT INTO chunk_classifications VALUES (5, 10, 0)")
    conn.executemany("INSERT INTO atomic_questions VALUES (?,?,?,?,?,?)", [
        (1, 10, 5, "q1", "Con quạ nào đủ để tận hết vật trong thiên hạ", 1),
        (2, 10, 5, "q2", "Nước chứa đựng hình của muôn vật", 0),
        (3, 10, 5, "q3 đã bị bác từ trước", "Con quạ nào", -1),
        (4, 11, None, "q4 trang khác", "trang khác", 1)])
    luc = 1
    conn.executemany(N._SQL_GHIM, [(1, "nguyen_van", "chunks_v2", 10, 18, 62, 100.0, G.BAN, luc),
                                   (2, "nguyen_van", "chunks_v2", 10, 64, 96, 100.0, G.BAN, luc),
                                   (4, "nguyen_van", "chunks_v2", 11, 0, 10, 100.0, G.BAN, luc)])
    conn.commit()
    return conn


def _trang_thai(conn):
    return {"van": conn.execute("SELECT chunk_id, text, atom_q_str FROM chunks_v2 ORDER BY 1").fetchall(),
            "fv": conn.execute("SELECT atom_id, founder_verified FROM atomic_questions ORDER BY 1").fetchall(),
            "cc": conn.execute("SELECT cc_id, founder_verified FROM chunk_classifications ORDER BY 1").fetchall(),
            "ghim": conn.execute("SELECT atom_id, ghim, nguon_id, tu, den FROM atom_ghim ORDER BY 1").fetchall()}


def test_nap_thay_chu_trang_cho_y_cu_nghi_va_giu_ban_cu(kho):
    truoc = _trang_thai(kho)
    tk = N.nap(kho, "sach", {7: {"trang": 7, "may": "thu", "doan": MOI}}, "lo-1")
    assert tk["trang"] == 1 and tk["y_cu_cho_nghi"] == 2 and tk["phan_loai_cu"] == 1
    van = kho.execute("SELECT text FROM chunks_v2 WHERE chunk_id=10").fetchone()[0]
    assert van == "<!-- page 7 -->\n\n## Tiết 13. Gương sở dĩ sáng được\n\nSao đủ để xét hết vật trong thiên hạ.\n"
    assert dict(kho.execute("SELECT loai, van FROM chunk_ban WHERE chunk_id=10 AND loai != 'phan_loai_cu'")) == {
        "ban_viet_cu": CU, "nguyen_van_han": "<!-- page 7 -->\n\n## 第十三节 夫鉴之所以能为明者\n\n乌足以尽天下之物哉。\n"}
    # ý đang sống của trang → -1, có sổ; ý đã bị bác từ trước và ý trang khác: nguyên
    assert kho.execute("SELECT atom_id, founder_verified FROM atomic_questions ORDER BY 1").fetchall() == [(1, -1), (2, -1), (3, -1), (4, 1)]
    assert kho.execute("SELECT atom_id, fv_cu, fv_moi, ghim FROM atom_ghim_ha_dau WHERE lo='lo-1' ORDER BY 1").fetchall() == [
        (1, 1, -1, "nguyen_van"), (2, 0, -1, "nguyen_van")]
    assert kho.execute("SELECT founder_verified FROM chunk_classifications WHERE cc_id=5").fetchone()[0] == -1
    # ghim của ý cũ không còn trỏ toạ độ vào chữ mới như thể là lời sách
    assert all(g not in G.LA_LOI_SACH for (g,) in kho.execute("SELECT ghim FROM atom_ghim WHERE atom_id IN (1,2,3)"))
    assert _trang_thai(kho)["ghim"][-1] == truoc["ghim"][-1]      # ghim trang khác không đổi
    with pytest.raises(ValueError, match="đã nạp"):
        N.nap(kho, "sach", {7: {"trang": 7, "doan": MOI}}, "lo-1")


def test_nap_hong_giua_chung_thi_khong_doi_gi(kho):
    truoc = _trang_thai(kho)
    with pytest.raises(ValueError, match="trang 9"):
        N.nap(kho, "sach", {7: {"trang": 7, "doan": MOI}, 9: {"trang": 9, "doan": MOI}}, "lo-2")
    assert _trang_thai(kho) == truoc
    assert kho.execute("SELECT COUNT(*) FROM chunk_ban").fetchone()[0] == 0


def test_khoi_phuc_tra_ve_nhu_truoc_va_cho_y_moi_nghi(kho):
    truoc = _trang_thai(kho)
    N.nap(kho, "sach", {7: {"trang": 7, "doan": MOI}}, "lo-3")
    # giả lập bước tách ý mới sau khi nạp
    kho.execute("INSERT INTO chunk_classifications VALUES (6, 10, 0)")
    kho.execute("INSERT INTO atomic_questions VALUES (9, 10, 6, 'q mới', 'Sao đủ để xét hết vật trong thiên hạ', 0)")
    kho.commit()
    tk = N.khoi_phuc(kho, "lo-3")
    assert tk["y_cu_tra_dau"] == 2 and tk["y_moi_cho_nghi"] == 1
    sau = _trang_thai(kho)
    assert sau["van"] == truoc["van"]
    assert sau["fv"] == truoc["fv"] + [(9, -1)]
    assert sau["cc"] == truoc["cc"] + [(6, -1)]
    assert [g[:2] for g in sau["ghim"] if g[0] in (1, 2, 4)] == [(1, "nguyen_van"), (2, "nguyen_van"), (4, "nguyen_van")]
    assert kho.execute("SELECT COUNT(*) FROM chunk_ban").fetchone()[0] == 0
    assert kho.execute("SELECT COUNT(*) FROM atom_ghim_ha_dau WHERE lo='lo-3'").fetchone()[0] == 0


# ───────────────────────── ý đã cho nghỉ không được hiện ra ─────────────────────────
def test_hoang_cuc_khong_trich_y_da_cho_nghi(tmp_path, monkeypatch):
    """Ý cũ của trang đã dịch lại mang founder_verified = -1: máy Hoàng Cực không được trích nữa."""
    from engine.hoang_cuc import cast
    db = tmp_path / "wiki.sqlite3"
    conn = sqlite3.connect(db)
    conn.executescript("""
        CREATE TABLE chunks_v2 (chunk_id INTEGER PRIMARY KEY, book_corpus_id TEXT, page_start INTEGER);
        CREATE TABLE atomic_questions (atom_id INTEGER PRIMARY KEY, chunk_id INTEGER, question_text TEXT,
                                       source_quote TEXT, founder_verified INTEGER DEFAULT 0);
        CREATE VIRTUAL TABLE atomic_questions_fts USING fts5(question_text, content='atomic_questions', content_rowid='atom_id');
    """)
    conn.execute("INSERT INTO chunks_v2 VALUES (1, ?, 293)", (cast.CORPUS,))
    for aid, cau, fv in ((1, "lấy vật xem vật là gì bản cũ", -1), (2, "lấy vật xem vật là gì bản mới", 0), (3, "lấy vật xem vật đã duyệt", 1)):
        conn.execute("INSERT INTO atomic_questions VALUES (?, 1, ?, 'trích', ?)", (aid, cau, fv))
        conn.execute("INSERT INTO atomic_questions_fts (rowid, question_text) VALUES (?, ?)", (aid, cau))
    conn.commit()
    conn.close()
    monkeypatch.setattr(cast, "DB_PATH", db)
    assert sorted(a["atom_id"] for a in cast._related_atoms(["lấy vật xem vật"])) == [2, 3]


def test_parse_json_chua_duoc_ngoac_thang_khong_thoat_trong_cau_trich(monkeypatch):
    """Máy tách ý hay đổi “ ” thành " ngay trong chuỗi → JSON vỡ; bộ đọc phải nhờ được thư viện chữa JSON,
    và khi máy không có thư viện ấy (CI, máy chủ) thì báo lỗi như cũ chứ không nổ."""
    import types
    from engine.atomization.atomizer import parse_json
    hong = '{"atomic_questions": [{"question": "Chữ tận nghĩa là gì?", "source_quote": "chữ "tận" mà Thiệu Tử nói"}]}'
    da_goi = []

    def loads(chuoi):
        da_goi.append(chuoi)
        return {"atomic_questions": [{"question": "Chữ tận nghĩa là gì?", "source_quote": "chữ tận mà Thiệu Tử nói"}]}

    monkeypatch.setitem(sys.modules, "json_repair", types.SimpleNamespace(loads=loads))
    kq, loi = parse_json("Đây là kết quả:\n" + hong)
    assert loi is None and kq["atomic_questions"][0]["question"] == "Chữ tận nghĩa là gì?"
    assert da_goi == [hong]                                                   # chỉ đưa phần từ { tới } cho bộ chữa
    assert parse_json('{"a": 1}') == ({"a": 1}, None) and len(da_goi) == 1     # JSON lành thì không đụng bộ chữa
    monkeypatch.setitem(sys.modules, "json_repair", types.SimpleNamespace(loads=lambda c: []))
    assert parse_json(hong)[0] is None                                        # chữa ra thứ không phải object → vẫn là lỗi
    monkeypatch.setitem(sys.modules, "json_repair", None)                     # máy không có thư viện
    kq, loi = parse_json(hong)
    assert kq is None and loi.startswith("JSONDecodeError after repair")


def test_tach_y_chay_tiep_trang_do_va_don_phan_loai_mo_coi(kho, tmp_path):
    """Lượt 2 hỏng để lại phân loại không có ý: lần chạy sau vẫn phải nhặt lại đúng trang đó, và chỉ trang đó."""
    N.nap(kho, "sach", {7: {"trang": 7, "doan": MOI}}, "lo-4")
    kho.execute("INSERT INTO chunk_classifications VALUES (6, 10, 0)")       # phân loại mồ côi của lần chạy hỏng
    kho.commit()
    db = Path(kho.execute("PRAGMA database_list").fetchone()[2])
    goi = []

    class MayGia:
        def atomize_chunk(self, cid, van, sach, skip_if_exists):
            goi.append((cid, skip_if_exists))
            c = sqlite3.connect(db)
            c.execute("INSERT INTO chunk_classifications VALUES (7, ?, 0)", (cid,))
            c.execute("INSERT INTO atomic_questions VALUES (9, ?, 7, 'q mới', 'Sao đủ để xét hết vật trong thiên hạ', 0)", (cid,))
            c.commit(); c.close()
            return type("KQ", (), {"atomic_questions": [{}], "error": None})()

    assert N.tach_y(db, "sach", "lo-4", may_tach=MayGia()) == {"trang_xong": 1, "y_moi": 1}
    assert goi == [(10, False)]
    assert kho.execute("SELECT cc_id, founder_verified FROM chunk_classifications ORDER BY 1").fetchall() == [(5, -1), (6, -1), (7, 0)]
    assert N.tach_y(db, "sach", "lo-4", may_tach=MayGia()) == {}             # đã có ý còn sống → không chạy lại
    assert goi == [(10, False)]


def test_y_moi_khong_co_cau_trich_thi_cho_nghi_va_khong_song_lai_khi_khoi_phuc(kho):
    N.nap(kho, "sach", {7: {"trang": 7, "doan": MOI}}, "lo-6")
    kho.execute("INSERT INTO atomic_questions VALUES (9, 10, NULL, 'hỏi suông', '  ', 0)")
    kho.execute("INSERT INTO atomic_questions VALUES (12, 10, NULL, 'q mới', 'Sao đủ để xét hết vật trong thiên hạ', 0)")
    kho.execute("INSERT INTO atomic_questions VALUES (13, 11, NULL, 'trang khác, không thuộc lô', '', 0)")
    kho.commit()
    assert N.loc_y_rong(kho, "lo-6") == 1 and N.loc_y_rong(kho, "lo-6") == 0
    assert kho.execute("SELECT atom_id, founder_verified FROM atomic_questions WHERE atom_id IN (9, 12, 13) ORDER BY 1").fetchall() == [(9, -1), (12, 0), (13, 0)]
    assert kho.execute("SELECT lo, atom_id, fv_cu, fv_moi FROM atom_ghim_ha_dau WHERE atom_id = 9").fetchall() == [("lo-6-loc", 9, 0, -1)]
    N.khoi_phuc(kho, "lo-6")
    assert kho.execute("SELECT atom_id, founder_verified FROM atomic_questions WHERE atom_id IN (9, 12) ORDER BY 1").fetchall() == [(9, -1), (12, -1)]


# ───────────────────────── mang lô sang kho khác (máy chủ) ─────────────────────────
def _hai_kho(kho, tmp_path):
    """Kho nguồn đã nạp lô + có ý mới; kho đích là bản chép từ TRƯỚC khi nạp."""
    import shutil
    nguon = Path(kho.execute("PRAGMA database_list").fetchone()[2])
    dich = tmp_path / "dich.sqlite3"
    kho.commit()
    shutil.copy2(nguon, dich)
    N.nap(kho, "sach", {7: {"trang": 7, "doan": MOI}}, "lo-5")
    kho.execute("INSERT INTO chunk_classifications VALUES (6, 10, 0)")
    kho.execute("INSERT INTO atomic_questions VALUES (9, 10, 6, 'q mới', 'Sao đủ để xét hết vật trong thiên hạ', 0)")
    kho.execute(N._SQL_GHIM, (9, "nguyen_van", "chunks_v2", 10, 51, 87, 100.0, G.BAN, 2))
    kho.execute("UPDATE chunks_v2 SET atom_q_str='q mới' WHERE chunk_id=10")
    # một ý mới không có câu trích: đã cho nghỉ ở kho nguồn, không được sang kho đích (cả dòng ý lẫn dòng ghim)
    kho.execute("INSERT INTO atomic_questions VALUES (14, 10, 6, 'hỏi suông', '', 0)")
    kho.execute(N._SQL_GHIM, (14, "rong", None, None, None, None, None, G.BAN, 2))
    kho.commit()
    assert N.loc_y_rong(kho, "lo-5") == 1
    return kho, sqlite3.connect(dich)


def test_goi_ap_sang_kho_dich_cho_ra_dung_trang_thai_cua_kho_nguon(kho, tmp_path):
    nguon, dich = _hai_kho(kho, tmp_path)
    goi = json.loads(json.dumps(N.xuat_goi(nguon, "lo-5"), ensure_ascii=False))     # qua JSON như khi chép tệp
    assert N.kiem_goi(dich, goi) == []
    assert N.ap_goi(dich, goi) == {"trang": 1, "y_cu_cho_nghi": 2, "y_moi": 1, "ghim": 4, "ghim_bo_qua": 1}
    a, b = _trang_thai(dich), _trang_thai(nguon)
    b["fv"] = [r for r in b["fv"] if r[0] != 14]
    b["ghim"] = [r for r in b["ghim"] if r[0] != 14]
    assert a == b
    for q in ("SELECT lo, chunk_id, loai, van FROM chunk_ban ORDER BY chunk_id, loai",
              "SELECT lo, atom_id, fv_cu, fv_moi, ghim FROM atom_ghim_ha_dau WHERE lo = 'lo-5' ORDER BY atom_id",
              "SELECT atom_id, chunk_id, cc_id, question_text, source_quote, founder_verified FROM atomic_questions WHERE atom_id != 14 ORDER BY atom_id"):
        assert dich.execute(q).fetchall() == nguon.execute(q).fetchall(), q
    assert dich.execute("SELECT COUNT(*) FROM atomic_questions WHERE atom_id = 14").fetchone() == (0,)
    assert dich.execute("SELECT COUNT(*) FROM atom_ghim WHERE atom_id = 14").fetchone() == (0,)
    assert N.kiem_goi(dich, goi) == ["lô lo-5 đã có ở kho đích"]


def test_goi_khong_ap_khi_kho_dich_khac_trang_thai_mong_doi(kho, tmp_path):
    nguon, dich = _hai_kho(kho, tmp_path)
    goi = N.xuat_goi(nguon, "lo-5")
    truoc = _trang_thai(dich)
    dich.execute("UPDATE chunks_v2 SET text = text || ' (ai đó đã sửa)' WHERE chunk_id=10")
    dich.execute("UPDATE atomic_questions SET founder_verified = 0 WHERE atom_id=1")          # sổ ghi fv_cu = 1
    dich.execute("INSERT INTO atomic_questions VALUES (9, 11, NULL, 'ý khác đã chiếm mã 9', 'x', 1)")
    dich.commit()
    vuong = N.kiem_goi(dich, goi)
    assert len(vuong) == 3 and "tr.7" in vuong[0] and "1 ý cũ" in vuong[1] and "atom_id" in vuong[2], vuong
    with pytest.raises(ValueError, match="không áp được"):
        N.ap_goi(dich, goi)
    assert dich.execute("SELECT 1 FROM sqlite_master WHERE name='chunk_ban'").fetchone() is None   # chưa đụng gì
    assert _trang_thai(dich)["cc"] == truoc["cc"]


def _them_cot(conn):
    for cot in ("author_id INTEGER", "page_end INTEGER", "metadata_json TEXT"):
        conn.execute(f"ALTER TABLE chunks_v2 ADD COLUMN {cot}")
    conn.commit()


def test_sach_moi_tao_trang_roi_nap_va_khong_dung_sach_khac(kho):
    _them_cot(kho)
    truoc, trang = _trang_thai(kho), {33: {"trang": 33, "doan": MOI}, 34: {"trang": 34, "doan": MOI}}
    assert N.do(kho, "toan-thu-han", trang)["thieu_chunk"] == [33, 34]
    assert N.do(kho, "toan-thu-han", trang, sach_moi=True)["trang_se_tao"] == 2
    with pytest.raises(ValueError, match="trang 33"):
        N.nap(kho, "toan-thu-han", trang, "lo-moi")                 # không nói rõ là sách mới thì thiếu trang vẫn là lỗi
    tk = N.nap(kho, "toan-thu-han", trang, "lo-moi", tac_gia=135, lech_trang=16, nguon_han="hai máy đọc, người soi ảnh")
    assert tk["trang_tao_moi"] == tk["trang"] == 2 and tk["y_cu_cho_nghi"] == 0
    dong = kho.execute("SELECT chunk_id, author_id, page_start, page_end, metadata_json, text FROM chunks_v2 WHERE book_corpus_id='toan-thu-han' ORDER BY page_start").fetchall()
    assert [d[1:5] for d in dong] == [(135, 33, 33, '{"trang_in": 17}'), (135, 34, 34, '{"trang_in": 18}')]
    assert "Sao đủ để xét hết vật" in dong[0][5]
    assert {g for (g,) in kho.execute("SELECT ghi_chu FROM chunk_ban WHERE loai='nguyen_van_han'")} == {"hai máy đọc, người soi ảnh"}
    sau = _trang_thai(kho)
    assert sau["van"][:2] == truoc["van"] and sau["fv"] == truoc["fv"]
    N.khoi_phuc(kho, "lo-moi")                                      # về rỗng, giữ mã trang; nạp lại dùng lại mã cũ
    assert {t for (t,) in kho.execute("SELECT text FROM chunks_v2 WHERE book_corpus_id='toan-thu-han'")} == {""}
    assert N.nap(kho, "toan-thu-han", trang, "lo-moi", tac_gia=135).get("trang_tao_moi", 0) == 0
    assert [c for (c,) in kho.execute("SELECT chunk_id FROM chunks_v2 WHERE book_corpus_id='toan-thu-han' ORDER BY page_start")] == [d[0] for d in dong]


def test_goi_sach_moi_tao_dung_ma_trang_o_kho_dich_va_dung_lai_khi_trung(kho, tmp_path):
    import shutil
    _them_cot(kho)
    dich_tep, trung_tep = tmp_path / "dich.sqlite3", tmp_path / "trung.sqlite3"
    for t in (dich_tep, trung_tep):
        shutil.copy2(kho.execute("PRAGMA database_list").fetchone()[2], t)
    N.nap(kho, "toan-thu-han", {33: {"trang": 33, "doan": MOI}}, "lo-moi", tac_gia=135)
    cid = kho.execute("SELECT chunk_id FROM chunks_v2 WHERE book_corpus_id='toan-thu-han'").fetchone()[0]
    kho.execute("INSERT INTO chunk_classifications VALUES (6, ?, 0)", (cid,))
    kho.execute("INSERT INTO atomic_questions VALUES (9, ?, 6, 'q mới', 'Sao đủ để xét hết vật trong thiên hạ', 0)", (cid,))
    kho.commit()
    goi = json.loads(json.dumps(N.xuat_goi(kho, "lo-moi"), ensure_ascii=False))
    dich, trung = sqlite3.connect(dich_tep), sqlite3.connect(trung_tep)
    assert N.kiem_goi(dich, goi) == [] and N.ap_goi(dich, goi)["y_moi"] == 1
    a, b = _trang_thai(dich), _trang_thai(kho)
    assert {k: a[k] for k in ("van", "fv", "cc")} == {k: b[k] for k in ("van", "fv", "cc")}
    trung.execute("INSERT INTO chunks_v2 (chunk_id, book_corpus_id, page_start, text) VALUES (?, 'sách khác', 1, 'x')", (cid,))
    trung.commit()
    assert "đã có mã" in N.kiem_goi(trung, goi)[0]


def test_xuat_doc_gom_trang_thanh_tep_doc_viet_tren_han_duoi(tmp_path):
    (tmp_path / "p0007.json").write_text(json.dumps({"trang": 7, "doan": MOI, "ngo_quet": ["đoạn 1: 鸟→乌"], "co": []}))
    tep = tmp_path / "doc" / "thu.md"
    assert D.xuat_doc(tmp_path, [6, 7], tep, "Thử") == 2                       # trang 6 chưa có thì bỏ qua
    van = tep.read_text()
    assert "## Tiết 13. Gương sở dĩ sáng được\n> 第十三节 夫鉴之所以能为明者" in van
    assert "Sao đủ để xét hết vật trong thiên hạ.\n\n> 乌足以尽天下之物哉。" in van
    assert "**tr.7**" in van and "*Ngờ bản quét:* đoạn 1: 鸟→乌" in van


def test_xuat_doc_gan_hinh_ve_lai_ngay_duoi_so_trang(tmp_path):
    """Trang có hình thì hình đứng trước chữ; trang chỉ có bảng đã gộp vào hình khác thì có dòng dẫn tới hình ấy."""
    ra = tmp_path / "ra"
    (ra / "hinh").mkdir(parents=True)
    for p in (80, 81, 82):
        (ra / f"p{p:04d}.json").write_text(json.dumps({"doan": [{"loai": "doan", "vi": f"Đoạn trang {p}.", "zh": "天地"}]}, ensure_ascii=False))
    (ra / "hinh" / "muc_luc.json").write_text(json.dumps(
        [{"tep": "h01-vong", "trang": [80], "nhac": [81], "ten": "Vòng tứ tượng", "thay_gi": "Tám quẻ chia hai nửa."}], ensure_ascii=False))
    tep = ra / "doc" / "thu.md"
    assert D.xuat_doc(ra, [80, 81, 82], tep, "Thử") == 3
    dong = tep.read_text().split("\n")
    i80, i81, i82 = dong.index("**tr.80**"), dong.index("**tr.81**"), dong.index("**tr.82**")
    assert dong[i80 + 2] == "![Hình 1. Vòng tứ tượng](../hinh/h01-vong.png)"
    assert dong.index("Đoạn trang 80.") > i80 + 2, "hình phải đứng trước chữ của trang"
    assert "hình 1" in dong[i81 + 2] and "(../hinh/h01-vong.png)" in dong[i81 + 2]
    assert dong[i82 + 2] == "Đoạn trang 82.", "trang không có hình thì không thêm gì"


def test_sao_luu_lay_ca_phan_chua_gop_cua_kho_wal(kho):
    """Kho thật chạy chế độ WAL: bản sao lưu phải có cả những dòng còn nằm trong tệp -wal."""
    db = Path(kho.execute("PRAGMA database_list").fetchone()[2])
    kho.commit()
    kho.execute("PRAGMA journal_mode=WAL")
    kho.execute("UPDATE atomic_questions SET founder_verified = 0 WHERE atom_id = 1")
    kho.commit()                                                   # nằm trong -wal, chưa gộp vào tệp chính
    ban = N.sao_luu(db)
    c = sqlite3.connect(ban)
    assert c.execute("SELECT founder_verified FROM atomic_questions WHERE atom_id = 1").fetchone() == (0,)
    assert c.execute("SELECT COUNT(*) FROM chunks_v2").fetchone() == kho.execute("SELECT COUNT(*) FROM chunks_v2").fetchone()


# ── nguồn chữ là bản hai máy đọc (doc_gg), người dịch soi ảnh ──
def test_doc_trang_gg_bo_dau_trang_so_trang_va_nhan_de_muc(tmp_path):
    def d(p, chu):
        return json.dumps({"trang_pdf": p, "trang_in": str(p - 16), "chu": chu}, ensure_ascii=False)
    f = tmp_path / "trang.jsonl"
    f.write_text("\n".join([d(17, "原书说明\n太微赋\n斗数至玄至微,理旨难明。\n1"), d(18, "原书说明\n命宫逢之,必主凶亡2"),
                            d(19, "原书说明\n三方遇吉,富贵可期。\n3")]))
    t = D.doc_trang_gg(f)
    assert [(k["text"], k["de_muc"]) for k in t[17][:2]] == [("太微赋", True), ("斗数至玄至微,理旨难明。", False)]
    assert [k["zh"] for k in D.lam_sach(t[17])] == ["太微赋", "斗数至玄至微,理旨难明。"]
    assert [k["zh"] for k in D.lam_sach(t[18])] == ["命宫逢之,必主凶亡"]


def _trang_may(ra, p, zh):
    (ra / f"p{p:04d}.han.json").write_text(json.dumps({"trang": p, "doan": [{"loai": "doan", "zh": zh}]}, ensure_ascii=False))


def _trang_ban(ra, p, zh, **them):
    (ra / f"p{p:04d}.ban.json").write_text(json.dumps(
        {"doan": [{"loai": "doan", "zh": zh, "vi": "Một câu tiếng Việt vừa đủ dài để qua cổng kiểm."}], "ngo_quet": [], **them}, ensure_ascii=False))


def test_nhan_ban_ghi_so_cho_sua_chu_va_giu_ban_may(tmp_path):
    cau = "辰戌丑未四宫安命值之是为入庙更得三方吉化拱照尤美" * 2
    _trang_may(tmp_path, 46, cau + "绝地天年天似颜回")
    _trang_ban(tmp_path, 46, cau + "绝地天年夭似颜回")
    assert D.nhan_ban(tmp_path, [46]) == 0
    so = [json.loads(x) for x in (tmp_path / "_sua_han.jsonl").read_text().splitlines()]
    assert [(x["trang"], x["may"], x["nguoi"]) for x in so] == [(46, "天", "夭")] and "[夭]" in so[0]["quanh"]
    assert "天似颜回" in (tmp_path / "p0046.may.json").read_text() and "夭似颜回" in (tmp_path / "p0046.han.json").read_text()
    assert D.nhan_ban(tmp_path, [46]) == 0                      # chạy lại: vẫn so với bản máy đọc đầu tiên, không so với bản đã sửa
    assert len((tmp_path / "_sua_han.jsonl").read_text().splitlines()) == 1


def test_nhan_ban_khong_nhan_trang_rot_cau_tru_khi_da_doc_lai_tu_anh(tmp_path, capsys):
    may, rot = "一二三四五六七八九十" * 5, "一二三四五六七八九十" * 3
    _trang_may(tmp_path, 47, may)
    _trang_ban(tmp_path, 47, rot)
    assert D.nhan_ban(tmp_path, [47, 48]) == 2                  # 47 rớt câu, 48 chưa có
    assert "KHÔNG NHẬN" in capsys.readouterr().out and not (tmp_path / "p0047.vi.json").exists()
    _trang_ban(tmp_path, 47, rot, doc_lai_tu_anh=True)
    assert D.nhan_ban(tmp_path, [47]) == 0


@pytest.mark.parametrize("vi, co", [("Lông mày thanh, mày rộng, mắt đẹp mày thanh, tính tao nhã, phong tao, thanh tao.", False),
                                    ("Mày phải nghe ta.", True), ("Tao nói cho mà biết.", True)])
def test_giong_van_khong_bat_nham_long_may_va_tao_nha(vi, co):
    assert any("sai giọng" in x for x in D.kiem([{"loai": "doan", "zh": "眉清目秀", "vi": vi}])) == co
