"""Thần sát của lá Tứ Trụ — chép phép của SÁCH thành phép tính rồi so với máy.

Sách: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. 294–326 (và phần Nhập môn tr. 136–145).

Ba kiểu kiểm:
1. Phép sách nêu thành lời (kình dương là chỗ đế vượng, kiếp sát là chỗ tuyệt của cục, kim dư
   là hai ngôi sau lộc…) được tính lại từ bảng trường sinh rồi so với bảng của máy.
2. Ví dụ làm sẵn trong sách được chép nguyên.
3. Chạy nhiều lá: sao nào hiện cũng phải có trang sách, sao đã gỡ không được quay lại,
   và không sao nào hiện ở mọi lá hay không lá nào.
"""
from __future__ import annotations

import random
import re
from collections import Counter

from engine.bat_tu import than_sat as ts
from engine.bat_tu.truong_sinh import phase_of_branch

CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
CON_GIAP = {"chuột": "Tý", "trâu": "Sửu", "hổ": "Dần", "thỏ": "Mão", "rồng": "Thìn", "rắn": "Tỵ",
            "ngựa": "Ngọ", "dê": "Mùi", "khỉ": "Thân", "gà": "Dậu", "chó": "Tuất", "lợn": "Hợi"}
TAM_HOP = [("Thân", "Tý", "Thìn"), ("Dần", "Ngọ", "Tuất"), ("Tỵ", "Dậu", "Sửu"), ("Hợi", "Mão", "Mùi")]
# Can dương đại diện cho hành của mỗi cục, để tra bảng trường sinh.
CAN_CUA_CUC = {"Thân": "Nhâm", "Dần": "Bính", "Tỵ": "Canh", "Hợi": "Giáp"}


def _hop_le(can_chi: str) -> bool:
    """Trong sáu mươi hoa giáp, can dương chỉ đi với chi dương, can âm với chi âm."""
    can, chi = can_chi.split()
    return CAN.index(can) % 2 == CHI.index(chi) % 2


def _la(nam: str, thang: str, ngay: str, gio: str) -> dict:
    return {k: {"stem": v.split()[0], "branch": v.split()[1]}
            for k, v in zip(("year", "month", "day", "hour"), (nam, thang, ngay, gio))}


def _sao(pillars: dict, gioi: str | None = None) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for s in ts.detect_than_sat(pillars, pillars["day"]["stem"], gioi):
        out.setdefault(s["name"], []).append(s)
    return out


def _vi_tri(sao: dict, ten: str) -> set[str]:
    return {s["found_at_pillar"] for s in sao.get(ten, [])}


def _chi_co_pha(can: str, pha: str) -> str:
    (chi,) = [c for c in CHI if phase_of_branch(can, c) == pha]
    return chi


# ─── Sổ luật ────────────────────────────────────────────────────────────────

def test_sao_nao_cung_co_trang_sach_va_loi_sach():
    assert len(ts.SO_LUAT) >= 39
    for ma, l in ts.SO_LUAT.items():
        assert re.fullmatch(r"\d{3}(–\d{3})?", l.trang), ma
        assert 294 <= int(l.trang[:3]) <= 326, ma
        assert "«" in l.loi_sach and "»" in l.loi_sach, ma
        assert len(l.cach_tra) > 20, ma
        assert l.the in ("lành", "dữ", "trung tính"), ma


def test_ngay_gio_trong_bang_deu_la_hoa_giap_hop_le():
    """Bắt lỗi kiểu "Canh Mão", "Giáp Tỵ", "Bính Tỵ": can dương không đi với chi âm."""
    nhom = [ts.KHOI_CUONG_DAY_PILLARS, ts.KIM_THAN, ts.THAP_AC_DAI_BAI, ts.CO_LOAN,
            ts.AM_DUONG_XO_LECH_DAYS, set(ts.THIEN_XA_THEO_MUA.values()), set(ts.TU_QUAN.values()),
            {x for cap in ts.TU_PHE_THEO_MUA.values() for x in cap},
            {x for cap in ts.CUNG_LOC for x in cap}, {v[1] for v in ts.HOC_DUONG.values()}]
    for tap in nhom:
        assert all(_hop_le(x) for x in tap), tap


