"""ADR-0030: lời sách về hạn (Hàm Số) và bốn mươi Hóa diệu (Trung Châu): đúng trang, đúng thế sao, lời nặng để riêng."""
import json
import random
import re
from pathlib import Path

import pytest

from engine.atomization import output_filler_v2 as O
from engine.tu_vi import hoa_dieu, khop_la, loi_han, toan_thu_q2, toan_thu_q3_sau, van_han
from engine.tu_vi.from_birth import cast_la_so_from_birth, tuoi_mu
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.tu_hoa_phai import PHAI, bang_tu_hoa
from engine.tu_vi.van_han import van_han_luan
from engine.tu_vi.viet_names import vi_star

HAN = json.loads(loi_han.TEP.read_text(encoding="utf-8"))["y"]
HOA = json.loads(hoa_dieu.TEP.read_text(encoding="utf-8"))["y"]
SAU = json.loads(toan_thu_q3_sau.TEP.read_text(encoding="utf-8"))
NANG = re.compile(r"chết|suối vàng|Nam Kha|cõi âm|mất mạng|ám sát|ở tù|bị tù|có tang|chịu tang|mù mắt|tội đồ|nhà tan", re.I)


@pytest.fixture(scope="module")
def nhieu_la():
    rd = random.Random(30)
    ra = []
    for g in ("nam", "nữ"):
        for _ in range(30):
            s = f"{rd.randint(1950, 2012)}-{rd.randint(1, 12):02}-{rd.randint(1, 28):02}T{rd.randint(0, 22):02}:30"
            ra.append(build_la_so_input(cast_la_so_from_birth(birth_datetime_local=s, gender=g), g, birth_year=int(s[:4]), age_mu=tuoi_mu(s, "2026-06-01T12:00")))
    return ra


def test_bang_doc_duoc():
    for bang, dau in ((HAN, 30000), (HOA, 40000)):
        assert len({d["ma"] for d in bang}) == len(bang) and min(d["ma"] for d in bang) > dau
        for d in bang:
            for k in d["khi"].split(";"):
                doc_dieu_kien(k)
            assert vi_star(d["sao"]) != d["sao"], d
    assert len(HAN) > 100


def test_chu_ham_so_co_trong_trang():
    trang = {int(k): set(v.split()) for k, v in json.loads((Path(__file__).parent / "fixtures/ham_so_chu_trang.json").read_text(encoding="utf-8")).items()}
    for d in HAN:
        tu = re.findall(r"\w+", d["loi"].lower())
        co = trang[d["trang"]] | trang[d["trang"] + 1]
        assert sum(t in co for t in tu) >= 0.8 * len(tu), (d, [t for t in tu if t not in co])


def test_loi_nang_khong_nam_o_loi_chinh(nhieu_la):
    """Lời nặng vẫn giữ, nhưng để riêng: phần chính và máy viết không nhận."""
    co_nang = 0
    for x in nhieu_la:
        la = La(x)
        for i in range(12):
            for _, _, y in loi_han.cac_loi(la, i):
                co_nang += bool(y["vi_rieng"])
                assert y["vi_rieng"] or not NANG.search(y["source_quote"]), y
    assert co_nang > 100
    assert toan_thu_q2._nang("Cự Môn vào hạn, chịu tang cha mẹ.", "han") and not toan_thu_q2._nang("Cự Môn vào hạn, chịu tang cha mẹ.")


def test_moi_la_moi_khac(nhieu_la):
    menh = [tuple(y["source_quote"] for _, _, y in loi_han.cac_loi(La(x), La(x).cung["menh"])) for x in nhieu_la]
    assert len(set(menh)) > 0.8 * len(menh)
    hoa = [json.dumps(hoa_dieu.cac_y(x), ensure_ascii=False, sort_keys=True) for x in nhieu_la]
    assert len(set(hoa)) > 0.6 * len(hoa)


def test_khoi_van_han_co_loi_sach():
    nguoi = {"birth_datetime_local": "1975-03-03T08:30", "gender": "nữ"}
    def khoi(tang, **kw):
        return van_han_luan(nguoi, tang, want_llm=False, **kw)
    nam = khoi("luu_nien", year=2026)
    assert nam["block"]["loi_sach"] and all(x["nguon"] and x["loi"] for x in nam["block"]["loi_sach"])
    la_so = cast_la_so_from_birth(birth_datetime_local=nguoi["birth_datetime_local"], gender="nữ")
    vao = build_la_so_input(la_so, "nữ", birth_year=1975, age_mu=tuoi_mu(nguoi["birth_datetime_local"]))
    nguon = van_han._nguon_gon(nam["block"], khop_la.la_tu_input(vao), la_so)
    assert nam["block"]["loi_sach"][0]["loi"][:40] in nguon
    for x in nam["block"]["loi_sach_nang"]:
        assert x["loi"] not in nguon                       # máy viết không được kể lại lời nặng
    thang = khoi("luu_nguyet", year=2026, month=6)["block"]
    assert not thang.get("loi_sach")                       # sách không nói về tháng, ngày


