"""ADR-0046: lời Trung Châu về các cung CỦA đại vận, lưu niên. Mốc ngoài mã là ba ví dụ làm trọn của chính sách."""
import json
import random
import re
import sqlite3

import pytest

from engine.tu_vi import luat_van as L
from engine.tu_vi import van_han as V
from engine.tu_vi.an_sao import BRANCHES_TVI
from engine.tu_vi.from_birth import cast_la_so_from_birth

DU = json.loads(L.TEP.read_text(encoding="utf-8"))
CHI = {c: i for i, c in enumerate(BRANCHES_TVI)}


def _tim(nam: int, dung) -> dict:
    """Lá đầu tiên sinh trong năm dương `nam` hợp điều kiện, dò theo ngày và giờ."""
    for thang in range(3, 13):
        for ngay in range(1, 29):
            for gio in range(0, 23, 2):
                for gioi in ("nam", "nữ"):
                    ls = cast_la_so_from_birth(birth_datetime_local=f"{nam}-{thang:02}-{ngay:02}T{gio:02}:30", gender=gioi)
                    if dung(ls):
                        return ls
    raise AssertionError("không có lá nào như ví dụ của sách")


def _o(ls: dict, *sao: str) -> set[int]:
    return {{**ls["chinh_tinh"], **ls["phu_tinh"], **ls["sat_tinh"]}[s] for s in sao}


def _van(ls: dict, chi: str) -> dict:
    return V.build_block(ls, "dai_van", cycle_index=next(d["cycle_index"] for d in ls["dai_van"] if d["branch"] == chi))


def _ma(blk: dict) -> set[int]:
    return {r["ma"] for r in blk["cung_van_rules"] + blk["cung_van_nang"]}


def test_vi_du_trang_134_135():
    """Thiên Đồng, Thái Âm thủ Mệnh ở Ngọ, sinh năm Bính, đại hạn Bính Thân: cung Sự Nghiệp của hạn mượn Đồng, Âm; cung Tài Bạch là Cơ, Lương."""
    ls = _tim(1986, lambda x: x["menh_index"] == CHI["Ngọ"] and _o(x, "Thiên Đồng", "Thái Âm") == {CHI["Ngọ"]})
    blk = _van(ls, "Thân")
    assert blk["tu_hoa_can"] == "Bính"
    theo = {r["ma"]: r for r in blk["cung_van_rules"]}
    assert theo[50005]["cung"] == "Cung Quan Lộc của đại vận" and theo[50005]["vi_tri"] == "Tý"
    assert theo[50006]["cung"] == "Cung Tài Bạch của đại vận" and theo[50006]["vi_tri"] == "Thìn"
    assert "mượn sao cung đối diện" in theo[50006]["vi_sao"]
    assert not {50005, 50006} & _ma(_van(ls, "Tuất"))            # hạn khác của cùng lá thì không có


def test_vi_du_trang_183_184():
    """Thái Âm thủ Mệnh ở Tỵ, sinh năm Tân, đại hạn Bính Thân: Tài Bạch của hạn có Liêm Trinh hóa Kỵ và Đà La, sách dặn đừng vội nói xấu."""
    ls = _tim(1981, lambda x: x["menh_index"] == CHI["Tỵ"] and _o(x, "Thái Âm") == {CHI["Tỵ"]})
    blk = _van(ls, "Thân")
    r = next(r for r in blk["cung_van_rules"] if r["ma"] == 50012)
    assert blk["tu_hoa_can"] == "Bính" and r["vi_tri"] == "Thìn"
    assert "Hóa Kỵ trong đại vận" in r["vi_sao"] and "Đà La của đại vận" in r["vi_sao"]


def test_vi_du_trang_398_399():
    """Tử Vi, Thiên Tướng và Đà La ở Mệnh cung Thìn, sinh năm Mậu, Linh Tinh ở Dần: năm Mậu Ngọ được tiền lớn mà không giữ được."""
    ls = _tim(1948, lambda x: x["menh_index"] == CHI["Thìn"] and _o(x, "Tử Vi", "Thiên Tướng", "Đà La") == {CHI["Thìn"]} and _o(x, "Linh Tinh") == {CHI["Dần"]})
    r = next(r for r in V.build_block(ls, "luu_nien", year=1978)["cung_van_rules"] if r["ma"] == 50022)
    assert r["cung"] == "Cung Phúc Đức của lưu niên" and r["vi_tri"] == "Thân"
    assert 50022 not in _ma(V.build_block(ls, "luu_nien", year=1979))