# ─── Cát thần ───────────────────────────────────────────────────────────────

def test_thien_at_theo_bai_ve_uyen_hai():
    """Tr. 294: «Giáp mậu đi với trâu, dê; ất kỉ đi với chuột, khỉ. Bính đinh là lợn gà; nhâm quý
    là thỏ, rắn. Canh tân hổ, ngựa». Tr. 295: «hai chi thìn tuất không có thiên ất quý nhân»."""
    ve = {"Giáp Mậu": "trâu dê", "Ất Kỷ": "chuột khỉ", "Bính Đinh": "lợn gà",
          "Nhâm Quý": "thỏ rắn", "Canh Tân": "hổ ngựa"}
    for cac_can, cac_con in ve.items():
        for can in cac_can.split():
            assert set(ts.THIEN_AT_QUY_NHAN[can]) == {CON_GIAP[c] for c in cac_con.split()}, can
    assert not {"Thìn", "Tuất"} & {c for v in ts.THIEN_AT_QUY_NHAN.values() for c in v}


def test_thien_at_vi_du_trang_296():
    """Năm Ất Sửu, tháng Ất Dậu, ngày Giáp Tuất, giờ Tân Mùi: can năm không có quý nhân, can ngày
    có hai (Sửu ở năm, Mùi ở giờ). Năm Tân Mùi, tháng Canh Tý, ngày Nhâm Thân, giờ Tân Hợi:
    «cả can năm và ngày đều không có quý nhân»."""
    sao = _sao(_la("Ất Sửu", "Ất Dậu", "Giáp Tuất", "Tân Mùi"))
    assert _vi_tri(sao, "Thiên Ất Quý Nhân") == {"year", "hour"}
    assert all(s["tra_tu"] == "can ngày" for s in sao["Thiên Ất Quý Nhân"])
    assert "Thiên Ất Quý Nhân" not in _sao(_la("Tân Mùi", "Canh Tý", "Nhâm Thân", "Tân Hợi"))


def test_thien_at_tra_ca_can_nam_lan_can_ngay():
    sao = _sao(_la("Canh Tý", "Mậu Dần", "Ất Hợi", "Bính Tý"))
    ghi = {s["found_at_pillar"]: s["tra_tu"] for s in sao["Thiên Ất Quý Nhân"]}
    assert ghi == {"month": "can năm", "year": "can ngày", "hour": "can ngày"}


def test_thai_cuc_theo_bai_ve_trang_296():
    """«Sinh giáp ất tìm trong tí ngọ. Sinh bính đinh thì gặp gà thỏ. Mậu kỉ hai can gặp tứ quý.
    Canh tân dần hợi… Nhâm quý gặp tị thân»."""
    mong = {"Giáp Ất": {"Tý", "Ngọ"}, "Bính Đinh": {"Dậu", "Mão"},
            "Mậu Kỷ": {"Thìn", "Tuất", "Sửu", "Mùi"}, "Canh Tân": {"Dần", "Hợi"},
            "Nhâm Quý": {"Tỵ", "Thân"}}
    for cac_can, chi in mong.items():
        for can in cac_can.split():
            assert set(ts.THAI_CUC[can]) == chi


def test_thien_duc_nguyet_duc_trang_297_298():
    thang = ["Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu"]
    thay = "Đinh Thân Nhâm Tân Hợi Giáp Quý Dần Bính Ất Tỵ Canh".split()
    assert [ts.THIEN_DUC_BY_MONTH[t] for t in thang] == thay
    nguyet = {"Dần Ngọ Tuất": "Bính", "Thân Tý Thìn": "Nhâm", "Hợi Mão Mùi": "Giáp", "Tỵ Dậu Sửu": "Canh"}
    for nhom, can in nguyet.items():
        for chi in nhom.split():
            assert ts.NGUYET_DUC_THEO_CUC[ts.CUC_CUA_CHI[chi]] == can
    # Thiên đức có khi là can, có khi là chi; cả hai đều phải dò được.
    sao = _sao(_la("Giáp Tý", "Bính Dần", "Đinh Mão", "Canh Tuất"))       # tháng Dần thấy Đinh, Bính
    assert _vi_tri(sao, "Thiên Đức Quý Nhân") == {"day"}
    assert _vi_tri(sao, "Nguyệt Đức Quý Nhân") == {"month"}
    sao = _sao(_la("Giáp Thân", "Đinh Mão", "Kỷ Sửu", "Giáp Tý"))         # tháng Mão thấy Thân
    assert _vi_tri(sao, "Thiên Đức Quý Nhân") == {"year"}


