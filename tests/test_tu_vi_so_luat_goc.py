"""Sổ luật gốc (ADR-0025): mọi phép an sao đang chạy phải có dòng trong sổ, và máy phải tính đúng như sổ.

`tinh` trong sổ chép từ SÁCH, không chép từ mã. Phép nào không gói được thành một dòng công thức thì có hàm riêng
ở dưới, viết theo lối của sách và cố ý khác lối tính của máy (ví dụ vị trí Tử Vi).
"""
import ast
import json
import pathlib
import random

import pytest

from engine.tu_vi.an_sao import (BRANCHES_TVI as CHI, STEMS_TVI as CAN, cast_la_so, luu_tinh_5_sao, nguyet_van_per_cung,
                                 tieu_han_for_age)

GOC = pathlib.Path(__file__).resolve().parent.parent
SO = json.loads((GOC / "data/tu_vi/so_luat_goc.json").read_text(encoding="utf-8"))
LUAT = {r["ten"][0]: r for r in SO["luat"]}
CUNG = ("Mệnh", "Huynh Đệ", "Phu Thê", "Tử Tức", "Tài Bạch", "Tật Ách", "Thiên Di", "Nô Bộc", "Quan Lộc", "Điền Trạch",
        "Phúc Đức", "Phụ Mẫu")


def _sinh():
    """Đủ 60 năm × 12 tháng × 12 giờ × 30 ngày thì quá nhiều; lấy mẫu cố định phủ hết từng yếu tố và nam nữ."""
    r = random.Random(1)
    bo = [dict(n=n, t=n % 12 + 1, d=n % 30 + 1, g=(n * 7) % 12, nam=bool(k)) for n in range(60) for k in (0, 1)]
    return bo + [dict(n=r.randrange(60), t=r.randint(1, 12), d=r.randint(1, 30), g=r.randrange(12), nam=r.random() < .5)
                 for _ in range(280)]


@pytest.fixture(scope="module")
def la():
    return [(s, cast_la_so(lunar_month=s["t"], lunar_day=s["d"], hour_branch=CHI[s["g"]], year_stem=CAN[s["n"] % 10],
                           year_branch=CHI[s["n"] % 12], gender="nam" if s["nam"] else "nữ")) for s in _sinh()]


NHOM = ("chinh_tinh", "phu_tinh", "sat_tinh", "sao_q2", "sao_le")


def _sao(ls):
    return {ten: i for k in NHOM for ten, i in ls[k].items()} | {"Mệnh": ls["menh_index"], "Thân": ls["than_index"]}


def _thuan(s):
    """Dương nam, âm nữ đi thuận."""
    return 1 if (s["n"] % 2 == 0) == s["nam"] else -1


def _theo_so(tinh, s):
    """Tính vị trí theo công thức trong sổ; `tu` là một chi hoặc một sao đã có dòng riêng."""
    if "can" in tinh:
        i = CHI.index(tinh["can"].split()[s["n"] % 10])
    elif "chi" in tinh:
        i = CHI.index(tinh["chi"].split()[s["n"] % 12])
    elif "sao" in tinh:
        (ten, he_so), = tinh["sao"].items()
        i = CHI.index(tinh["tu"]) + he_so * _vi_tri_so(ten, s)
    else:
        i = CHI.index(tinh["tu"]) if tinh["tu"] in CHI else _vi_tri_so(tinh["tu"].removesuffix(" (cung)"), s)
    return (i + tinh.get("chi_nam", 0) * (s["n"] % 12) + tinh.get("thang", 0) * (s["t"] - 1) + tinh.get("gio", 0) * s["g"]
            + tinh.get("ngay", 0) * (s["d"] - 1) + tinh.get("them", 0)) % 12


def _vi_tri_so(ten, s):
    return _tu_vi(s) if ten == "Tử Vi" else _theo_so(LUAT[ten]["tinh"], s)


