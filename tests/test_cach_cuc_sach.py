"""Cách cục theo điều kiện của sách (engine/tu_vi/cach_cuc_sach.py, ADR-0015).

Bộ ghép cũ đếm tên sao trùng trên cả 12 cung: 200 ngày sinh khác nhau đều nhận đúng một danh sách 30 cách. Các test ở đây
giữ ba điều: người khác nhau thì danh sách khác nhau; điều kiện máy kiểm đúng ví dụ mà chính sách nêu; số "1 trong N lá"
in cho khách là số đếm thật.
"""
import importlib.util
import json
import re
import subprocess
from pathlib import Path

import pytest

from engine.tu_vi import cach_cuc_sach as S
from engine.tu_vi.an_sao import BRANCHES_TVI, cast_la_so
from engine.tu_vi.la_so_input_builder import CHI_VI_TO_CANON, build_la_so_input

GOC = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("do_hiem_cach_cuc", GOC / "scripts/do_hiem_cach_cuc.py")
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)
CACH = {c["ma"]: c for c in S.tai()["cach"]}
BUOC = 97          # 518.400 / 97 ≈ 5.300 lá, trải đều tháng, ngày, giờ, năm, nam nữ


@pytest.fixture(scope="module")
def mau():
    return [(la, S.ghep(la)) for la in H.moi_la(BUOC)]


def _tim(dieu_kien, **co_dinh):
    """Lá đầu tiên thoả `dieu_kien(la)` với năm / giới cho trước."""
    nam = co_dinh.get("nam", ("Giáp", "Tý"))
    for thang in range(1, 13):
        for ngay in range(1, 31):
            for gio in H.CHI:
                la = cast_la_so(lunar_month=thang, lunar_day=ngay, hour_branch=gio, year_stem=nam[0], year_branch=nam[1],
                                gender=co_dinh.get("gioi", "nam"))
                if dieu_kien(la):
                    return la
    raise AssertionError("không dựng được lá theo ví dụ của sách")


def _o(la, sao):
    return BRANCHES_TVI[{**la["chinh_tinh"], **la["phu_tinh"], **la["sat_tinh"]}[sao]]


def _ma(la, tron=True):
    return {k["ma"] for k in S.ghep(la) if not (tron and k["bi_pha"])}


# ── dữ liệu ──
def test_du_lieu_du_o_va_khong_trung_ma():
    ds = S.tai()["cach"]
    assert len({c["ma"] for c in ds}) == len(ds) >= 130
    for c in ds:
        assert c["loai"] in S.CAP_DO and 46 <= c["trang"] <= 80 and c["dk"], c["ma"]
        assert re.search("[\u4e00-\u9fff]", c["cau"]), c["ma"]
        assert not re.search("[\u4e00-\u9fff]", c["vi"]), c["ma"]
        assert 0 < c["tan_suat"] <= 0.2, f"{c['ma']}: cách mà quá nhiều người cùng có, hoặc không ai có, là chép sai điều kiện"


def test_dieu_kien_la_thi_bao_chu_khong_lang_le_coi_nhu_khong_khop():
    la = next(H.moi_la(50_001))
    vao = build_la_so_input(la, "nam")
    with pytest.raises(ValueError, match="loại điều kiện lạ"):
        S._hoi({"khong_co_loai_nay": 1}, S._La(la, vao["menh_palace"], vao))


# ── lỗi đã gặp: mọi người cùng một danh sách ──
def test_la_khac_nhau_thi_danh_sach_khac_nhau(mau):
    ds = {tuple(sorted(k["ma"] for k in ket)) for _, ket in mau}
    assert len(ds) > len(mau) * 0.4
    so = [sum(not k["bi_pha"] for k in ket) for _, ket in mau]
    assert 2 < sum(so) / len(so) < 4.5
    assert 0.03 < so.count(0) / len(so) < 0.12


def test_do_hiem_in_cho_khach_la_so_dem_that(mau):
    n = len(mau)
    for ma, c in CACH.items():
        dem = sum(any(k["ma"] == ma and not k["bi_pha"] for k in ket) for _, ket in mau)
        lech = 5 * (c["tan_suat"] * (1 - c["tan_suat"]) / n) ** 0.5 + 2 / n
        assert abs(dem / n - c["tan_suat"]) <= lech, f"{ma}: tệp ghi {c['tan_suat']}, đếm lại {dem / n:.4f}. Chạy scripts/do_hiem_cach_cuc.py --ghi"