def test_tam_ky_phai_dung_thu_tu_va_dung_lien_nhau():
    assert _vi_tri(_sao(_la("Giáp Tý", "Mậu Thìn", "Canh Ngọ", "Bính Tý")), "Tam Kỳ Quý Nhân") == {"year"}
    assert _vi_tri(_sao(_la("Canh Tý", "Ất Dậu", "Bính Tý", "Đinh Dậu")), "Tam Kỳ Quý Nhân") == {"month"}
    assert "Tam Kỳ Quý Nhân" not in _sao(_la("Canh Tý", "Mậu Dần", "Giáp Tý", "Bính Dần"))   # ngược thứ tự
    assert "Tam Kỳ Quý Nhân" not in _sao(_la("Giáp Tý", "Bính Dần", "Mậu Tý", "Canh Thân"))  # không liền


def test_van_xuong_la_thuc_than_lam_quan():
    """Tr. 300: «Giáp lấy bính làm thực thần, bính lâm quan ở tị, nên giáp lấy tị»; Ất–Đinh–Ngọ;
    Mậu–Canh–Thân; Canh, Tân, Nhâm, Quý «cách tính đều như thế». Riêng Đinh sách lấy chỗ Kỷ
    trường sinh (Dậu); Bính, Kỷ theo bảng tr. 140."""
    for can in ("Giáp", "Ất", "Mậu", "Canh", "Tân", "Nhâm", "Quý"):
        thuc_than = CAN[(CAN.index(can) + 2) % 10]
        assert ts.VAN_XUONG[can] == _chi_co_pha(thuc_than, "Lâm Quan"), can
    assert ts.VAN_XUONG["Đinh"] == _chi_co_pha("Kỷ", "Trường Sinh") == "Dậu"
    assert (ts.VAN_XUONG["Bính"], ts.VAN_XUONG["Kỷ"]) == ("Thân", "Dậu")


def test_khoi_cuong_chi_bon_ngay():
    """Tr. 301: «Nhâm thìn, canh tuất, canh thìn và mậu tuất là bốn ngôi». Bản cũ thêm Mậu Thìn."""
    assert ts.KHOI_CUONG_DAY_PILLARS == {"Nhâm Thìn", "Canh Tuất", "Canh Thìn", "Mậu Tuất"}
    assert "Khôi Cương" not in _sao(_la("Giáp Tý", "Bính Dần", "Mậu Thìn", "Bính Thìn"))
    assert "Khôi Cương" in _sao(_la("Giáp Tý", "Bính Dần", "Mậu Tuất", "Bính Thìn"))


def test_loc_kim_du_quoc_an_tinh_tu_loc():
    """Lộc theo vè tr. 308. Kim dư «lộc ở trước đó hai ngôi… giáp lộc ở dần, thấy thìn» (tr. 306).
    Quốc ấn «ngôi thứ chín trước lộc… giáp lộc ở dần… là địa chi tuất» (tr. 302)."""
    loc = dict(zip(CAN, "Dần Mão Tỵ Ngọ Tỵ Ngọ Thân Dậu Hợi Tý".split()))
    assert ts.LOC_THAN == loc
    for can in CAN:
        i = CHI.index(loc[can])
        assert ts.KIM_DU[can] == CHI[(i + 2) % 12], can
        assert ts.QUOC_AN[can] == CHI[(i + 8) % 12], can


def test_ten_loc_theo_tru_trang_308():
    sao = _sao(_la("Giáp Dần", "Bính Dần", "Giáp Dần", "Bính Dần"))
    assert {s["found_at_pillar"]: s["ghi_them"] for s in sao["Lộc Thần"]} == {
        "year": "Ở chi năm gọi là tuế lộc.", "month": "Ở chi tháng gọi là kiến lộc.",
        "day": "Ở chi ngày gọi là chuyên lộc.", "hour": "Ở chi giờ gọi là quy lộc."}


