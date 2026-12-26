"""ADR-0046: câu của «Tử Vi Hàm Số» bị máy nối sai tên cung ("Ở DI" thành Điền Trạch, "Ở HẠN" thành Tài Bạch) phải về đúng cung."""
import json
import sqlite3

from engine.tu_vi import sua_cung as S
from engine.tu_vi import van_han as V

DU = json.loads(S.TEP.read_text(encoding="utf-8"))
MA_CUNG = {"menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach", "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau"}


def test_bang_du_can_cu():
    for v in [*DU["dong"].values(), *DU["y"].values()]:
        assert v["de"] and 0 < v["trang"] < 300
        assert (v["cung"] in ("", [])) or "HẠN" not in v["de"], v           # câu về hạn không gắn vào cung gốc nào
    assert all(set(v["cung"]) <= MA_CUNG for v in DU["y"].values())
    assert all(bool(v["cung"]) == bool(v.get("dich")) and v["cung"] in v.get("dich", "") for v in DU["dong"].values())


def test_cau_da_dat_lai_dung_cung():
    assert any("chốn quyền quý" in d["dich"] for d in S.dong_dung_cung("Hóa Quyền", "Thiên Di"))
    assert S.dong_dung_cung("Hóa Quyền", "Điền Trạch") == [] and S.dong_dung_cung("Thiên Mã", "Tài Bạch") == []
    assert S.cung_cua_y(17804, ["tai_bach"]) == [] and S.cung_cua_y(1, ["tai_bach"]) == ["tai_bach"]
    assert S.sua_chu_y(17802, "a) Ở Điền Trạch (DI), Quan Lộc (QUAN): Thường xuất ngoại.") == "a) Ở Thiên Di, Quan Lộc: Thường xuất ngoại."


def test_doc_kho_thi_cau_sai_cung_khong_con(monkeypatch):
    """Kho nhỏ dựng theo đúng cột và mã dòng của kho thật, để bài chạy ở mọi máy."""
    kho = sqlite3.connect(":memory:", check_same_thread=False)
    kho.row_factory = sqlite3.Row
    kho.execute("CREATE TABLE sao_noi_dung (id INTEGER PRIMARY KEY, sao_vi TEXT, lop TEXT, cung TEXT, founder_verified INTEGER, "
                "dich_thuan_viet TEXT, quote_goc TEXT, nguon_book TEXT, nguon_loc TEXT)")
    kho.executemany("INSERT INTO sao_noi_dung VALUES (?, ?, 'cung', ?, 1, ?, '', 'tu-vi-ham-so', '')", [
        (14636, "Hóa Quyền", "Điền Trạch", "Hóa Quyền ở cung Điền Trạch: hay giao du chốn quyền quý."),
        (16081, "Thiên Mã", "Tài Bạch", "Thiên Mã ở cung Tài Bạch: hay có sự thay đổi nhà cửa."),
        (16082, "Thiên Mã", "Tài Bạch", "Ai nhiều phúc lộc là vì có Thiên Mã chiếu vào cung Tài Bạch."),
        (16087, "Thiên Mã", "Điền Trạch", "Thiên Mã ở cung Điền Trạch: làm đại sứ."),
    ])
    monkeypatch.setattr(V, "_db", lambda: kho)
    doc = lambda sao, cung: " ".join(d["dich"] for d in V._grounded_sao(sao, cung, limit=9) if d["lop"] == "cung")   # noqa: E731
    assert "chốn quyền quý" in doc("Hóa Quyền", "Thiên Di") and doc("Hóa Quyền", "Điền Trạch") == ""
    assert "phúc lộc" in doc("Thiên Mã", "Tài Bạch") and "thay đổi nhà cửa" not in doc("Thiên Mã", "Tài Bạch")
    assert "đại sứ" in doc("Thiên Mã", "Thiên Di") and doc("Thiên Mã", "Điền Trạch") == ""