def test_khong_con_ai_goi_bo_ghep_cu():
    ra = subprocess.run(["git", "grep", "-l", "match_cach_in_chart(", "--", "engine", "api", "scripts"], cwd=GOC, capture_output=True, text=True)
    assert ra.returncode in (0, 1) and not ra.stdout.split()


# ── ví dụ do chính sách nêu ──
def test_vi_du_tr_33_khoa_minh_loc_am():
    """«甲生人,安命亥宫,值科星守在命宫,又天禄居寅,则寅与亥合»"""
    la = _tim(lambda x: x["menh_branch"] == "Hợi" and _o(x, "Vũ Khúc") == "Hợi")
    assert _o(la, "Lộc Tồn") == "Dần"
    assert "khoa_minh_loc_am" in _ma(la) and "minh_loc_am_loc" not in _ma(la)


def test_vi_du_tr_41_minh_loc_am_loc():
    """«甲生人,立命亥宫,得化禄坐守,又得寅禄来合»: năm Giáp Liêm Trinh hóa Lộc"""
    la = _tim(lambda x: x["menh_branch"] == "Hợi" and _o(x, "Liêm Trinh") == "Hợi")
    assert "minh_loc_am_loc" in _ma(la) and "khoa_minh_loc_am" not in _ma(la)


def test_vi_du_tr_34_nhat_nguyet_tinh_minh():
    """«安命丑宫,日在巳,月在酉来朝照»; đổi cung Mệnh thì không còn là cách này."""
    la = _tim(lambda x: x["menh_branch"] == "Sửu" and _o(x, "Thái Dương") == "Tỵ")
    assert _o(la, "Thái Âm") == "Dậu" and "nhat_nguyet_tinh_minh" in _ma(la, tron=False)
    khac = _tim(lambda x: x["menh_branch"] == "Dần" and _o(x, "Thái Dương") == "Tỵ")
    assert "nhat_nguyet_tinh_minh" not in _ma(khac, tron=False)


def test_cu_mon_thin_tuat_doi_nghia_theo_nam_sinh():
    """Cùng Cự Môn ở Thìn: người thường thì «应嫌», người năm Tân thì «化吉禄峥嵘» (tr.36 và tr.41)."""
    def o_thin(x):
        return x["menh_branch"] == "Thìn" and _o(x, "Cự Môn") == "Thìn"
    thuong, tan = _tim(o_thin), _tim(o_thin, nam=("Tân", "Mão"))
    assert "cu_mon_thin_tuat" in _ma(thuong) and "cu_mon_tan_nhan" not in _ma(thuong, tron=False)
    assert "cu_mon_tan_nhan" in _ma(tan, tron=False) and "cu_mon_thin_tuat" not in _ma(tan)


def test_thien_khong_cua_sach_la_dia_khong_cua_may():
    """«如命在亥,子时生人;命在巳,午时生人» (tr.38): sinh giờ Tý thì 天空 và 地劫 cùng ở Hợi, đúng phép an Địa Không."""
    la = _tim(lambda x: x["menh_branch"] == "Hợi" and x["hour_branch"] == "Tý")
    assert {"menh_phung_thien_khong", "menh_phung_dia_kiep"} <= _ma(la)


def test_gap_sat_thi_ghi_bi_pha_chu_khong_giau():
    """«紫微居午无杀凑»: có Kình Dương ở Ngọ (năm Bính) thì vẫn nêu, kèm cờ."""
    la = _tim(lambda x: x["menh_branch"] == "Ngọ" and _o(x, "Tử Vi") == "Ngọ", nam=("Bính", "Tý"))
    assert _o(la, "Kình Dương") == "Ngọ"
    k = next(x for x in S.ghep(la) if x["ma"] == "tu_vi_cu_ngo")
    assert k["bi_pha"] and "giảm đi hoặc không còn tính" in S.loi_doc(k)


def test_nu_menh_chi_xet_cho_nu(mau):
    for la, ket in mau:
        if la["gender"] == "nam":
            assert not [k["ma"] for k in ket if k["ma"].startswith("nu_") or k["ma"] == "xuong_tham_ti_hoi"]