def test_phuc_tinh_trang_300():
    mong = {"Giáp": {"Dần", "Tý"}, "Bính": {"Dần", "Tý"}, "Ất": {"Mão", "Sửu"}, "Quý": {"Mão", "Sửu"},
            "Mậu": {"Thân"}, "Kỷ": {"Mùi"}, "Đinh": {"Hợi"}, "Canh": {"Ngọ"}, "Tân": {"Tỵ"}, "Nhâm": {"Thìn"}}
    assert {k: set(v) for k, v in ts.PHUC_TINH.items()} == mong


def test_duc_tu_quy_nhan_trang_303():
    sao = _sao(_la("Mậu Tý", "Bính Ngọ", "Quý Mão", "Đinh Tỵ"))            # tháng Ngọ
    assert _vi_tri(sao, "Đức Quý Nhân") == {"month", "hour"}               # Bính, Đinh
    assert _vi_tri(sao, "Tú Quý Nhân") == {"year", "day"}                  # Mậu, Quý


def test_thien_y_la_chi_sau_chi_thang():
    """Tr. 142: «Cách nhớ thiên y là chi sau chi tháng, ví dụ tháng dậu gặp chi thân»."""
    for i, thang in enumerate(CHI):
        la = _la("Giáp " + CHI[(i - 1) % 12] if (i - 1) % 2 == 0 else "Ất " + CHI[(i - 1) % 12],
                 ("Giáp " if i % 2 == 0 else "Ất ") + thang, "Giáp Ngọ", "Giáp Ngọ")
        assert "year" in _vi_tri(_sao(la), "Thiên Y"), thang
    assert "Thiên Y" in _sao(_la("Giáp Thân", "Quý Dậu", "Giáp Ngọ", "Canh Ngọ"))


def test_kim_than_thien_xa_cung_loc():
    assert _vi_tri(_sao(_la("Giáp Tý", "Bính Dần", "Kỷ Tỵ", "Quý Dậu")), "Kim Thần") == {"day", "hour"}
    assert "Thiên Xá" in _sao(_la("Giáp Tý", "Đinh Mão", "Mậu Dần", "Bính Thìn"))       # xuân, Mậu Dần
    assert "Thiên Xá" not in _sao(_la("Giáp Tý", "Canh Ngọ", "Mậu Dần", "Bính Thìn"))   # hạ thì không
    cung = _sao(_la("Giáp Thân", "Bính Dần", "Quý Hợi", "Quý Sửu"))["Củng Lộc"][0]
    assert "Kẹp lộc Tý" in cung["ghi_them"] and "điền đầy" not in cung["ghi_them"]
    day = _sao(_la("Giáp Tý", "Bính Dần", "Quý Hợi", "Quý Sửu"))["Củng Lộc"][0]
    assert "điền đầy" in day["ghi_them"]


# ─── Sao tra theo tam hợp cục ───────────────────────────────────────────────

def test_sao_theo_cuc_tinh_lai_tu_phep_sach():
    """Tướng tinh là ngôi giữa của tam hợp (tr. 305); hoa cái là chi cuối (kho) của cục; kiếp sát
    là chỗ tuyệt của hành cục (tr. 317); vong thần là chỗ lâm quan (tr. 320: «vong ở chỗ vượng»);
    hàm trì là chỗ mộc dục (tr. 324); tai sát xung với tướng tinh (tr. 317–318); mã xung với chi
    đầu của cục (bảng tr. 303)."""
    for dau, giua, cuoi in TAM_HOP:
        cuc = ts.CUC_CUA_CHI[dau]
        assert ts.CUC_CUA_CHI[giua] == ts.CUC_CUA_CHI[cuoi] == cuc
        can = CAN_CUA_CUC[dau]
        assert ts.TUONG_TINH_THEO_CUC[cuc] == giua
        assert ts.HOA_CAI_THEO_CUC[cuc] == cuoi
        assert ts.KIEP_SAT_THEO_CUC[cuc] == _chi_co_pha(can, "Tuyệt")
        assert ts.VONG_THAN_THEO_CUC[cuc] == _chi_co_pha(can, "Lâm Quan")
        assert ts.DAO_HOA_THEO_CUC[cuc] == _chi_co_pha(can, "Mộc Dục")
        assert ts.TAI_SAT_THEO_CUC[cuc] == CHI[(CHI.index(giua) + 6) % 12]
        assert ts.DICH_MA_THEO_CUC[cuc] == CHI[(CHI.index(dau) + 6) % 12]


