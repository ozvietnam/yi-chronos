"""Đánh lại số bảng điều văn Thiết Bản theo vị trí in (ADR-0013). Kho tạm tự dựng, không chạm kho thật."""
import json
import sqlite3
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "scripts"))
import sua_dieu_van as S  # noqa: E402

KHUON = """
CREATE TABLE tabular_verses (
    verse_id INTEGER PRIMARY KEY AUTOINCREMENT, book_corpus_id TEXT NOT NULL, volume TEXT, seq_no INTEGER, seq_in_block INTEGER,
    seq_confidence TEXT NOT NULL DEFAULT 'counted', age_marks_raw TEXT, zh TEXT NOT NULL, vi TEXT, page_pdf INTEGER, line_ref TEXT,
    note TEXT, created_at INTEGER NOT NULL DEFAULT 0);
CREATE VIRTUAL TABLE tabular_verses_fts USING fts5(zh, vi, content='tabular_verses', content_rowid='verse_id', tokenize='unicode61');
CREATE TRIGGER i AFTER INSERT ON tabular_verses BEGIN
  INSERT INTO tabular_verses_fts(rowid, zh, vi) VALUES (new.verse_id, new.zh, new.vi); END;
CREATE TRIGGER u AFTER UPDATE ON tabular_verses BEGIN
  INSERT INTO tabular_verses_fts(tabular_verses_fts, rowid, zh, vi) VALUES('delete', old.verse_id, old.zh, old.vi);
  INSERT INTO tabular_verses_fts(rowid, zh, vi) VALUES (new.verse_id, new.zh, new.vi); END;
"""


@pytest.fixture()
def kho(tmp_path):
    f = tmp_path / "kho.sqlite3"
    c = sqlite3.connect(f)
    c.executescript(KHUON)
    # Sách để trống 2015; lần nhập cũ đếm dòng nên câu của 2016 bị ghi vào số 2015, câu của 2017 vào số 2016.
    for so, zh, vi in ((2014, "一轮明月", "Một vầng trăng sáng"), (2015, "名登金榜", "Tên đề bảng vàng"), (2016, "夫当入泮", None)):
        c.execute("INSERT INTO tabular_verses (book_corpus_id, volume, seq_no, zh, vi, page_pdf, note) VALUES (?,?,?,?,?,?,?)",
                  (S.BO, "丑集", so, zh, vi, 146, "ghi chú cũ"))
    c.commit()
    c.close()
    return f


def _goi(kho: Path) -> dict:
    c = sqlite3.connect(kho)
    cu = {so: (vid, dict(zip(S.COT, r))) for vid, so, *r in c.execute(
        f"SELECT verse_id, seq_no, {', '.join(S.COT.values())} FROM tabular_verses")}
    c.close()
    moi = {2014: {}, 2015: {"zh": "", "vi": None, "tin": "sach-de-trong"},
           2016: {"zh": "名登金榜", "vi": "Tên đề bảng vàng", "tin": "vi-tri-2", "tuoi": "17，18"}}
    return {"khuon": "goi_sua_dieu_van_v2", "lo": S.LO, "bo": S.BO,
            "dong": [{"verse_id": cu[s][0], "so": s, "can_cu": "docai+vision", "cu": cu[s][1], "moi": {**cu[s][1], **m}} for s, m in moi.items()]}


def _bang(kho: Path) -> list:
    c = sqlite3.connect(kho)
    ra = c.execute("SELECT * FROM tabular_verses ORDER BY verse_id").fetchall()
    c.close()
    return ra


def _tim(kho: Path, chu: str) -> list[int]:
    c = sqlite3.connect(kho)
    ra = [r[0] for r in c.execute("SELECT v.seq_no FROM tabular_verses_fts f JOIN tabular_verses v ON v.verse_id=f.rowid "
                                  "WHERE tabular_verses_fts MATCH ?", (chu,))]
    c.close()
    return ra


# ------------------------------------------------------------ ghi kho và trả lại

def test_chay_thu_khong_doi_gi(kho):
    truoc = _bang(kho)
    assert S.ap_goi(kho, _goi(kho), ghi=False) == {"sua": 2, "ghi": False}
    assert _bang(kho) == truoc


