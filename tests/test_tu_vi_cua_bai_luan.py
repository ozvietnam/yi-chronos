"""ADR-0022: cửa để một ý trong kho sách vào được bài luận.

Ý đã LOẠI không vào; ý đã DUYỆT được mở cửa khi thẻ sao × cung lấy từ mục sách; câu không phải nguyên văn thì có nhãn ngay cạnh câu.
"""
import json
import re
import sqlite3
from pathlib import Path

import pytest

from engine.atomization import ghim as G
from engine.tinh_hoa.doc_cung import _gom_cau, nhan_loi
from engine.tinh_hoa.loi_de import de_doc, van_tay
from engine.tu_vi import cung_sao_mapping as cm
from engine.tu_vi.khop_la import IDX_TO_CHI, TEN_VN
from scripts import mo_cua_y_da_duyet as mo

GOC = Path(__file__).resolve().parents[1]
TC = "trung-chau-tu-vi-dau-so-2"


def _kho(tep, hang):
    """hang: [(mã, sách, trang, máy tách, dấu duyệt, câu gốc, thẻ)]"""
    c = sqlite3.connect(tep)
    c.executescript("""CREATE TABLE chunks_v2 (chunk_id INTEGER PRIMARY KEY, book_corpus_id TEXT, page_start INTEGER);
        CREATE TABLE atomic_questions (atom_id INTEGER PRIMARY KEY, chunk_id INTEGER, section_id TEXT, subject_identifiers TEXT, confidence REAL,
                                       founder_verified INTEGER, source_quote TEXT, extracted_by TEXT);
        CREATE TABLE atom_ghim (atom_id INTEGER, ghim TEXT);""")
    for ma, sach, trang, may, fv, cau, the in hang:
        c.execute("INSERT INTO chunks_v2 VALUES (?,?,?)", (ma, sach, trang))
        c.execute("INSERT INTO atomic_questions VALUES (?,?,NULL,?,0.9,?,?,?)", (ma, ma, json.dumps(the), fv, cau, may))
        c.execute("INSERT INTO atom_ghim VALUES (?, 'nguyen_van')", (ma,))
    c.commit()
    return c


@pytest.fixture
def cua(tmp_path, monkeypatch):
    def dung(hang, y=None):
        _kho(tmp_path / "k.sqlite3", hang).close()
        (tmp_path / "y.json").write_text(json.dumps({"y": y or {}}), encoding="utf-8")
        monkeypatch.setattr(cm, "DB_PATH", tmp_path / "k.sqlite3")
        monkeypatch.setattr(cm, "Y_MO_CUA", tmp_path / "y.json")
        monkeypatch.setattr(cm, "_MAPPING_CACHE", None)
        return cm.build_mapping()[0]
    yield dung


def test_y_da_loai_khong_vao_bai(cua):
    the = {"star_primary": ["thien_phu"], "palace": ["quan_loc"]}
    m = cua([(1, TC, 9, "sub-agent-a", 1, "a", the), (2, TC, 9, "sub-agent-a", 0, "b", the), (3, TC, 9, "sub-agent-a", -1, "c", the),
             (4, "tu-vi-dau-so-toan-thu-zh", 9, "legacy-q1q3-ingest", -1, "d", the)])
    assert [x["atom_id"] for x in m[("thien_phu", "quan_loc")]] == [1, 2]


def test_mo_cua_chi_nhan_y_da_duyet_va_cau_goc_chua_doi(cua):
    may = "lm_studio/may-khac"
    m = cua([(1, TC, 9, may, 1, "Câu một", {}), (2, TC, 9, may, 0, "Câu hai", {}), (3, TC, 9, may, -1, "Câu ba", {}), (4, TC, 9, may, 1, "Câu bốn đã sửa", {}),
             (5, TC, 9, may, 1, "Câu năm", {})],
            {str(i): {"van": van_tay(c), "sao": ["thien_phu"], "cung": "quan_loc"} for i, c in
             ((1, "Câu một"), (2, "Câu hai"), (3, "Câu ba"), (4, "Câu bốn"))})
    assert [x["atom_id"] for x in m[("thien_phu", "quan_loc")]] == [1]        # ý 5 không có trong bảng nên vẫn đứng ngoài


def test_cau_noi_ve_cap_sao_thi_la_phai_du_cap_cung_cung(cua):
    c = "“Tử Vi, Phá Quân” hay “Tử Vi, Thiên Tướng” gặp sát tinh, chủ về nhà ở cũ."
    m = cua([(1, TC, 9, "may-khac", 1, c, {})],
            {"1": {"van": van_tay(c), "sao": ["tu_vi"], "cung": "dien_trach", "cap": mo._cap_cung_cung(c, "tu_vi")}})
    assert sorted(x["combo_need"] for x in m[("tu_vi", "dien_trach")]) == [["pha_quan", "tu_vi"], ["thien_tuong", "tu_vi"]]
    assert all(x["combo_scope"] == "same" for x in m[("tu_vi", "dien_trach")])