def test_dao_hoa_tra_ca_chi_nam_lan_chi_ngay():
    """Tr. 324: «chi năm, chi ngày đều có thể tra đào hoa». Bản cũ chỉ tra chi ngày."""
    sao = _sao(_la("Giáp Thân", "Quý Dậu", "Bính Dần", "Tân Mão"))
    ghi = {s["found_at_pillar"]: s["tra_tu"] for s in sao["Đào Hoa"]}
    assert ghi == {"month": "chi năm", "hour": "chi ngày"}


def test_dich_ma_hoa_cai_tuong_tinh_kiep_sat_tra_ca_nam_lan_ngay():
    sao = _sao(_la("Giáp Thân", "Bính Dần", "Canh Ngọ", "Đinh Hợi"))
    assert {s["found_at_pillar"]: s["tra_tu"] for s in sao["Dịch Mã"]} == {"month": "chi năm", "year": "chi ngày"}
    assert {s["found_at_pillar"]: s["tra_tu"] for s in sao["Kiếp Sát"]} == {"hour": "chi ngày"}
    sao = _sao(_la("Giáp Tuất", "Canh Ngọ", "Bính Dần", "Mậu Tuất"))
    assert _vi_tri(sao, "Tướng Tinh") == {"month"}
    assert _vi_tri(sao, "Hoa Cái") == {"year", "hour"}       # không tự tính trụ làm chủ


def test_vong_than_chi_dung_khi_du_tam_hop_cuc():
    """Tr. 320: «lấy tam hợp cục trong Tứ trụ làm dụng thần, không có hợp cục thì không thể dùng»."""
    assert "Vong Thần" not in _sao(_la("Giáp Dần", "Kỷ Tỵ", "Canh Ngọ", "Bính Tý"))
    assert _vi_tri(_sao(_la("Bính Dần", "Giáp Ngọ", "Canh Tuất", "Tân Tỵ")), "Vong Thần") == {"hour"}


# ─── Hung sát ───────────────────────────────────────────────────────────────

def test_kinh_duong_la_cho_de_vuong_cua_can_ngay():
    """Tr. 315: «kình dương của năm can âm nên lấy trước lâm quan một ngôi tức chỗ đế vượng»."""
    for can in CAN:
        assert ts.KINH_DUONG[can] == _chi_co_pha(can, "Đế Vượng"), can


def test_kinh_duong_vi_du_nhac_phi_trang_315():
    """«sinh năm quý mùi, tháng ất mão, ngày giáp tí, giờ kỉ tị, lệnh tháng là kình dương»."""
    assert _vi_tri(_sao(_la("Quý Mùi", "Ất Mão", "Giáp Tý", "Kỷ Tỵ")), "Kình Dương") == {"month"}


def test_thien_la_dia_vong_trang_144_313():
    """«Chi ngày, năm thìn gặp tị; … tị gặp thìn. Chi ngày, năm tuất gặp hợi; … hợi gặp tuất.»
    «tuất hợi là thiên la, thìn tị là địa võng». Bản cũ: năm Tý Sửu Dần Mão gặp Tuất Hợi."""
    assert _vi_tri(_sao(_la("Giáp Tuất", "Bính Dần", "Canh Ngọ", "Đinh Hợi")), "Thiên La") == {"hour"}
    assert _vi_tri(_sao(_la("Giáp Tý", "Kỷ Tỵ", "Canh Thìn", "Bính Tý")), "Địa Võng") == {"month"}
    khong = _sao(_la("Giáp Tý", "Giáp Tuất", "Canh Ngọ", "Đinh Hợi"))       # Tuất, Hợi không ở trụ làm chủ
    assert "Thiên La" not in khong and "Địa Võng" not in khong