def test_ap_roi_tra_lai_dung_tung_o(kho):
    truoc = _bang(kho)
    S.ap_goi(kho, _goi(kho), ghi=True)
    c = sqlite3.connect(kho)
    sau = {r[0]: r[1:] for r in c.execute("SELECT seq_no, zh, vi, seq_confidence, age_marks_raw FROM tabular_verses")}
    c.close()
    assert sau[2015] == ("", None, "sach-de-trong", None)
    assert sau[2016] == ("名登金榜", "Tên đề bảng vàng", "vi-tri-2", "17，18")
    assert _tim(kho, "vàng") == [2016]                   # ô tìm kiếm đi theo số mới, không còn chỉ về số cũ
    assert S.khoi_phuc(kho, S.LO, ghi=True)["tra_lai"] == 2
    assert _bang(kho) == truoc
    assert _tim(kho, "vàng") == [2015]


def test_kho_da_doi_thi_dung_ca_goi(kho):
    goi = _goi(kho)
    c = sqlite3.connect(kho)
    c.execute("UPDATE tabular_verses SET vi='người khác vừa sửa' WHERE seq_no=2016")
    c.commit()
    c.close()
    truoc = _bang(kho)
    with pytest.raises(SystemExit, match="không còn như lúc lập gói"):
        S.ap_goi(kho, goi, ghi=True)
    assert _bang(kho) == truoc


# ------------------------------------------------------------ vị trí in → số điều

def test_so_theo_vi_tri_hang_trong_khong_an_so():
    neo = (5190, 0.5)                                    # hàng mười 5190 in ở giữa trang
    assert S.doc_so("五一九〇十") == 5190
    assert S.so_o(neo, 0.5)[0] == 5190
    assert S.so_o(neo, 0.5 - 9 * S.HANG)[0] == 5181      # hàng đầu của khối
    assert S.so_o(neo, 0.5 + S.HANG)[0] is None          # hàng trống ngăn hai khối
    assert S.so_o(neo, 0.5 + 2 * S.HANG)[0] == 5191
    assert S.so_o(neo, 0.5 - S.KHOI)[0] == 5180


# ------------------------------------------------------------ chọn chữ

def test_chon_chu():
    assert S.quyet("名登金榜", "名登金榜", "名登金傍", [], 4) == ("名登金榜", "docai+t6")
    assert S.quyet(None, "名登金榜", None, [], 4)[1] == "?mot_lan_doc"          # một lần đọc thì phải gắn cờ
    assert S.quyet(None, "名登金榜", None, ["名登金榜"], 4) == ("名登金榜", "docai+di_ban")
    assert S.quyet("甲乙丙丁", "名登金榜", "风花雪月", [], 4)[1] == "?khac_nhau"
    assert S.quyet(None, None, None, ["名登金榜"], 4) == (None, "khong_doc_duoc")
    assert S.quyet("父母全亡", "父母全亡", "父母仝亡", [], 4)[0] == "父母仝亡"   # chữ hiếm: máy chỉ kéo 仝 về 全


def test_cat_so_dinh_vao_loi():
    assert S.cat_theo_o("五四十九名登金榜", 4) == "名登金榜"
    assert S.cat_theo_o("三十五外子入数", 7) == "三十五外子入数"              # số nằm trong lời thì giữ
    assert S.chuan("夫当人泮") == "夫当入泮" and S.chuan("妻命已卯生") == "妻命己卯生"


def test_tuoi_chi_nhan_khi_tu_kiem_duoc():
    assert S.chot_tuoi({"docai": [17, 18]}, 2) == "17，18"
    assert S.chot_tuoi({"docai": [18]}, 2) is None                            # hai tầng mà chỉ đọc được một
    assert S.chot_tuoi({"docai": [17, 28]}, 2) is None                        # hai tuổi phải liền nhau
    assert S.chot_tuoi({"docai": [42], "vision": [43]}, 1) is None
    assert S.tuoi_cu("+1", 1) == "11" and S.tuoi_cu("+=", 1) == "12" and S.tuoi_cu("+", 1) is None        # máy đọc 十 thành dấu cộng
    assert S.tuoi_cu("四十二", 1) == "42" and S.tuoi_cu("33，34", 2) == "33，34" and S.tuoi_cu("rác", 1) is None