# ── Phép viết riêng theo lối của sách ────────────────────────────────────────
def _can_cung(s, i):
    """五寅例: can ở cung Dần theo can năm, rồi thuận (Tý, Sửu đi sau Hợi)."""
    dau = {0: "Bính", 1: "Mậu", 2: "Canh", 3: "Nhâm", 4: "Giáp"}[s["n"] % 5]
    return (CAN.index(dau) + (i - 2) % 12) % 10


def _cuc(s):
    """甲乙錦江煙、丙丁沒谷田、戊己營堤柳、庚辛掛杖錢、壬癸林鐘滿: bộ của ba chữ là ngũ hành nạp âm."""
    m = _theo_so(LUAT["Mệnh"]["tinh"], s)
    ba = ["Kim Thủy Hỏa", "Thủy Hỏa Thổ", "Hỏa Thổ Mộc", "Thổ Mộc Kim", "Mộc Kim Thủy"][_can_cung(s, m) // 2].split()
    return {"Thủy": 2, "Mộc": 3, "Kim": 4, "Thổ": 5, "Hỏa": 6}[ba[m // 2 % 3]]


def _tu_vi(s):
    """六五四三二，酉午亥辰丑: số dư chỉ cung khởi, thương số là số bước; chia hết thì khởi ở Dần."""
    cuc = _cuc(s)
    thuong, du = divmod(s["d"], cuc)
    if du == 0:
        return (CHI.index("Dần") + thuong - 1) % 12
    return (CHI.index("Dậu Ngọ Hợi Thìn Sửu".split()[6 - cuc:][du - 1]) + thuong) % 12


def _k_muoi_hai_cung(s, ls):
    m = _theo_so(LUAT["Mệnh"]["tinh"], s)
    return {p["name"]: p["branch_index"] for p in ls["palaces"]} == {c: (m - i) % 12 for i, c in enumerate(CUNG)}


def _k_can_cung(s, ls):
    return all(CAN.index(p["can"]) == _can_cung(s, p["branch_index"]) for p in ls["palaces"])


def _k_cuc(s, ls):
    return ls["cuc"] == _cuc(s)


def _k_tu_vi(s, ls):
    return ls["chinh_tinh"]["Tử Vi"] == _tu_vi(s)


def _k_triet(s, ls):
    return set(ls["triet"]) == {CHI.index(c) for c in ["Thân Dậu", "Ngọ Mùi", "Thìn Tỵ", "Dần Mão", "Tý Sửu"][s["n"] % 5].split()}


def _k_tuan(s, ls):
    """Đếm can từ năm sinh tới Quý, hai cung kế tiếp là Tuần Không."""
    quy = s["n"] % 12 + 9 - s["n"] % 10
    return set(ls["tuan"]) == {(quy + 1) % 12, (quy + 2) % 12}


def _k_truong_sinh(s, ls):
    ten = "Trường Sinh,Mộc Dục,Quan Đới,Lâm Quan,Đế Vượng,Suy,Bệnh,Tử,Mộ,Tuyệt,Thai,Dưỡng".split(",")
    dau = CHI.index({2: "Thân", 3: "Hợi", 4: "Tỵ", 5: "Thân", 6: "Dần"}[_cuc(s)])
    return ls["trang_sinh"] == {t: (dau + _thuan(s) * i) % 12 for i, t in enumerate(ten)}


def _k_dai_han(s, ls):
    m = _theo_so(LUAT["Mệnh"]["tinh"], s)
    return [(d["branch_index"], d["start_age"]) for d in ls["dai_van"]] == [((m + _thuan(s) * k) % 12, _cuc(s) + 10 * k) for k in range(12)]


def _k_tieu_han(s, ls):
    dau = CHI.index("Tuất Mùi Thìn Sửu".split()[s["n"] % 4])
    chieu = 1 if s["nam"] else -1
    nam, gioi = CHI[s["n"] % 12], "nam" if s["nam"] else "nữ"
    return all(tieu_han_for_age(nam, gioi, a) == (dau + chieu * (a - 1)) % 12 for a in (1, 2, 13, 37)) and all(
        ls["tieu_van"][(dau + chieu * k) % 12] == CHI[(s["n"] + k) % 12] for k in range(12))


def _k_cung_thang(s, ls):
    gieng = _theo_so(LUAT["Đẩu Quân"]["tinh"], s)
    return nguyet_van_per_cung(CHI[s["n"] % 12], s["t"], CHI[s["g"]]) == {(gieng + k) % 12: k + 1 for k in range(12)}


def _k_sao_luu(s, ls):
    return luu_tinh_5_sao(CAN[s["n"] % 10]) == {t: _theo_so(LUAT[t]["tinh"], s) for t in luu_tinh_5_sao("Giáp")}


def _k_tu_hoa(s, ls):
    """Từng ô theo từng sách đã có tests riêng cho bảng phái; ở đây chỉ giữ một câu quyết không sách nào chép khác."""
    chung = {"Giáp": "Liêm Trinh,Phá Quân,Vũ Khúc,Thái Dương", "Ất": "Thiên Cơ,Thiên Lương,Tử Vi,Thái Âm",
             "Bính": "Thiên Đồng,Thiên Cơ,Văn Xương,Liêm Trinh", "Đinh": "Thái Âm,Thiên Đồng,Thiên Cơ,Cự Môn",
             "Kỷ": "Vũ Khúc,Tham Lang,Thiên Lương,Văn Khúc", "Tân": "Cự Môn,Thái Dương,Văn Khúc,Văn Xương", "Quý": "Phá Quân,Cự Môn,Thái Âm,Tham Lang"}.get(CAN[s["n"] % 10])
    return chung is None or list(ls["tu_hoa"].values()) == chung.split(",")


def _k_do_sang(s, ls):
    from engine.tu_vi.mieu_vuong_ham import muc_theo_sach
    return all(d["level"] == muc_theo_sach(sao, CHI[ls["chinh_tinh"][sao]], "tan_bien") for sao, d in ls["do_sang"].items())


@pytest.mark.parametrize("ten", list(LUAT))
def test_may_tinh_dung_nhu_so(la, ten):
    r = LUAT[ten]
    tinh = r["tinh"]
    for s, ls in la:
        if "rieng" in tinh:
            assert globals()["_k_" + tinh["rieng"]](s, ls), (ten, s)
        elif "vong" in tinh:
            dau, chieu = _theo_so(tinh, s), _thuan(s) if tinh.get("chieu") == "am_duong" else 1
            assert ls[tinh["khoa"]] == {t: (dau + chieu * i) % 12 for i, t in enumerate(tinh["vong"].split(","))}, (ten, s)
        elif "khoa" in tinh:
            i = _theo_so(LUAT["Mệnh"]["tinh"], s) if "chi_menh" in tinh else s["n"] % 12
            assert ls[tinh["khoa"]] == (tinh.get("chi_menh") or tinh["chi_ten"]).split(",")[i], (ten, s)
        else:
            assert _sao(ls)[ten] == _theo_so(tinh, s), (ten, s)


def test_moi_sao_tren_la_deu_co_dong_trong_so(la):
    co = {t for r in SO["luat"] for t in r["ten"]}
    assert set(_sao(la[0][1])) <= co, sorted(set(_sao(la[0][1])) - co)
    vong = {k for k in la[0][1] if k.endswith("_belt")}
    assert vong == {r["tinh"]["khoa"] for r in SO["luat"] if "vong" in r["tinh"]}


def test_moi_ham_an_sao_deu_co_dong_trong_so():
    """Thêm một phép an sao mà không ghi sổ thì cổng đỏ."""
    co = {h for r in SO["luat"] for h in r["ham"]} | set(SO["khong_phai_phep_an"])
    thay = set()
    for mo_dun in ("an_sao", "sao_q3", "tu_hoa_phai"):
        cay = ast.parse((GOC / f"engine/tu_vi/{mo_dun}.py").read_text(encoding="utf-8"))
        thay |= {f"{mo_dun}.{n.name}" for n in cay.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")}
    assert thay <= co, sorted(thay - co)
    import importlib
    for h in co:
        duoi, ten = h.rsplit(".", 1)
        assert hasattr(importlib.import_module("engine.tu_vi." + duoi), ten), h


def test_moi_dong_deu_co_nguon():
    for r in SO["luat"]:
        assert r["nguon"], r["ten"]
        assert {n["sach"] for n in r["nguon"] + r.get("khac", [])} <= set(SO["sach"]), r["ten"]


def test_hai_ban_viet_lai_khop_ban_chinh(la):
    """Vòng Trường Sinh và Lộc Tồn còn một bản nữa dùng mã không dấu; hai bản phải cho cùng một cung."""
    from engine.tu_vi.paradigm.tam_hop_loc import LOC_TON_VI_TRI
    from engine.tu_vi.paradigm.trang_sinh import CHI_RING, TRANG_SINH_VI, an_trang_sinh
    can_ma, cuc_ma = list(LOC_TON_VI_TRI), {2: "thuy_nhi_cuc", 3: "moc_tam_cuc", 4: "kim_tu_cuc", 5: "tho_ngu_cuc", 6: "hoa_luc_cuc"}
    for s, ls in la:
        can = can_ma[s["n"] % 10]
        assert CHI_RING.index(LOC_TON_VI_TRI[can]) == ls["sat_tinh"]["Lộc Tồn"]
        kia = an_trang_sinh(cuc_ma[ls["cuc"]], can, "M" if s["nam"] else "F")
        assert {TRANG_SINH_VI[k].replace("Tràng", "Trường"): CHI_RING.index(v) for k, v in kia.items()} == ls["trang_sinh"]


# ── Hỏa Tinh, Linh Tinh: lá an theo Trung Châu, màn hình ghi chú chỗ đặt của sách khác ──
def _loi_hoa_linh(can, chi, gio, gioi):
    from engine.tu_vi.hoa_linh_phai import cac_loi
    return {l["ten"]: (l["hoa"], l["linh"]) for l in cac_loi(can, chi, gio, gioi)}


def test_hoa_linh_dung_vi_du_lam_san_trong_sach():
    # «Trung Châu» quyển 1 trang 74: người năm Nhâm Thìn giờ Mão, Hỏa ở Tỵ, Linh ở Sửu.
    assert _loi_hoa_linh("Nhâm", "Thìn", "Mão", "nam")["Trung Châu"] == ("Tỵ", "Sửu")
    # Lối «Toàn Thư» dừng ở cung theo chi năm; 147 chỗ đọc được trên lá mẫu: tests/test_la_so_mau_toan_thu.py.
    assert _loi_hoa_linh("Nhâm", "Thìn", "Mão", "nam")["Toàn Thư"] == ("Dần", "Tuất")
    # «Tân Biên» trang 13: trai năm Dần (dương nam) thì Hỏa từ Sửu đi thuận, Linh từ Mão đi nghịch; âm nam, dương nữ đảo lại.
    assert _loi_hoa_linh("Giáp", "Dần", "Mão", "nam")["Phần lớn sách Việt"] == ("Thìn", "Tý")
    assert _loi_hoa_linh("Giáp", "Dần", "Mão", "nữ")["Phần lớn sách Việt"] == ("Tuất", "Ngọ")
    assert _loi_hoa_linh("Ất", "Mão", "Sửu", "nữ")["Phần lớn sách Việt"] == ("Tuất", "Dậu")


def test_la_so_va_ghi_chu_noi_cung_mot_cho(la):
    khac = 0
    for s, ls in la:
        d = _loi_hoa_linh(CAN[s["n"] % 10], CHI[s["n"] % 12], CHI[s["g"]], "nam" if s["nam"] else "nữ")
        assert d["Trung Châu"] == (CHI[ls["sat_tinh"]["Hỏa Tinh"]], CHI[ls["sat_tinh"]["Linh Tinh"]])
        khac += len(set(d.values())) == 3
        if s["g"] == 0:
            assert len(set(d.values())) == 1        # giờ Tý: chưa đếm bước nào, cả ba lối trùng nhau
    assert khac > len(la) / 2