def test_moi_dong_cu_deu_co_noi_ve():
    """55 dòng cũ và 7 câu gõ sẵn: dòng nào cũng thành điều kiện, hoặc bỏ có lý do."""
    dung, bo = {c for d in DU["y"] for c in d["cu"]}, {b["cu"] for b in DU["bo"]}
    assert {c for c in dung | bo if isinstance(c, int)} == set(range(1, 56))
    assert not dung & bo and all(len(b["vi_sao"]) > 10 for b in DU["bo"])
    assert len({d["ma"] for d in DU["y"]}) == len(DU["y"])


def test_bang_doc_duoc_va_ten_sao_co_that():
    """Tên gõ sai thì câu không bao giờ hiện mà không báo lỗi, nên so với tên sao có trên lá thật."""
    ls = cast_la_so_from_birth(birth_datetime_local="1979-05-08T15:20", gender="nam")
    from engine.tu_vi.la_so_input_builder import build_la_so_input
    co = set().union(*L.La(build_la_so_input(ls, "nam")).cho) | {"v_thien_ma"} | {f"v_{s}" for s in L._LUU.values()} | {f"v_{h}" for h in L._HOA.values()}
    for d in L._bang():
        assert set(d["tang"]) <= set(L.TANG) and d["trang"] > 0
        assert all(c in L.THU_TU or c[1:] in co for c in d["cac_cung"]) and set(d["cac_goc"]) <= set(L.THU_TU)
        for dk in [*d["cac_dk"], *(x for g in d["cac_goc"].values() for x in g)]:
            for _, muc, ds in dk:
                if muc in ("chi", "gioi"):
                    continue
                for s in ds:
                    goc = re.sub(r"^[mh]_|^[nv]_(?=\w+_(loc|quyen|khoa|ky)$)", "", s)
                    goc = re.sub(r"_(loc|quyen|khoa|ky)$", "", goc) if s[:2] in ("n_", "v_") and goc != s else goc
                    assert s in co or goc in co, (d["ma"], s)


@pytest.fixture(scope="module")
def nhieu_la():
    rd = random.Random(46)
    return [cast_la_so_from_birth(birth_datetime_local=f"{rd.randint(1950, 2008)}-{rd.randint(1, 12):02}-{rd.randint(1, 28):02}T{rd.randint(0, 22):02}:30",
                                  gender=rd.choice(["nam", "nữ"])) for _ in range(150)]


def test_dung_cung_cua_van_va_co_that_tren_la(nhieu_la):
    """Lỗi cũ: gắn câu vào cung gốc cùng tên, và nêu sao không có ở đó."""
    dem, bo_cau = 0, set()
    for ls in nhieu_la:
        goc, ca = {p["name"]: p["branch_index"] for p in ls["palaces"]}, set()
        khoi = [V.build_block(ls, "dai_van", cycle_index=k) for k in range(2, 8)] + [V.build_block(ls, "luu_nien", year=y) for y in range(2024, 2030)]
        for blk in khoi:
            mc = CHI[blk["vi_tri"]]
            for r in blk["cung_van_rules"] + blk["cung_van_nang"]:
                dem += 1
                ca.add(r["ma"])
                i = CHI[r["vi_tri"]]
                if m := re.match(r"Cung (.+) của (đại vận|lưu niên)", r["cung"]):
                    assert (goc["Mệnh"] - goc[m[1]]) % 12 == (mc - i) % 12, r     # cùng khoảng cách tới Mệnh như trên lá gốc
                o = {k: {s for s, x in ls["chinh_tinh"].items() if x == k} for k in range(12)}
                sao = set().union(*(o[(i + k) % 12] or o[(i + k + 6) % 12] for k in (0, 4, 6, 8)))        # cung trống thì mượn cung đối diện
                phan_van = r["vi_sao"].split("; cung ")[0].split(" gặp ", 1)[1]
                assert all(s in sao for s in ls["chinh_tinh"] if s in phan_van), r
                assert not re.search(r"\b[vnmh]_|_", r["vi_sao"] + r["rule"]), r
        bo_cau.add(frozenset(ca))
    assert dem > 300 and len(bo_cau) > 100          # lá khác nhau phải ra bộ câu khác nhau