def test_hoa_dieu_dung_bang_tu_hoa():
    """Sách chỉ nói những cặp sao, Hóa có thật trong bảng của một phái; hai mục máy đọc hỏng phải để trống."""
    ma = {v: k for k, v in {s: vi_star(s) for s in {d["sao"] for d in HOA}}.items()}
    that = {(ma.get(sao), {"Lộc": "loc", "Quyền": "quyen", "Khoa": "khoa", "Kỵ": "ky"}[h]) for p in PHAI for can in bang_tu_hoa(p).values() for h, sao in can.items()}
    co = {(d["sao"], d["hoa"]) for d in HOA}
    assert co <= that, co - that
    assert not co & {("thai_duong", "khoa"), ("van_xuong", "ky")}


def test_hoa_dieu_vao_dung_cung_va_co_nhan(nhieu_la):
    from engine.tinh_hoa.doc_cung import nhan_loi
    thay = 0
    for x in nhieu_la:
        o = {h["star"]: h for h in x["tu_hoa"]}
        for cung, ds in hoa_dieu.cac_y(x).items():
            for sao, y in ds:
                thay += 1
                assert o[sao]["palace_fn"] == cung and y["source_quote"].startswith(f"{vi_star(sao)} hóa ")
                assert nhan_loi(y) == "Rút gọn từ sách"          # không được coi là nguyên văn
    assert thay > 60
    for x in nhieu_la[:10]:
        co = {y["atom_id"] for ds in hoa_dieu.cac_y(x).values() for _, y in ds}
        assert {y["atom_id"] for ds in O._them_sach_bang({}, x).values() for _, y in ds if y.get("phai") == hoa_dieu.PHAI and y["atom_id"] > -70001} == co


HAN_SAO = {"tu_vi": "紫微", "thien_co": "天机", "thai_duong": "太阳", "vu_khuc": "武曲", "thien_dong": "天同", "liem_trinh": "廉贞", "thien_phu": "天府", "thai_am": "太阴",
           "tham_lang": "贪狼", "cu_mon": "巨门", "thien_tuong": "天相", "thien_luong": "天梁", "that_sat": "七杀", "pha_quan": "破军", "van_xuong": "昌", "van_khuc": "曲",
           "ta_phu": "[辅左]", "huu_bat": "[弼右]", "loc_ton": "禄存", "kinh_duong": "羊", "da_la": "陀", "hoa_ky": "忌"}
CHI_HAN = dict(zip("ty suu dan mao thin ti ngo mui than dau tuat hoi".split(), "子丑寅卯辰巳午未申酉戌亥"))
CAN_HAN = dict(zip("giap at binh dinh mau ky canh tan nham quy".split(), "甲乙丙丁戊己庚辛壬癸"))


def test_quyen_3_phan_sau_dung_chu_han():
    trang = json.loads((Path(__file__).parent / "fixtures/toan_thu_q3_sau_chu_han.json").read_text(encoding="utf-8"))
    chi_han = re.compile(r"[^\u4e00-\u9fff]")
    for d in SAU["the"]:
        doc_dieu_kien(d["khi"])
        assert chi_han.sub("", d["han"]) in trang[str(d["trang"])] + trang.get(str(d["trang"] + 1), ""), d
    ca = "".join(trang[str(p)] for p in range(156, 164))
    lech = set()
    for c, h in CHI_HAN.items():
        doan = re.search(f"{h}年太岁所值.*?(?=[丑寅卯辰巳午未申酉戌亥]年太岁[并并]小限|论诸星同位)", ca)[0]
        tot, xau = re.split("若遇|若值|如遇", doan, maxsplit=1)
        for d in SAU["nam"]:
            if d["chi"] == c and "can" not in d:
                lech |= {(c, s) for s in d["sao"] if not re.search(HAN_SAO[s], xau if d["xau"] else tot)}
    assert lech == {("ty", "thai_duong"), ("mao", "thai_duong")}         # hai chỗ theo số đông ba bản in, ghi trong _ghi_chu


def test_bang_theo_nam_khong_tu_mau_thuan(nhieu_la):
    noi: dict = {}
    for d in SAU["nam"]:
        assert set(d["sao"]) <= set(HAN_SAO) and set(d.get("can", [])) <= set(CAN_HAN) and d["chi"] in CHI_HAN
        for s in d["sao"]:
            for can in d.get("can", ["*"]):
                assert noi.setdefault((d["chi"], s, can), d["xau"]) == d["xau"], d
    for x in nhieu_la:
        la = La(x)
        for i in range(12):
            for sao, y in toan_thu_q3_sau.y_nam(la, i):
                assert sao in la.cho[i] and (y["vi_rieng"] or not NANG.search(y["source_quote"]))