# Chỗ đọc kho để đưa chữ cho khách hoặc cho máy viết đều phải bỏ ý đã loại. Chỗ được miễn ghi rõ lý do.
MIEN = {
    "engine/atomization/relations_extract.py": "dựng quan hệ giữa các ý, không đưa ra khách",
    "engine/atomization/atomizer.py": "đếm ý vừa tách",
    "engine/atomization/ghim.py": "đo và ghi sổ trên toàn kho",
    "engine/atomization/commentary_gen.py": "liệt kê ý chưa có lời giải",
    "engine/tu_vi/cross_school.py": "hai chỗ lấy chữ theo mã ý đã lọc ở cửa; chỗ tìm theo quan hệ thì có lọc",
    "engine/tu_vi/danh_muc.py": "chỉ đếm số câu cho chủ xem, có cột riêng cho ý đã loại; không trả chữ nào",
    "api/atomization.py": "bàn duyệt của chủ: phải thấy cả ý đã loại",
}


def test_moi_duong_doc_kho_deu_bo_y_da_loai():
    thieu = []
    for tep in [*(GOC / "engine").rglob("*.py"), *(GOC / "api").rglob("*.py")]:
        ten = tep.relative_to(GOC).as_posix()
        chu = tep.read_text(encoding="utf-8")
        for m in re.finditer(r"(?:FROM|JOIN)\s+atomic_questions(?:_fts)?\b", chu):
            doan = chu[max(0, m.start() - 1500):m.end() + 2500]
            if re.search(r"\bWHERE atom_id IN \(", chu[m.end():m.end() + 40]):      # tra thêm cột cho các mã đã lọc
                continue
            if ten not in MIEN and not re.search(r"founder_verified\s*(?:>=\s*0|=\s*1|>\s*0)", doan):
                thieu.append(f"{ten}:{chu[:m.start()].count(chr(10)) + 1}")
    assert not thieu, thieu
    of = (GOC / "engine/atomization/output_filler.py").read_text(encoding="utf-8")
    assert "WHERE aq.section_id = ? AND aq.founder_verified >= 0" in of


def test_tra_lai_y_bi_loai_oan_co_so_va_khoi_phuc_duoc(tmp_path):
    c = _kho(tmp_path / "k.sqlite3", [(1, "s", 1, "m", -1, "Câu một.", {}), (2, "s", 1, "m", -1, "Câu hai đã sửa.", {}), (3, "s", 1, "m", 1, "Câu ba.", {})])
    c.execute("DROP TABLE atom_ghim")
    fv = lambda: dict(c.execute("SELECT atom_id, founder_verified FROM atomic_questions"))  # noqa: E731
    ds = {1: van_tay("Câu một."), 2: van_tay("Câu hai."), 3: van_tay("Câu ba.")}
    assert G.tra_lai(c, ds, "lo", "thử") == [1] and fv() == {1: 0, 2: -1, 3: 1}
    assert G.tra_lai(c, ds, "lo2", "thử") == []
    assert G.khoi_phuc(c, "lo") == 1 and fv() == {1: -1, 2: -1, 3: 1}


@pytest.mark.parametrize("a, mong", [
    ({"la_loi_sach": True, "ghim": "nguyen_van"}, ""),
    ({"la_loi_sach": None, "ghim": None}, ""),                                   # kho chưa ghim: không nói gì hơn điều mình biết
    ({"la_loi_sach": False, "ghim": "dien_giai"}, "Diễn giải"),
    ({"la_loi_sach": False, "ghim": "khong_thay"}, "Chưa đối chiếu được với trang sách"),
    ({"la_loi_sach": False, "ghim": "mat_neo", "book_corpus_id": "tu-vi-dau-so-toan-thu-zh"}, ""),   # tên nguồn đã ghi "bản phiên âm"
])
def test_nhan_dung_canh_cau(a, mong):
    assert nhan_loi(a) == mong
    y = {"atom_id": 1, "source_quote": "Thiên Tướng ở cung Mệnh, người hiền hòa.", "page_start": 3, **a}
    cau, khac, chung = _gom_cau([(y, "trung_chau", "thien_tuong", False)], "menh")
    assert (cau or khac)[0]["nhan"] == mong
    assert bool(khac) == ("book_corpus_id" in a) and (not khac or khac[0]["vi"] == "phu_co")     # phiên âm: để ở nhóm phú cổ
    assert len(chung) == len(khac)                                 # nhưng vẫn làm chứng cho ý nhiều sách cùng nói
    _, khac, _ = _gom_cau([({**y, "source_quote": "Dễ bị tai biến, chết non."}, "trung_chau", "thien_tuong", False)], "menh")
    assert khac[0]["vi"] == "benh_nang" and khac[0]["nhan"] == mong


# ── Thẻ lấy từ mục sách ──
MUC = [{"muc": "4.1.1", "trang": 10, "sao": ["tu_vi"], "chi": ["ty", "ngo"]}, {"muc": "5.2.1", "trang": 20, "sao": ["tu_vi"], "cung": "huynh_de"},
       {"muc": "5.2.2", "trang": 23, "sao": ["thien_co"], "cung": "huynh_de"}]