def test_tuoi_dinh_truoc_loi():
    assert S.bau_tuoi(["35", None, "35", "36"]) == "35" and S.bau_tuoi(["35", "36"]) is None and S.bau_tuoi([None]) is None
    assert S.tuoi_dinh("一四十九柳外莺啼", "柳外莺啼", 2541) == [49]             # 一 là số hàng, 四十九 là tuổi
    assert S.tuoi_dinh("一岁吹落黄花", "吹落黄花", 2408) == [1]
    assert S.tuoi_dinh("八岁吹落黄花", "吹落黄花", 2408) == []                  # 八 là số hàng, tuổi bị rớt: không đoán
    assert S.tuoi_dinh("五十五五十六时来运转", "时来运转", 2597) == [55, 56]


# ------------------------------------------------------------ lời dịch chỉ ở lại với đúng câu của nó

def test_go_so_hang_dinh_dau_loi_dich():
    assert S.go_so_hang("Bảy, phụ mẫu sinh vào năm kim hỏa", "父母生于金火之年", 11127) == "phụ mẫu sinh vào năm kim hỏa"
    assert S.go_so_hang("Bốn hai mươi lăm: Tên tiến vào Hiền quan", "名进贤关身沐皇恩", 12084) == "Tên tiến vào Hiền quan"
    for vi, zh in (("Ba con trai đưa về già", "三子送老"), ("Một vầng trăng sáng", "明月当空"), ("Năm nay chẳng yên", "今年不宁"),
                   ("Hai cha mẹ cùng mất", "父母仝亡"), ("Thất vọng trở về", "失意而归")):
        assert S.go_so_hang(vi, zh, 1003) == vi          # số là của câu, hoặc là chữ đồng âm: không gỡ


def test_loi_dich_tu_chu_doc_sai_thi_bo():
    assert S.lech_nang("妻命本属木", "妻命本属羊") and S.lech_nang("兄弟七人", "兄弟八人")
    assert not S.lech_nang("父母全属马", "父母仝属马")


def test_loi_dich_ghep_nham_cau_thi_bo():
    chu = [("春", "xuân"), ("花", "hoa"), ("月", "trăng"), ("风", "gió"), ("山", "núi"), ("水", "nước"), ("云", "mây"), ("雨", "mưa")]
    cap, so = {}, 1
    for i in range(8):
        for j in range(8):
            for k in range(8):
                if len({i, j, k}) == 3:
                    b = [chu[i], chu[j], chu[k], chu[(i + j + k) % 8]]
                    cap[so] = ("".join(x for x, _ in b), " ".join(y for _, y in b))
                    so += 1
    assert S.loc_loi_dich(cap) == {}
    cap[1] = (cap[1][0], "sấm chớp bão bùng")            # không từ nào thuộc về câu
    cap[2] = (cap[2][0], "còn 汉字")
    assert set(S.loc_loi_dich(cap)) == {1, 2}


# ------------------------------------------------------------ tệp phán quyết và máy tra

def test_phan_quyet_soi_anh_dung_khuon():
    cau = json.loads(S.PHAN_QUYET.read_text(encoding="utf-8"))["cau"]
    assert len(cau) > 250
    for so, chu in cau.items():
        assert S.SO_DAU <= int(so) <= S.SO_CUOI and S.chi_han(chu) == chu, so


def test_so_sach_de_trong_thi_tra_ban_khac(kho, monkeypatch):
    from engine.thiet_ban import lap_so
    S.ap_goi(kho, _goi(kho), ghi=True)
    monkeypatch.setattr(lap_so, "_DB_PATH", kho)
    assert lap_so.tra_dieu_van(2015) is None             # để trống và không có bản khác: không bịa câu
    c = sqlite3.connect(kho)
    c.execute("INSERT INTO tabular_verses (book_corpus_id, seq_no, zh) VALUES (?, 2015, '桃花流水')", (S.DO_GIAI,))
    c.commit()
    c.close()
    v = lap_so.tra_dieu_van(2015)
    assert v["zh"] == "桃花流水" and v["nguon"] != lap_so.tra_dieu_van(2016)["nguon"]