def test_co_than_qua_tu_dung_hai_dau_phuong():
    """Tr. 318: Hợi Tý Sửu thấy Dần là cô, thấy Tuất là quả… — chi kề sau và kề trước ba chi
    cùng phương."""
    for dau in ("Hợi", "Dần", "Tỵ", "Thân"):
        i = CHI.index(dau)
        for k in range(3):
            assert ts.CO_QUA[CHI[(i + k) % 12]] == (CHI[(i + 3) % 12], CHI[(i - 1) % 12])


def test_tai_sat_cau_giao_nguyen_than_tra_tu_chi_nam():
    """Tr. 318: nam sinh năm Canh Ngọ, Dậu là cấu, Mão là giảo; nữ thì ngược lại.
    Tr. 320: nam dương nữ âm «năm tí thấy mùi»; nam âm nữ dương «năm tí thấy tị»."""
    la = _la("Canh Ngọ", "Kỷ Mão", "Tân Dậu", "Mậu Tý")
    nam, nu = _sao(la, "nam"), _sao(la, "nữ")
    assert _vi_tri(nam, "Cấu") == {"day"} and _vi_tri(nam, "Giảo") == {"month"}
    assert _vi_tri(nu, "Cấu") == {"month"} and _vi_tri(nu, "Giảo") == {"day"}
    assert _vi_tri(nam, "Tai Sát") == {"hour"}                    # Dần Ngọ Tuất thấy Tý
    assert not {"Cấu", "Giảo", "Nguyên Thần"} & set(_sao(la))     # chưa biết nam nữ thì không đoán

    thuan = "Mùi Thân Dậu Tuất Hợi Tý Sửu Dần Mão Thìn Tỵ Ngọ".split()
    nghich = "Tỵ Ngọ Mùi Thân Dậu Tuất Hợi Tý Sửu Dần Mão Thìn".split()
    for i, chi_nam in enumerate(CHI):
        can_nam = CAN[i % 10]                                     # cùng tính âm dương với chi
        duong = i % 2 == 0
        for gioi in ("nam", "nữ"):
            mong = thuan[i] if (gioi == "nam") == duong else nghich[i]
            can_gio = CAN[CHI.index(mong) % 2]
            sao = _sao(_la(f"{can_nam} {chi_nam}", "Bính Dần" if chi_nam != "Dần" else "Bính Thân",
                           "Giáp Tý" if mong != "Tý" else "Giáp Ngọ", f"{can_gio} {mong}"), gioi)
            assert "hour" in _vi_tri(sao, "Nguyên Thần"), (chi_nam, gioi)


def test_khong_vong_theo_tuan_trang_321_322():
    """«từ ngày giáp tí đến ngày quý dậu… không có hai chữ tuất hợi». Ví dụ: giờ Giáp Ngọ, ngày
    Bính Tuất, tháng Tân Sửu, năm Tân Mùi — «ngọ trên trụ giờ và mùi trên trụ năm… là tuần không»."""
    bang = {"Tý": ("Tuất", "Hợi"), "Tuất": ("Thân", "Dậu"), "Thân": ("Ngọ", "Mùi"),
            "Ngọ": ("Thìn", "Tỵ"), "Thìn": ("Dần", "Mão"), "Dần": ("Tý", "Sửu")}
    for dau_tuan, kv in bang.items():
        i = CHI.index(dau_tuan)
        for k in range(10):
            assert ts.khong_vong_cua_ngay(CAN[k], CHI[(i + k) % 12]) == kv
    assert _vi_tri(_sao(_la("Tân Mùi", "Tân Sửu", "Bính Tuất", "Giáp Ngọ")), "Không Vong") == {"year", "hour"}


def test_thap_ac_dai_bai_la_muoi_ngay_loc_roi_vao_khong_vong():
    """Tr. 323: «Trong tuần lục giáp có mười ngày gặp lộc nhập không vong» — tính lại cả 60 ngày."""
    tinh = set()
    for n in range(60):
        can, chi = CAN[n % 10], CHI[n % 12]
        if ts.LOC_THAN[can] in ts.khong_vong_cua_ngay(can, chi):
            tinh.add(f"{can} {chi}")
    assert tinh == set(ts.THAP_AC_DAI_BAI) and len(tinh) == 10