def test_cau_gap_o_nhieu_van_phai_ghi_ti_le(nhieu_la):
    """Câu khớp với hơn ba phần mười số vận thì ít nói riêng về ai: phải mang `hay_gap`; không câu nào quá sáu phần mười."""
    from collections import Counter
    n, dem, theo = Counter(), Counter(), {d["ma"]: d for d in DU["y"]}
    for ls in nhieu_la:
        for blk in [V.build_block(ls, "dai_van", cycle_index=k) for k in range(2, 8)] + [V.build_block(ls, "luu_nien", year=y) for y in range(2020, 2032)]:
            n[blk["tang"]] += 1
            for ma in _ma(blk):
                dem[blk["tang"], ma] += 1
    for (tang, ma), k in dem.items():
        assert k <= 0.6 * n[tang], (tang, ma, k, n[tang])
        assert k <= 0.3 * n[tang] or theo[ma].get("hay_gap"), (tang, ma, k, n[tang])


def test_thang_ngay_thi_khong_co_va_lo_de_rieng():
    ls = cast_la_so_from_birth(birth_datetime_local="1979-05-08T15:20", gender="nam")
    assert "cung_van_rules" not in V.build_block(ls, "luu_nguyet", year=2026, month=9)
    assert {d["ma"] for d in DU["y"] if d.get("nang")} == {50039, 50054}          # hai câu nói về tang


def test_may_viet_nhan_dung_cau_da_loc_va_khong_nhan_cau_nang(nhieu_la):
    from engine.tu_vi.khop_la import la_tu_input
    from engine.tu_vi.la_so_input_builder import build_la_so_input
    thay = 0
    for ls in nhieu_la[:40]:
        blk = V.build_block(ls, "luu_nien", year=2026)
        chu = V._nguon_gon(blk, la_tu_input(build_la_so_input(ls, ls["gender"])), ls)
        for r in blk["cung_van_rules"]:
            thay += 1
            assert f"- {r['cung']}: {r['rule']}" in chu
        assert all(r["rule"] not in chu for r in blk["cung_van_nang"])
    assert thay


def test_khong_chep_nguyen_van_sach_con_ban_quyen():
    """Kho mã để công khai (ADR-0038): bảng chỉ giữ ý rút gọn, không có đoạn dài trùng chữ với dòng gốc."""
    from engine.tu_vi.van_han import _db
    if _db() is None:
        return
    try:
        goc = " ".join(r[0] or "" for r in _db().execute("SELECT quote_goc FROM van_han_nguon"))
    except sqlite3.OperationalError:
        return
    goc = " ".join(re.findall(r"\w+", goc.lower()))
    for d in DU["y"]:
        tu = re.findall(r"\w+", d["loi"].lower())
        assert not any(" ".join(tu[i:i + 12]) in goc for i in range(len(tu) - 11)), d


def test_go_ghi_chu_cua_may_khoi_loi_sao():
    """Kho lời sao còn dính ghi chú lúc nhập ("ban tu-vi-ham-so ghi muc nay…"): không hiện cho khách, và không cắt lời sách."""
    go = V._bo_ghi_chu_may
    assert go("Thiên Mã ở cung Tài Bạch (ban tu-vi-ham-so ghi muc nay duoi tieu de 'Tai Bach (HAN)'): hay đổi chỗ làm.") == "Thiên Mã ở cung Tài Bạch: hay đổi chỗ làm."
    assert go("Thường là người làm công vụ (đại sứ, tùy viên...). [Ghi chu: ban tu-vi-ham-so o muc 'Y' xep Di/Quan.]") == "Thường là người làm công vụ (đại sứ, tùy viên...)."
    assert go("Con cái ngỗ nghịch. ('ngỡ' = ngỗ, lỗi OCR.)") == "Con cái ngỗ nghịch."
    assert go("Quan lộc (công danh) tốt [Tân Biên].") == "Quan lộc (công danh) tốt [Tân Biên]."