@pytest.mark.parametrize("cau, trang, mong", [
    ("Tử Vi gặp Tả Phụ, chủ về được anh em giúp.", 21, ("5.2.1", "huynh_de")),
    ("Tử Vi gặp Tả Phụ, chủ về được anh em giúp.", 23, ("5.2.1", "huynh_de")),       # trang có tiêu đề mới: sao đầu câu quyết
    ("Thiên Cơ gặp sát tinh, chủ về anh em ít.", 23, ("5.2.2", "huynh_de")),
    ("Tử Vi thủ cung Phu Thê, chủ về bạn đời cứng cỏi.", 21, None),                  # đứng ở mục này mà nói cung khác
    ("Gặp Hỏa Tinh, Linh Tinh, chủ về anh em bất hòa.", 21, None),                   # không nói sao nào
    ("Tử Vi độc tọa, chủ về người tự trọng.", 12, ("4.1.1", "menh")),
    ("Tử Vi, Phá Quân đồng độ, chủ về người hay đổi.", 12, None),                    # mục nói Tử Vi đứng một mình
    ("Tử Vi gặp Tả Phụ, chủ về được giúp.", 99, None),
])
def test_the_lay_tu_muc_sach(cau, trang, mong):
    the = mo.the_trung_chau(cau, trang, MUC, 40)
    assert (the and (the["muc"], the["cung"])) == mong


@pytest.mark.parametrize("cau", [
    "đối với Thiên Đồng, Thái Âm phần nhiều đều cảm khái đời người là hư ảo, không thật.",                    # cắt từ giữa câu
    "Thái Dương thuộc loại \"bị gây lụy\", cần chú ý vấn đề sức khỏe và phương diện tiền bạc.",             # người đọc không biết mình loại nào
    "Thiên Tướng độc tọa ở hai cung Sửu hoặc Mùi, đối cung là Tử Vi, Phá Quân, cung tam hợp là Thiên Phủ.",  # chỉ tả thế đứng
    "Nếu là tinh hệ Liêm Trinh, Thất Sát thì càng đúng. Người này dễ bị thương do tai nạn.",                # dựa vào câu trước
    "Tử Vi đến cung hạn này chủ về được người nâng đỡ, việc làm nhiều thuận lợi.",                           # nói về vận
    "Ví dụ người này là Tử Vi thủ mệnh, có Tả Phụ, nên làm quan được lâu dài, yên ổn.",
])
def test_cau_doc_rieng_khong_hieu_thi_khong_mo_cua(cau):
    assert not mo.du_cau(cau)


def test_cau_tron_thi_duoc():
    assert mo.du_cau("Thiên Lương ở hai cung Tị hoặc Hợi, thủ cung sự nghiệp, không nên lộ mũi nhọn, nên đứng ở phía sau.")


def test_du_lieu_mo_cua_dung_khuon():
    y = json.loads((GOC / "data/tu_vi/y_mo_cua.json").read_text(encoding="utf-8"))["y"]
    assert len(y) > 350 and not mo.BO_TAY & {int(k) for k in y}
    for k, v in y.items():
        assert v["cung"] in mo.TEN_CUNG and set(v["sao"]) <= set(TEN_VN) and re.fullmatch(r"[0-9a-f]{10}", v["van"]), k
        assert set(v.get("chi", [])) <= set(IDX_TO_CHI) and all(len(c) > 1 for c in v.get("cap", [])), k
        assert not v.get("muc", "").startswith("4") or int(k) in mo.GIU_CHUONG_4, k      # chương 4 chỉ nhận câu đã đọc tay
    tra = json.loads((GOC / "data/tu_vi/y_tra_lai_toan_thu.json").read_text(encoding="utf-8"))["y"]
    assert len(tra) == 555 and not set(tra) & set(y)


def test_muc_luc_trung_chau_du_60_the_sao_va_tang_dan():
    muc = json.loads((GOC / "data/tu_vi/muc_trung_chau_q2.json").read_text(encoding="utf-8"))["muc"]
    c4, c5 = [m for m in muc if "chi" in m], [m for m in muc if "cung" in m]
    assert len(c4) == 60 and len(c5) == 163
    assert [m["trang"] for m in muc] == sorted(m["trang"] for m in muc)
    assert {m["cung"] for m in c5} == set(mo.TEN_CUNG)
    assert all(len(m["chi"]) == 2 and (IDX_TO_CHI.index(m["chi"][0]) - IDX_TO_CHI.index(m["chi"][1])) % 12 == 6 for m in c4)


def test_loi_thuong_khong_lap_chu():
    assert de_doc("Có cát tinh hội hợp hay vây chiếu.").count("chiếu tới") == 1
    assert "cha ông của cha ông" not in de_doc("Tổ nghiệp của cha ông để lại khó giữ.")