def test_ke_than_thi_xet_ca_cung_than_va_noi_ro(mau):
    o = {k["o_cung"] for _, ket in mau for k in ket}
    assert o == {"Mệnh", "Thân"}
    for la, ket in mau:
        for k in ket:
            if k["o_cung"] == "Thân":
                assert CACH[k["ma"]].get("ke_than") and la["menh_branch"] != la["than_branch"]


# ── thế sao sách nêu mà phép an sao không tạo ra được ──
def test_sau_the_sach_neu_ma_khong_the_co(mau):
    ds = S.tai()["khong_the_co"]
    assert len(ds) == 6 and all(x["ly_do"] for x in ds)
    for la, _ in mau[::5]:
        vao = build_la_so_input(la, la["gender"])
        for x in ds:
            if "dk" in x:
                for goc in S.IDX_TO_CHI:            # không chỉ cung Mệnh: không cung nào có thế ấy
                    assert not all(S._hoi(d, S._La(la, goc, vao)) for d in x["dk"]), x["ma"]
    # lý do ghi trong tệp, kiểm bằng phép đếm trên đủ 12 thế chính tinh
    the = {tuple(sorted(la["chinh_tinh"].items())) for la, _ in mau}
    assert len(the) == 12
    for t in map(dict, the):
        assert (t["Liêm Trinh"] - t["Thiên Tướng"]) % 2 == 0 and (t["Vũ Khúc"] - t["Thiên Tướng"]) % 2 == 0
        assert (t["Thiên Lương"] - t["Thiên Tướng"]) % 12 == 1 and (t["Tử Vi"] - t["Thái Dương"]) % 12 == 3
    for la, _ in mau:
        assert _o(la, "Kình Dương") not in ("Dần", "Thân", "Tỵ", "Hợi")
        assert next(p["name"] for p in la["palaces"] if p["branch"] == la["than_branch"]) != "Điền Trạch"


# ── lời cho khách ──
def test_loi_doc_co_loi_sach_dieu_kien_va_khong_doan(mau):
    from engine.tu_vi.ngu_uan import sanitize_public_text
    for _, ket in mau[:800]:
        for k in ket:
            s = S.loi_doc(k)
            assert sanitize_public_text(k["vi"]) in s and k["dieu_kien"] in s and k["la_nay"] in s
            assert not re.search(r"\b(anh|chị|bạn) sẽ\b", s, re.I)
            assert ("không phải điều sẽ xảy ra" in s) == k["nang"]


def test_noi_ro_cung_cua_chinh_la_nay():
    la = _tim(lambda x: x["menh_branch"] == "Ngọ" and _o(x, "Tử Vi") == "Ngọ")
    k = next(x for x in S.ghep(la) if x["ma"] == "tu_vi_cu_ngo")
    assert k["la_nay"] == "Cung Mệnh của lá này đóng ở Ngọ, có Tử Vi."


def test_xet_o_cung_than_thi_noi_ro_vi_dieu_kien_trong_sach_ghi_menh():
    la = _tim(lambda x: any(k["o_cung"] == "Thân" for k in S.ghep(x)))
    for k in S.ghep(la):
        assert ("xét cả cung Thân" in k["la_nay"]) == (k["o_cung"] == "Thân"), k["la_nay"]


def test_ta_huu_chi_xet_cung_menh_vi_chu_giai_chi_ghi_toa_menh():
    assert not CACH["ta_huu_thu_menh"].get("ke_than")


def test_do_hiem_doc_duoc():
    assert S.do_hiem(0.0417) == "khoảng 1 trong 24 lá có cách này"
    assert S.do_hiem(0) == S.do_hiem(None) == ""


def test_so_trang_trong_loi_van_la_trang_in():
    for c in S.tai()["cach"]:
        for so in re.findall(r"[Tt]r\.(\d+)", json.dumps(c, ensure_ascii=False)):
            assert 1 <= int(so) <= 64, c["ma"]


def test_chi_cua_may_khop_ten_cung():
    assert [CHI_VI_TO_CANON[c] for c in BRANCHES_TVI] == list(S.IDX_TO_CHI)