def test_muon_ban_dich_viet_chi_khi_khop_nguyen_van_zh(kho, monkeypatch):
    from engine.thiet_ban import lap_so
    monkeypatch.setattr(lap_so, "_DB_PATH", kho)
    c = sqlite3.connect(kho)
    # 4534: 图解 thiếu vi nhưng nguyên văn zh khớp tuyệt đối DB (bỏ dấu câu/khoảng trắng) → mượn vi an toàn
    c.execute(
        "INSERT INTO tabular_verses (book_corpus_id, seq_no, zh, vi) VALUES (?, 4534, '慷慨热心肠，为人无鄙吝。', NULL)",
        ("thiet-ban-than-so-tujie",),
    )
    c.execute(
        "INSERT INTO tabular_verses (book_corpus_id, seq_no, zh, vi) VALUES (?, 4534, '慷慨热心肠为人无鄙吝', 'Rộng rãi nhiệt tình, sống không hẹp hòi.')",
        ("thiet-ban-than-so",),
    )
    # 99998 (mẫu tổng hợp không nằm trong ban_dich_bo_sung.json): lệch 1 chữ ('绿' vs '绿衣') → tuyệt đối KHÔNG mượn vi (Iron Rule #3)
    c.execute(
        "INSERT INTO tabular_verses (book_corpus_id, seq_no, zh, vi) VALUES (?, 99998, '草色萋萋，东风吹绿。', '')",
        ("thiet-ban-than-so-tujie",),
    )
    c.execute(
        "INSERT INTO tabular_verses (book_corpus_id, seq_no, zh, vi) VALUES (?, 99998, '草色萋萋东风吹绿衣', 'Cỏ xanh gió đông thổi áo xanh.')",
        ("thiet-ban-than-so",),
    )
    # 2916: cùng zh nhưng age_marks lệch ('(4950)' vs '26') và vi có số nhúng → KHÔNG mượn vi
    c.execute(
        "INSERT INTO tabular_verses (book_corpus_id, seq_no, zh, vi, age_marks_raw) VALUES (?, 2916, '前去路迢迢，何须问变化。', NULL, '(4950)')",
        ("thiet-ban-than-so-tujie",),
    )
    c.execute(
        "INSERT INTO tabular_verses (book_corpus_id, seq_no, zh, vi, age_marks_raw) VALUES (?, 2916, '前去路迢迢何须问变化', 'Trước năm 26 đường đi xa xôi.', '26')",
        ("thiet-ban-than-so",),
    )
    # 1008: tujie có age_marks nhưng DB không có age_marks → vẫn mượn an toàn
    c.execute(
        "INSERT INTO tabular_verses (book_corpus_id, seq_no, zh, vi, age_marks_raw) VALUES (?, 1008, '得人轻借力，便是运通时。', NULL, '(2930)')",
        ("thiet-ban-than-so-tujie",),
    )
    c.execute(
        "INSERT INTO tabular_verses (book_corpus_id, seq_no, zh, vi, age_marks_raw) VALUES (?, 1008, '得人轻借力便是运通时', 'Được người giúp nhẹ, là lúc việc hanh thông.', NULL)",
        ("thiet-ban-than-so",),
    )
    c.commit()
    c.close()

    matched = lap_so.tra_dieu_van(4534, prefer_tujie=True)
    assert matched is not None
    assert matched["nguon"] == "图解"
    assert matched["zh"] == "慷慨热心肠，为人无鄙吝。"
    assert matched["vi"] == "Rộng rãi nhiệt tình, sống không hẹp hòi."

    mismatched = lap_so.tra_dieu_van(99998, prefer_tujie=True)
    assert mismatched is not None
    assert mismatched["nguon"] == "图解"
    assert mismatched["vi"] == ""

    age_conflict = lap_so.tra_dieu_van(2916, prefer_tujie=True)
    assert age_conflict is not None
    assert age_conflict["vi"] is None

    one_sided_age = lap_so.tra_dieu_van(1008, prefer_tujie=True)
    assert one_sided_age is not None
    assert one_sided_age["vi"] == "Được người giúp nhẹ, là lúc việc hanh thông."


def test_can_borrow_vi_chan_tu_tuoi_tieng_viet_va_bien_rong():
    from engine.thiet_ban.lap_so import _can_borrow_vi
    assert _can_borrow_vi("七四十二岁", "(7980)", "七四十二岁", "Bảy bốn mươi hai tuổi đã nói là chiều", "42") is False
    assert _can_borrow_vi("七四十二岁", "(7980)", "七四十二岁", "Tâm sáng giữ nhịp bền", "42") is True
    assert _can_borrow_vi("", None, "", "Câu mẫu", None) is False
    assert _can_borrow_vi("日照纱窗", None, "日照纱窗", "   ", None) is False