def test_am_duong_xo_lech_muoi_hai_ngay_trang_326_va_144():
    """Hai chỗ trong sách in cùng một danh sách. Bản cũ ghi "Canh Mão", "Giáp Tỵ" — hai cặp không
    có trong hoa giáp, nên ngày Tân Mão và Quý Tỵ không bao giờ được báo."""
    mong = {"Bính Tý", "Đinh Sửu", "Mậu Dần", "Tân Mão", "Nhâm Thìn", "Quý Tỵ",
            "Bính Ngọ", "Đinh Mùi", "Mậu Thân", "Tân Dậu", "Nhâm Tuất", "Quý Hợi"}
    assert set(ts.AM_DUONG_XO_LECH_DAYS) == mong
    assert "Âm Dương Xô Lệch" in _sao(_la("Giáp Tý", "Bính Dần", "Tân Mão", "Mậu Tý"))
    assert "Âm Dương Xô Lệch" in _sao(_la("Giáp Tý", "Bính Dần", "Quý Tỵ", "Mậu Ngọ"))


def test_tu_phe_theo_mua_va_co_loan_can_ca_ngay_lan_gio():
    assert "Tứ Phế" in _sao(_la("Giáp Tý", "Đinh Mão", "Canh Thân", "Bính Tý"))         # xuân
    assert "Tứ Phế" not in _sao(_la("Giáp Tý", "Quý Dậu", "Canh Thân", "Bính Tý"))      # thu thì không
    assert "Tứ Phế" in _sao(_la("Giáp Tý", "Bính Tý", "Bính Ngọ", "Giáp Ngọ"))          # đông
    # Ngày Ất Tỵ thuộc danh sách nhưng giờ Tân Tỵ thì không: chưa đủ.
    assert "Cô Loan" not in _sao(_la("Giáp Tý", "Bính Dần", "Ất Tỵ", "Tân Tỵ"))
    assert "Cô Loan" in _sao(_la("Giáp Tý", "Bính Dần", "Nhâm Tý", "Nhâm Dần"))


# ─── Chạy nhiều lá ──────────────────────────────────────────────────────────

def _la_ngau_nhien(rnd: random.Random) -> dict:
    def tru() -> str:
        n = rnd.randrange(60)
        return f"{CAN[n % 10]} {CHI[n % 12]}"
    return _la(tru(), tru(), tru(), tru())


def test_nhieu_la_sao_nao_cung_co_nguon_va_sao_da_go_khong_quay_lai():
    rnd = random.Random(2026)
    dem: Counter[str] = Counter()
    bo_sao = set()
    so_la = 3000
    for _ in range(so_la):
        sao = ts.detect_than_sat(_la_ngau_nhien(rnd), None, rnd.choice(("nam", "nữ")))
        ten = {s["name"] for s in sao}
        assert not ten & set(ts.SAO_DA_GO), ten & set(ts.SAO_DA_GO)
        for s in sao:
            assert s["ma"] in ts.SO_LUAT
            assert "Sách ghi: «" in s["description"] or "Sách ghi: " in s["description"]
            assert f"tr. {ts.SO_LUAT[s['ma']].trang}" in s["description"]
            assert s["found_at_pillar"] in ("year", "month", "day", "hour")
        assert len({(s["ma"], s["found_at_pillar"]) for s in sao}) == len(sao)   # không lặp dòng
        dem.update(ten)
        bo_sao.add(frozenset(ten))
    # Mỗi lá một bộ sao: nếu mọi lá ra cùng một bộ là máy không đọc gì.
    assert len(bo_sao) > so_la * 0.9
    # Sao nào trong sổ cũng phải dò được ở ít nhất một lá, và không sao nào phủ gần hết.
    for ma, l in ts.SO_LUAT.items():
        assert dem[l.ten] > 0, f"{l.ten} không hiện ở lá nào"
        assert dem[l.ten] < so_la * 0.9, f"{l.ten} hiện ở gần hết các lá"
