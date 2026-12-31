"""Năm mục đời sống của trang Tứ Trụ (hôn nhân, sự nghiệp, tài vận, sức khỏe, lưu niên).

Mọi lời luận ở năm mục này phải là câu của sách «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa) có số trang, chỉ hiện
khi lá có đúng điều kiện. Các test ở đây:
  * chép các LÁ VÍ DỤ sách tự luận (tr. 467–468, 472–473, 523–524) rồi đòi máy khớp đúng câu sách đã dẫn;
  * chép quy tắc «6 tuổi, 54 tuổi, 66 tuổi» của sách (tr. 652) thành phép tính;
  * đo lại tần suất mỗi câu trên một mẫu khác, cấm câu khớp với không lá nào hoặc hầu hết mọi lá;
  * cấm chữ tự đặt: câu trong ngoặc «» phải có trong sổ, không tiếng Anh, không xưng hô.
"""
from __future__ import annotations

import dataclasses
import importlib.util
import pathlib
import random
import re
from collections import Counter
from datetime import datetime

import pytest

from engine.bat_tu import (analyze_hon_nhan, analyze_luu_nien, analyze_su_nghiep, analyze_suc_khoe,
                           analyze_tai_van, cast_bat_tu)
from engine.bat_tu import cach_cuc, dung_than, hon_nhan, luu_nien, so_doi_song, so_luan, than_sat
from engine.bat_tu.constants import EARTHLY_BRANCHES as CHI
from engine.bat_tu.constants import HEAVENLY_STEMS as CAN
from engine.bat_tu.so_doi_song import CAC_MUC, CAU_DE_LAI, MOC_CAU_RONG, SO, TANG_PHU, BoiCanh, goi_muc, xet_muc
from engine.bat_tu.so_doi_song_ty_le import TY_LE
from scripts.doi_chieu_vi_du_dung_than import lap_la as _tim_la

GOC = pathlib.Path(__file__).resolve().parents[1]
CHU_CAM = ("Day Master", "DM ", "DM-", "Support", "Drain", "verdict", "paradigm", "Paradigm", "Confidence",
           "confidence", "Actionable", "actionable", "visible", "hidden", "leadership", "predict", "Score", "score",
           "pattern", "Pattern", "Recommend", "recommend", "career", "Career", "partner", "Main star", "Star ",
           "timing", "Timing", "balance", "Balance", "Dietary", "lifestyle", "KHÔNG ")
XUNG_HO = (" Anh ", "của Anh", "cho Anh", "của bạn", "cho bạn", "bạn sẽ", "Bạn sẽ", "của chị", " chị ", "Chị ",
           "anh sẽ", "Anh sẽ")
TRANG_THEO_MUC = {"hon_nhan": (462, 479), "tai_van": (467, 531), "quan_van": (531, 545), "benh_tat": (557, 572),
                  "cha_me": (432, 446), "to_nghiep": (448, 453), "anh_em": (454, 461), "con_cai": (500, 514),
                  "tinh_cach": (573, 582), "cong_danh": (545, 556), "muoi_than_tru": (89, 96)}


# ─── Dựng lá ────────────────────────────────────────────────────────────────

def _la_ngau_nhien(n: int, hat: int):
    rd = random.Random(hat)
    for _ in range(n):
        dt = datetime(rd.randint(1935, 2020), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), rd.randint(0, 59))
        gioi = rd.choice(("nam", "nữ"))
        yield dt, gioi, cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender=gioi)


def _gom_chu(o, ra: list[str]) -> list[str]:
    """Gom mọi chuỗi là GIÁ TRỊ (không gom tên khoá)."""
    if isinstance(o, str):
        ra.append(o)
    elif dataclasses.is_dataclass(o) and not isinstance(o, type):
        _gom_chu(vars(o), ra)
    elif isinstance(o, dict):
        for v in o.values():
            _gom_chu(v, ra)
    elif isinstance(o, (list, tuple, set, frozenset)):
        for v in o:
            _gom_chu(v, ra)
    return ra


def _chuan(s: str) -> str:
    return re.sub(r"\s+", " ", s)


def _nam_muc(st: dict, dt: datetime) -> dict:
    nam_xet = 2026
    return {"hon_nhan": analyze_hon_nhan(st), "su_nghiep": analyze_su_nghiep(st), "tai_van": analyze_tai_van(st),
            "suc_khoe": analyze_suc_khoe(st),
            "luu_nien": analyze_luu_nien(st, target_year=nam_xet, current_age=nam_xet - dt.year)}


# ─── 1. Sổ ──────────────────────────────────────────────────────────────────

def test_so_nguyen_ven():
    assert len(SO) >= 95
    assert len({l.ma for l in SO}) == len(SO), "mã câu bị trùng"
    assert len({(l.muc, l.cau) for l in SO}) == len(SO), "một câu chép hai lần"
    for l in SO:
        assert l.muc in CAC_MUC and l.muc in TRANG_THEO_MUC, l.ma
        assert l.loai in ("khen", "dan", "ta"), l.ma
        assert l.gioi in ("", "nam", "nữ"), l.ma
        a, b = TRANG_THEO_MUC[l.muc]
        assert a <= l.trang <= b, (l.ma, l.trang)
        assert len(l.cau) >= 20 and "«" not in l.cau, l.ma
    assert Counter(l.muc for l in SO) == {"hon_nhan": 45, "tai_van": 25, "quan_van": 12, "benh_tat": 13,
                                          "cha_me": 8, "to_nghiep": 16, "anh_em": 6, "con_cai": 22, "tinh_cach": 38,
                                          "cong_danh": 28, "muoi_than_tru": 36}


def test_cau_de_lai_co_ly_do():
    """Những loại câu sách có mà sổ không chép phải được kê ra, kèm lý do và một câu làm ví dụ."""
    assert set(CAU_DE_LAI) == {"song_chet", "che_hanh_kiem", "nhieu_vo", "benh_nang", "chuc_quan_xua",
                               "luc_than_song_chet", "trai_gai", "cha_me_tai_hon", "theo_ten_dung_than", "di_tu", "tai_hoa_theo_nam", "giau_ngheo"}
    for v in CAU_DE_LAI.values():
        assert v["ly_do"] and re.search(r"«.{20,}» \(tr\. \d+\)", v["vi_du"]), v
        assert "so_cau" not in v, "chưa đếm chắc được thì không ghi số"
    assert len(SO) < so_doi_song.TONG_CAU_CAC_TRANG_DA_DOC / 5, "sổ mới chép một phần nhỏ các chương"
    # «song toàn» bị cấm là nghĩa «cha mẹ song toàn» (còn đủ cả hai); «văn, võ song toàn» (tr. 547) là nghĩa khác.
    chu = " ".join(l.cau.lower() for l in SO).replace("văn, võ song toàn", "")
    for tu in ("chết", "dâm", "vợ lẽ", "tì thiếp", "bệnh lao", "mù ", "điếc", "câm", "tàn tật", "tự sát",
               "mồ côi", "mẹ kế", "con trai", "con gái", "trường thọ", "song toàn", "yểu"):
        assert tu not in chu, tu


def test_moi_cau_co_ty_le_va_khong_cau_nao_vo_dung():
    for l in SO:
        assert l.ma in TY_LE, f"{l.ma}: chưa đo, chạy scripts/do_ty_le_so_doi_song.py"
        gioi = ("nam", "nữ") if not l.gioi else (l.gioi,)
        assert set(TY_LE[l.ma]) == set(gioi), l.ma
        for g in gioi:
            assert TY_LE[l.ma][g] > 0, f"{l.ma}: không lá nào khớp, điều kiện chép sai?"
            if not l.chia_nhom:
                assert TY_LE[l.ma][g] < 60, f"{l.ma}: khớp quá nửa số lá mà không đánh dấu chia nhóm"
    assert set(TY_LE) == {l.ma for l in SO}, "bảng tỉ lệ còn mã cũ"


def test_cau_nhieu_ve_ghi_ti_le_cua_ve_la_nay_thuoc(nhieu_la):
    """Câu «chi ngày là tí ngọ mão dậu…, là dần thân tị hợi…, là thìn tuất sửu mùi…» từng ghi «khoảng 100% lá số ở cùng
    nhóm với lá này»: số gộp của cả câu, trong khi mỗi nhóm chỉ là một phần ba số lá."""
    from engine.bat_tu.so_doi_song_ty_le import TY_LE_VE
    assert set(TY_LE_VE) == {l.ma for l in SO if l.ve}
    for ma, theo_gioi in TY_LE_VE.items():
        for g, o in theo_gioi.items():
            assert len(o) >= 2 and abs(sum(o.values()) - TY_LE[ma][g]) < 0.3, (ma, g, o)
    assert all(28 < v < 39 for v in TY_LE_VE["hn_nam_chi_ngay"]["nam"].values())
    for _dt, _g, _st, muc in nhieu_la:
        for goi in muc.values():
            for c in goi.get("loi_sach", []) if isinstance(goi, dict) else []:
                assert c["ty_le"] is not None and c["ty_le"] < 50, (c["ma"], c["ty_le"])


def test_do_lai_ty_le_tren_mau_khac():
    spec = importlib.util.spec_from_file_location("do_ty_le", GOC / "scripts" / "do_ty_le_so_doi_song.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    moi = mod.do(so_la=1200, hat=7)
    lech = {}
    for l in SO:
        for g, cu in TY_LE[l.ma].items():
            if abs(moi[l.ma][g] - cu) > max(4.5, 0.5 * cu ** 0.5 * 3):
                lech[(l.ma, g)] = (cu, moi[l.ma][g])
    assert not lech, lech


# ─── 2. Lá ví dụ của sách ───────────────────────────────────────────────────

VI_DU_SACH = [
    # (bốn trụ sách in, giới, mục, các câu sách dẫn cho lá ấy, trang)
    ("Giáp Tuất|Kỷ Tỵ|Canh Tý|Đinh Hợi", "nữ", "hon_nhan", ["hn_nu_tai_quan_an"], 467),
    # «hai quan tranh hợp nhật chủ, chủ về hôn nhân không thuận» (cũng ở tr. 618, 620).
    ("Nhâm Dần|Nhâm Tý|Đinh Dậu|Tân Sửu", "nữ", "hon_nhan", ["hn_nu_tranh_hop"], 415),
    ("Tân Mão|Kỷ Hợi|Tân Mùi|Kỷ Sửu", "nam", "tai_van", ["tv_ngay_tai_kho"], 467),
    ("Đinh Sửu|Nhâm Tý|Nhâm Ngọ|Canh Tý", "nam", "hon_nhan", ["hn_nam_tai_ngay"], 468),
    ("Tân Tỵ|Bính Thân|Quý Mão|Giáp Dần", "nam", "hon_nhan", ["hn_nam_quy_nhan_ngay"], 468),
    ("Đinh Sửu|Ất Tỵ|Giáp Thìn|Nhâm Thân", "nam", "hon_nhan", ["hn_giap_thin_tuat", "hn_thuong_quan"], 472),
    ("Ất Mùi|Bính Tuất|Nhâm Tý|Kỷ Dậu", "nam", "hon_nhan", ["hn_nam_kinh_duong_ngay", "hn_thuong_quan"], 473),
    ("Kỷ Mão|Bính Tý|Bính Ngọ|Tân Mão", "nam", "hon_nhan",
     ["hn_thuong_quan", "hn_ti_kiep", "hn_kinh_duong", "hn_chi_ngay_xung_hinh"], 473),
    ("Quý Tỵ|Giáp Tý|Tân Hợi|Đinh Dậu", "nữ", "tai_van", ["tv_tai_ngay_van_tai"], 523),
    ("Đinh Sửu|Nhâm Tý|Nhâm Ngọ|Canh Tý", "nam", "tai_van", ["tv_tai_ngay_van_tai"], 524),
    # Chương 20 «Công danh»: tám lá sách tự dẫn câu.
    ("Giáp Tuất|Kỷ Tỵ|Canh Tý|Đinh Hợi", "nữ", "cong_danh", ["cd_tai_quan_an"], 549),
    ("Giáp Thìn|Mậu Thìn|Canh Tuất|Quý Mùi", "nam", "cong_danh", ["cd_an_hoa_cai"], 550),
    ("Nhâm Tý|Quý Mão|Tân Dậu|Quý Tỵ", "nam", "cong_danh", ["cd_nhuoc_thuc_thuong"], 551),
    ("Nhâm Ngọ|Canh Tuất|Đinh Mùi|Nhâm Dần", "nam", "cong_danh", ["cd_dinh_nham_dan"], 554),
    ("Ất Hợi|Đinh Hợi|Quý Mùi|Tân Dậu", "nữ", "cong_danh", ["cd_kinh_duong_sat"], 555),
    ("Tân Tỵ|Bính Thân|Ất Mão|Kỷ Mão", "nam", "cong_danh", ["cd_thuong_quan_hop_sat"], 555),
    # Bản in ghi giờ «Giáp tuất»; ngày Mậu không có giờ Giáp Tuất, giờ mang can Giáp của ngày Mậu là Giáp Dần.
    ("Kỷ Mão|Đinh Mão|Mậu Thìn|Giáp Dần", "nam", "cong_danh", ["cd_sat_an_tuong_sinh"], 555),
    ("Nhâm Thìn|Kỷ Dậu|Tân Mão|Mậu Tuất", "nam", "cong_danh", ["cd_thuong_quan_an"], 556),
]


@pytest.mark.parametrize("chuoi,gioi,muc,ma_sach_dan,trang", VI_DU_SACH)
def test_la_vi_du_cua_sach(chuoi, gioi, muc, ma_sach_dan, trang):
    khop = {x["ma"] for x in xet_muc(_tim_la(chuoi, gioi), muc)}
    thieu = [m for m in ma_sach_dan if m not in khop]
    assert not thieu, f"tr. {trang}: sách dẫn {thieu} cho lá {chuoi} mà máy không khớp; máy khớp {sorted(khop)}"


def test_nu_tranh_hop_chi_khi_can_ngay_dung_mot():
    """tr. 478 đọc theo lá tr. 415: can đứng một là can ngày. Lá có ngày Mậu, hai Mậu một Quý thì không phải."""
    dem = {"khop": 0, "khong_phai_can_ngay": 0}
    for _dt, _g, st in _la_ngau_nhien(1500, 415):
        st = {**st, "gender": "nữ"}
        p = st["tu_tru"]["pillars"]
        ds = [p[t]["stem"] for t in ("year", "month", "day", "hour")]
        cap = [(m, h) for m, h in (("Kỷ", "Giáp"), ("Ất", "Canh"), ("Tân", "Bính"), ("Đinh", "Nhâm"), ("Quý", "Mậu"))
               if ds.count(m) == 1 and ds.count(h) == 2]
        if not cap:
            continue
        dung = ds[2] == cap[0][0]
        dem["khop" if dung else "khong_phai_can_ngay"] += 1
        assert ("hn_nu_tranh_hop" in {x["ma"] for x in xet_muc(st, "hon_nhan")}) == dung, ds
    assert min(dem.values()) >= 5, dem


def test_quan_sat_dung_phai_vuong_that():
    """tr. 466 «Quan, sát VƯỢNG làm dụng thần»: quan sát là dụng thần mà ít độ thì câu không hiện."""
    dem = {"vuong": 0, "khong_vuong": 0}
    for _dt, _g, st in _la_ngau_nhien(1500, 466):
        st = {**st, "gender": "nữ"}
        b = BoiCanh(st)
        if b.dung != b.hanh_nhom["quan_sat"]:
            continue
        vuong = all(b.do["quan_sat"] > v for k, v in b.do.items() if k != "quan_sat")   # ngang điểm thì chưa phải nhiều nhất
        dem["vuong" if vuong else "khong_vuong"] += 1
        assert ("hn_nu_quan_sat_dung" in {x["ma"] for x in xet_muc(st, "hon_nhan")}) == vuong, b.do
    assert min(dem.values()) >= 5, dem


def test_nghe_theo_hanh_dung_than_nhu_vi_du_sach(founder_state=None):
    """Chương 23: sách lấy hành của dụng thần rồi tra nghề, phương ở tr. 26."""
    st = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", gender="nam")
    sn = analyze_su_nghiep(st)
    hanh = st["dung_than"]["dung_than_element"]
    assert sn["recommendations"]["by_dung_than"]["element"] == hanh
    assert sn["recommendations"]["by_dung_than"]["loi_sach"] == so_luan.NGU_HANH[hanh]["nghe"]
    assert sn["recommendations"]["by_dung_than"]["trang"] == 26
    assert sn["avoid"]["from_ky_than"]["element"] == st["dung_than"]["ky_than_element"]


# ─── 3. Lưu niên: dấu hiệu năm hạn ──────────────────────────────────────────

def _ma_nam_han(st, nam, tuoi):
    return {x["ma"] for x in analyze_luu_nien(st, target_year=nam, current_age=tuoi, include_luu_nguyet=False)["nam_han"]}


def test_thien_khac_dia_xung_dung_vao_6_54_66_tuoi_nhu_sach():
    """Tr. 652: «Năm thiên khắc địa xung, 6 tuổi, 54 tuổi, 66 tuổi». Phép tính của máy phải ra đúng ba mốc ấy."""
    for nam_sinh in (1948, 1955, 1963, 1970, 1977, 1984, 1988, 1991, 1999, 2006):
        st = cast_bat_tu(birth_datetime_local=f"{nam_sinh}-07-15T10:00", gender="nam")
        moc = [k for k in range(1, 71) if "thien_khac_dia_xung" in _ma_nam_han(st, nam_sinh + k, k)]
        assert moc == [6, 54, 66], (nam_sinh, moc)


def test_tue_van_cung_gap_nhu_cac_la_sach_tu_luan_tr_568():
    """Chương 21, mục «tuế vận cùng gặp» (tr. 567–568): ba lá sách nêu rõ đại vận và năm.

    Chạy đúng đường trang gọi (không truyền tuổi). Hai lá máy ra đúng đại vận sách ghi và báo đúng dấu hiệu.
    """
    # Tr. 568: sinh 26/12/1893 (sách không ghi giờ; giờ không đổi thứ tự đại vận), «hành đại vận bính thìn. Năm 1976
    # là năm Bính thìn».
    st = cast_bat_tu(birth_datetime_local="1893-12-26T12:00", gender="nam")
    assert [st["tu_tru"]["pillars"][t]["stem"] + " " + st["tu_tru"]["pillars"][t]["branch"]
            for t in ("year", "month", "day")] == ["Quý Tỵ", "Giáp Tý", "Đinh Dậu"]
    ln = analyze_luu_nien(st, target_year=1976, include_luu_nguyet=False)
    assert "đại vận **Bính Thìn**" in ln["vs_dai_van"]["narrative"]
    assert "tue_van_cung_gap" in {x["ma"] for x in ln["nam_han"]}
    # Tr. 568, ví dụ 3: «từ 53 đến 62 tuổi hành đại vận đinh tị, gặp năm 1977 là đinh tị».
    st = _tim_la("Đinh Tỵ|Tân Hợi|Bính Tý|Nhâm Thìn", "nữ")
    van = next(c for c in st["dai_van"]["cycles"] if (c["stem"], c["branch"]) == ("Đinh", "Tỵ"))
    assert (van["start_age"], van["end_age"]) == (53, 62)
    ln = analyze_luu_nien(st, target_year=1977, include_luu_nguyet=False)
    assert "đại vận **Đinh Tỵ** (53–62 tuổi)" in ln["vs_dai_van"]["narrative"]
    assert "tue_van_cung_gap" in {x["ma"] for x in ln["nam_han"]}


def test_la_sach_tu_lech_tr_568_vi_du_2():
    """Tr. 568, ví dụ 2: bốn trụ in Kỷ Mão, Kỷ Tỵ, Kỷ Dậu, Giáp Tý; sách viết «năm 42 tuổi hành đại vận ất sửu, lưu niên
    cũng là ất sửu» (1985).

    Với bốn trụ ấy (sinh 12/5/1939, sáu ngày sau Lập Hạ, nam năm âm đi nghịch) phép khởi vận của chính sách (tr. 274–276)
    cho 2 tuổi khởi vận, đại vận Ất Sửu là vận thứ tư, 32–41 tuổi; tới 42 tuổi là Giáp Tý. Câu của sách chỉ đúng nếu
    trụ tháng là Canh Ngọ, mà mười thần sách in cạnh («Tỉ, Tỉ») lại khớp với Kỷ Tỵ. Máy theo bốn trụ in; bài kiểm này
    giữ kết quả ấy để ai sửa máy cho «khớp» câu kia thì thấy ngay.
    """
    st = cast_bat_tu(birth_datetime_local="1939-05-12T00:30", gender="nam")
    p = st["tu_tru"]["pillars"]
    assert "|".join(p[t]["stem"] + " " + p[t]["branch"] for t in ("year", "month", "day", "hour")) == \
        "Kỷ Mão|Kỷ Tỵ|Kỷ Dậu|Giáp Tý"
    van = [(c["stem"] + " " + c["branch"], c["start_age"]) for c in st["dai_van"]["cycles"][:5]]
    assert van == [("Mậu Thìn", 2), ("Đinh Mão", 12), ("Bính Dần", 22), ("Ất Sửu", 32), ("Giáp Tý", 42)]


def test_nam_ban_menh_va_nhap_mo():
    st = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", gender="nam")    # Mậu Thìn, ngày Nhâm Thìn
    ma = _ma_nam_han(st, 2024, 36)                                               # năm Giáp Thìn
    assert "ban_menh" in ma and "nhap_mo" in ma                                  # Thìn là mộ của Nhâm
    assert "ban_menh" not in _ma_nam_han(st, 2026, 38)


def test_phan_ngam_phuc_ngam_theo_tru_ngay():
    st = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", gender="nam")    # ngày Nhâm Thìn
    phuc = analyze_luu_nien(st, target_year=2012, current_age=24)               # Nhâm Thìn
    assert any(x["ma"] == "phan_phuc_ngam" and "phục ngâm" in x["vi_sao"] for x in phuc["nam_han"])
    phan = analyze_luu_nien(st, target_year=2018, current_age=30)               # Mậu Tuất: thổ khắc thủy, Tuất xung Thìn
    assert any(x["ma"] == "phan_phuc_ngam" and "phản ngâm" in x["vi_sao"] for x in phan["nam_han"])
    assert "ngay_xung_khac_nam" in {x["ma"] for x in phan["nam_han"]}


def test_nam_giao_van():
    st = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", gender="nam")
    c = st["dai_van"]["cycles"][2]
    assert "giao_van" in _ma_nam_han(st, 1988 + c["start_age"], c["start_age"])
    assert "giao_van" not in _ma_nam_han(st, 1988 + c["start_age"] + 4, c["start_age"] + 4)


def test_nam_han_do_tren_nhieu_la():
    dem, n = Counter(), 0
    rd = random.Random(11)
    for dt, _g, st in _la_ngau_nhien(400, 11):
        nam = rd.randint(2015, 2040)
        n += 1
        for m in _ma_nam_han(st, nam, nam - dt.year):
            dem[m] += 1
    assert set(dem) == set(luu_nien.SO_NAM_HAN), "có dấu hiệu không bao giờ hiện"
    assert max(dem.values()) / n < 0.30, dem.most_common(3)


# ─── 4. Trang thật: nhiều lá ────────────────────────────────────────────────

@pytest.fixture(scope="module")
def nhieu_la():
    return [(dt, g, st, _nam_muc(st, dt)) for dt, g, st in _la_ngau_nhien(250, 20261224)]


def _kho_loi_sach() -> str:
    ra: list[str] = []
    for nguon in (SO, TANG_PHU, so_doi_song.LOI_VAN_DUNG_KY, so_doi_song.LOI_HAI_QUAN_TRANH_HOP, luu_nien.SO_NAM_HAN,
                  [hon_nhan.LOI_CUNG_VI, hon_nhan.LOI_SAO_VO, hon_nhan.LOI_SAO_CHONG, hon_nhan.LOI_VAN_CUOI,
                   hon_nhan.CHO_SACH_LECH]):
        _gom_chu(nguon, ra)
    for mod in (so_luan, cach_cuc, dung_than, than_sat):
        for ten in dir(mod):
            if ten.isupper():
                _gom_chu(getattr(mod, ten), ra)
    ra += [f"{v['ung']} {v['benh']}" for v in TANG_PHU.values()]       # mục sức khỏe in liền hai câu của tr. 27
    return _chuan(" ¦ ".join(ra))


def test_cau_trong_ngoac_phai_co_trong_so(nhieu_la):
    kho = _kho_loi_sach()
    them = ("quá vượng hay quá suy", "Năm ứng hạn thường tự mình giải lấy, chủ yếu là căn cứ hỉ, kị thần để lợi dụng hay để tránh",
            # tên chương, tên bảng của sách (không phải lời luận)
            "Bảng chọn năm phối hôn", "Bệnh tật, tai hoạ", "Xếp loại những biểu hiện năm hạn của Tứ trụ",
            "Dự đoán theo Tứ trụ")
    thieu = Counter()
    for _dt, _g, _st, muc in nhieu_la:
        chu = _chuan(" ".join(_gom_chu(muc, [])))
        for cau in re.findall(r"«([^«»]{12,})»", chu):
            if cau not in kho and cau.rstrip(" .") not in kho and cau not in them:
                thieu[cau[:90]] += 1
    assert not thieu, thieu.most_common(8)


def test_khong_tieng_anh_khong_xung_ho(nhieu_la):
    for dt, g, _st, muc in nhieu_la:
        chu = _chuan(" ".join(_gom_chu(muc, [])))
        for tu in CHU_CAM + XUNG_HO:
            assert tu not in chu, (dt, g, tu, chu[max(0, chu.find(tu) - 80): chu.find(tu) + 80])
        assert "None" not in chu and "{" not in chu, (dt, g)


def test_moi_muc_co_loi_can_va_moi_la_mot_khac(nhieu_la):
    khac = {k: set() for k in ("hon_nhan", "su_nghiep", "tai_van", "suc_khoe")}
    for dt, g, _st, muc in nhieu_la:
        for k in khac:
            m = muc[k]
            assert m["paradigm_guard"] and m["closing"] and m["source_ref"].startswith("Thiệu Vĩ Hoa"), (dt, k)
            assert isinstance(m["loi_sach"], list) and isinstance(m["loi_sach_rong"], list), (dt, k)
            for c in m["loi_sach"] + m["loi_sach_rong"]:
                assert c["cau"] and c["trang"] and c["vi_sao"], (dt, k, c["ma"])
                assert c["rong"] == (not c["chia_nhom"] and c["ty_le"] > MOC_CAU_RONG), c["ma"]
            assert not any(c["rong"] for c in m["loi_sach"]) and all(c["rong"] for c in m["loi_sach_rong"])
            khac[k].add(tuple(sorted(c["ma"] for c in m["loi_sach"])))
    assert len(khac["hon_nhan"]) > 150 and len(khac["tai_van"]) > 80, {k: len(v) for k, v in khac.items()}
    assert len(khac["su_nghiep"]) > 15 and len(khac["suc_khoe"]) > 10, {k: len(v) for k, v in khac.items()}


def test_cau_hien_chinh_khong_roi_vao_qua_mot_phan_ba_so_la(nhieu_la):
    dem = Counter()
    chia_nhom = {l.ma for l in SO if l.chia_nhom}
    for _dt, _g, _st, muc in nhieu_la:
        for k in ("hon_nhan", "su_nghiep", "tai_van", "suc_khoe"):
            for c in muc[k]["loi_sach"]:
                dem[c["ma"]] += 1
    qua = {m: n for m, n in dem.items() if m not in chia_nhom and n / len(nhieu_la) > 0.36}
    assert not qua, qua


def test_cau_cua_nam_khong_hien_cho_nu_va_nguoc_lai(nhieu_la):
    gioi_cua = {l.ma: l.gioi for l in SO}
    for dt, g, _st, muc in nhieu_la:
        for c in muc["hon_nhan"]["loi_sach"] + muc["hon_nhan"]["loi_sach_rong"]:
            assert gioi_cua[c["ma"]] in ("", g), (dt, g, c["ma"])
    st_nam = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", gender="nam")
    st_nu = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", gender="nữ")
    assert analyze_hon_nhan(st_nam)["partner_star"]["main_star"] == "Chính Tài"
    assert analyze_hon_nhan(st_nu)["partner_star"]["main_star"] == "Chính Quan"
    assert ({c["ma"] for c in analyze_hon_nhan(st_nam)["loi_sach"]} != {c["ma"] for c in analyze_hon_nhan(st_nu)["loi_sach"]})


def test_phep_dem_khop_voi_danh_sach(nhieu_la):
    for dt, _g, st, muc in nhieu_la[:80]:
        hn = muc["hon_nhan"]
        assert hn["overall"]["so_khen"] == sum(c["loai"] == "khen" for c in hn["loi_sach"]), dt
        assert hn["overall"]["so_dan"] == sum(c["loai"] == "dan" for c in hn["loi_sach"]) == len(hn["warnings"]), dt
        assert "phép đếm" in hn["overall"]["narrative"]
        for k, ten in (("tai_van", "tai_van"), ("su_nghiep", "quan_van"), ("suc_khoe", "benh_tat")):
            assert muc[k]["tom_dem"] == goi_muc(st, ten, BoiCanh(st), "")["tom_dem"] or muc[k]["tom_dem"]["so_khen"] == sum(
                c["loai"] == "khen" for c in muc[k]["loi_sach"]), (dt, k)


# ─── 5. Từng mục: phép tính khớp với lá ─────────────────────────────────────

def test_suc_khoe_bang_ngu_hanh_theo_do_va_tang_phu_theo_sach(nhieu_la):
    for dt, _g, st, muc in nhieu_la[:120]:
        sk = muc["suc_khoe"]
        bang = {h["element"]: h for h in sk["ngu_hanh_table"]}
        assert list(bang) == ["mộc", "hỏa", "thổ", "kim", "thủy"]
        do = st["ngu_hanh"]["day_master_assessment"]["do_vuong"]["theo_hanh"]
        for h, o in bang.items():
            assert o["do"] == round(do[h]["tong"], 1) and o["loi_sach"] == TANG_PHU[h]["ung"], (dt, h)
        assert abs(sum(o["ty_le"] for o in bang.values()) - 100) < 0.6
        nhieu, it = sk["imbalance"]["excess"][0], sk["imbalance"]["deficient"][0]
        assert bang[nhieu]["do"] == max(o["do"] for o in bang.values())
        assert bang[it]["do"] == min(o["do"] for o in bang.values())
        tong_do = sum(o["do"] for o in bang.values()) or 1.0
        exp_warns = []
        if bang[nhieu]["do"] / tong_do >= 0.30:
            exp_warns.append(nhieu)
        if it != nhieu and bang[it]["do"] / tong_do <= 0.10:
            exp_warns.append(it)
        assert [w["element"] for w in sk["tang_phu_warnings"]] == exp_warns
        assert sk["can_bang_ngu_hanh"] == (len(exp_warns) == 0)
        assert all(w["trang"] == 27 and TANG_PHU[w["element"]]["benh"] in w["narrative"] for w in sk["tang_phu_warnings"])
        assert "không thay cho thầy thuốc" in sk["paradigm_guard"]


def test_tai_van_ban_do_tai_khop_bon_tru(nhieu_la):
    from engine.bat_tu.thap_than import thap_than_of

    for dt, _g, st, muc in nhieu_la[:120]:
        tv = muc["tai_van"]
        p = st["tu_tru"]["pillars"]
        nc = p["day"]["stem"]
        dem = 0
        for pos in ("year", "month", "day", "hour"):
            dem += pos != "day" and thap_than_of(nc, p[pos]["stem"]) in ("Chính Tài", "Thiên Tài")
            dem += sum(thap_than_of(nc, hs) in ("Chính Tài", "Thiên Tài") for hs in p[pos]["hidden_stems"])
        assert tv["tai_map"]["total_count"] == dem, dt
        vuong = st["ngu_hanh"]["day_master_assessment"]["ty_le_phe_minh"] >= 40
        assert tv["dm_tai_balance"]["nhat_chu"] == ("vượng" if vuong else "nhược"), dt
        assert len(tv["dai_van_tai_timing"]) == len(st["dai_van"]["cycles"])
        for c in tv["dai_van_tai_timing"]:
            assert c["trung_dung"] == (st["dung_than"]["dung_than_element"] in (c["stem_element"], c["branch_element"]))
        assert "không đoán giàu hay nghèo" in tv["paradigm_guard"]


def test_luu_nien_nhan_theo_hanh_dung_than(nhieu_la):
    for dt, _g, st, muc in nhieu_la[:120]:
        ln = muc["luu_nien"]
        ov, d = ln["overall_verdict"], st["dung_than"]
        hanh = {ln["luu_nien"]["stem_element"], ln["luu_nien"]["branch_element"]}
        assert ov["matches_dung_than"] == (d["dung_than_element"] in hanh), dt
        assert ov["matches_ky_than"] == (d["ky_than_element"] in hanh), dt
        assert ov["nhan"] and ov["trang"] == 382 and ov["loi_sach"] in ov["narrative"]
        assert len(ln["luu_nguyet"]) == 12 and all(m["nhan"] for m in ln["luu_nguyet"])
        assert "không đoán năm nay được hay mất" in ln["paradigm_guard"]


def test_cung_phoi_la_chi_ngay_va_co_loi_sach():
    st = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", gender="nam")
    hn = analyze_hon_nhan(st)
    assert hn["method_id"] == "bat_tu_hon_nhan_v2"
    assert hn["cung_phoi"]["branch"] == st["tu_tru"]["pillars"]["day"]["branch"] == "Thìn"
    assert hon_nhan.LOI_CUNG_VI in hn["cung_phoi"]["narrative"] and "tr. 463" in hn["cung_phoi"]["narrative"]
    assert hn["partner_star"]["total_count"] == 1 and "Ngọ" in hn["partner_star"]["hidden_positions"][0]
    assert hn["overall"]["label"] in ("thuận", "thử thách", "trung bình")
    assert hn["cho_sach_lech"] and hn["cho_sach_lech"][0]["trang"] == 463
    with pytest.raises(ValueError, match="tu_tru"):
        analyze_hon_nhan({})


# ─── 6. Khuôn dữ liệu cho test giao diện ────────────────────────────────────

def test_du_lieu_mau_cua_test_giao_dien_khop_voi_may():
    """`client/webapp/src/components/BatTuPanel.test.js` dựng trang bằng tệp này. Tệp phải là kết quả máy đang cho,
    không thì test giao diện xanh trên một khuôn dữ liệu đã cũ."""
    spec = importlib.util.spec_from_file_location("xuat_mau", GOC / "scripts" / "xuat_mau_giao_dien_bat_tu.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.TEP.read_text(encoding="utf-8") == mod.chuoi(), (
        "dữ liệu mẫu đã cũ: chạy .venv/bin/python3 scripts/xuat_mau_giao_dien_bat_tu.py rồi commit tệp JSON")


# ─── Lục thân: ba ví dụ có lá của chính sách ─────────────────

def _khop(st: dict, muc: str) -> dict:
    return {x["ma"]: x for x in so_doi_song.xet_muc(st, muc)}


def test_vi_du_sach_chinh_an_lam_trach_ma_trang_436():
    """Ví dụ 3, tr. 436 (nam): Quý Mão, Ất Mão, Kỷ Tỵ, Quý Dậu. Sách: «chính ấn lâm trạch mã cho nên đoán mẹ lập
    nghiệp ở phương xa». Chính ấn của Kỷ là Bính, bản khí của chi ngày Tỵ; Tỵ là dịch mã của chi năm Mão."""
    k = _khop(_tim_la("Quý Mão|Ất Mão|Kỷ Tỵ|Quý Dậu", "nam"), "cha_me")
    assert "cm_an_dich_ma" in k and k["cm_an_dich_ma"]["trang"] == 435
    assert "Tỵ" in k["cm_an_dich_ma"]["vi_sao"] and "chính ấn" in k["cm_an_dich_ma"]["vi_sao"]


def test_vi_du_sach_lenh_thang_gap_xung_trang_461():
    """Ví dụ 3, tr. 460–461 (nữ): Kỷ Mão, Bính Tý, Bính Ngọ, Canh Dần. Sách: «ngày tháng tương xung cho nên anh em
    kẻ nam người bắc»."""
    k = _khop(_tim_la("Kỷ Mão|Bính Tý|Bính Ngọ|Canh Dần", "nữ"), "anh_em")
    assert "ae_lenh_thang_xung" in k and "Tý xung chi ngày Ngọ" in k["ae_lenh_thang_xung"]["vi_sao"]


def test_vi_du_sach_ti_kiep_kinh_duong_deu_co_trang_461():
    """Ví dụ 4, tr. 461 (nữ): Quý Mão, Ất Sửu, Giáp Tý, Quý Dậu. Sách: «Tứ trụ này tỉ kiếp, kình dương đều có nên
    không những anh em không hòa thuận mà thường cãi vã nhau». Kiếp tài Ất lộ ở can tháng; kình dương của Giáp là Mão."""
    k = _khop(_tim_la("Quý Mão|Ất Sửu|Giáp Tý|Quý Dậu", "nữ"), "anh_em")
    assert "ae_ti_kiep_kinh_duong" in k
    assert "can tháng Ất" in k["ae_ti_kiep_kinh_duong"]["vi_sao"] and "trụ năm" in k["ae_ti_kiep_kinh_duong"]["vi_sao"]


def test_vi_du_sach_chuong_to_nghiep():
    """Bốn lá ví dụ của chương 13, mỗi lá sách luận bằng một câu:
    ví dụ 4 tr. 449–450 (Ất Dậu, Đinh Hợi, Quý Mão, Bính Thìn): «Trên trụ năm, trụ tháng có tài, thực»;
    ví dụ 3 tr. 453 (Bính Tý, Canh Tý, Quý Mùi, Quý Hợi): «chi tháng giống chi năm nên "không có tổ nghiệp"»;
    ví dụ 5 tr. 453 (Kỷ Sửu, Kỷ Tỵ, Tân Hợi, Kỷ Hợi): «rất nhiều kiêu thần … "bỏ tổ nghiệp, rời quê hương"»;
    ví dụ 6 tr. 453 (Ất Hợi, Giáp Thân, Bính Dần, Kỷ Sửu): «"Tứ trụ gặp cả kiêu và ấn" cho nên đời ông cha nghèo phiêu bạt»."""
    for chuoi, ma in (("Ất Dậu|Đinh Hợi|Quý Mão|Bính Thìn", "tn_tai_thuc_nam_thang"),
                      ("Bính Tý|Canh Tý|Quý Mùi|Quý Hợi", "tn_chi_thang_giong_chi_nam"),
                      ("Kỷ Sửu|Kỷ Tỵ|Tân Hợi|Kỷ Hợi", "tn_kieu_tru_nam"),
                      ("Ất Hợi|Giáp Thân|Bính Dần|Kỷ Sửu", "tn_kieu_an_deu_co")):
        assert ma in _khop(_tim_la(chuoi, "nam"), "to_nghiep"), (chuoi, ma)


def test_cau_ve_sao_con_cua_nam_khong_hien_cho_nu():
    """Ba câu tr. 507 nói thương quan, thực thần làm khó đường con: với nữ, thực thương lại chính là sao con (tr. 502)."""
    for l in SO:
        if l.ma.startswith("cc_nam_"):
            assert l.gioi == "nam", l.ma
    so_nu = 0
    for _, gioi, st in _la_ngau_nhien(60, 5):
        if gioi == "nữ":
            so_nu += 1
            assert not any(x["ma"].startswith("cc_nam_") for x in so_doi_song.xet_muc(st, "con_cai"))
    assert so_nu >= 15


# ─── Chương 22 «Tính cách» (tr. 573–582) ────────────────────────────────────

def _tinh_cach(st):
    from engine.bat_tu.luan_giai import compose_luan_giai
    return compose_luan_giai(st)["tinh_cach"]


def test_tinh_cach_vao_bai_luan_voi_loi_dan_cua_sach(nhieu_la):
    ma_theo_la = []
    for _, _, st, _muc in nhieu_la:
        tc = _tinh_cach(st)
        assert tc["loi_mo"]["trang"] == 573 and tc["loi_dan"]["trang"] == 582 and "không câu nệ" in tc["loi_dan"]["cau"]
        assert "chê nặng lời" in tc["chua_chep"]
        tat_ca = tc["loi_sach"] + tc["loi_sach_rong"]
        assert all(c["ma"].startswith("tc_") and 573 <= c["trang"] <= 582 for c in tat_ca)
        ma = {c["ma"] for c in tat_ca}
        ma_theo_la.append(frozenset(ma))
        # Lá nào cũng có một hành đứng đầu, nên luôn có ít nhất một câu của nhóm «hành nhiều, hành vượng».
        assert ma & {"tc_kim_nhieu_moc_thinh", "tc_thuy_nhieu", "tc_tho_moc_vuong", "tc_hoa_kim_vuong", "tc_thuy_vuong"}
        # Mười câu lấy tên dụng thần làm điều kiện (tr. 581) không vào sổ; bảng ngoại cách chỉ ra một câu.
        assert not [m for m in ma if m.startswith("tc_dung_")]
        cach = [m for m in ma if m.startswith("tc_cach_")]
        assert len(cach) <= 1
        assert bool(cach) <= bool(st.get("extreme_pattern"))
    assert len(set(ma_theo_la)) > len(ma_theo_la) * 0.6, "phần lớn các lá phải ra bộ câu khác nhau"


def test_tinh_cach_cac_dau_hieu_ro():
    def ma(chuoi, gioi="nam"):
        return {x["ma"] for x in xet_muc(_tim_la(chuoi, gioi), "tinh_cach")}

    # Ngày Canh Thìn là một trong bốn ngày khôi canh (tr. 301); cả bốn trụ dương.
    m = ma("Giáp Tý|Bính Dần|Canh Thìn|Canh Thìn")
    assert {"tc_khoi_cuong", "tc_khoi_cuong_qua_doan", "tc_thuan_am_duong"} <= m
    # Bốn trụ Giáp Tý, Bính Dần, Mậu Thìn, Canh Thân: ba trụ đầu thuộc tuần Giáp Tý, trụ giờ thuộc tuần Giáp Dần.
    assert "tc_cung_tuan" not in ma("Giáp Tý|Bính Dần|Mậu Thìn|Canh Thân")
    # Giáp Tý, Bính Dần, Kỷ Tỵ, Kỷ Tỵ: cả bốn trụ nằm trong mười can chi từ Giáp Tý tới Quý Dậu.
    assert "tc_cung_tuan" in ma("Giáp Tý|Bính Dần|Kỷ Tỵ|Kỷ Tỵ")
    # Mệnh nữ thân nhược chỉ hiện cho nữ.
    for chuoi in ("Giáp Tý|Bính Dần|Kỷ Tỵ|Kỷ Tỵ", "Nhâm Thìn|Tân Hợi|Mậu Tuất|Bính Thìn"):
        assert "tc_nu_than_nhuoc" not in ma(chuoi, "nam")



# ─── Mười thần ở từng trụ (phần nhập môn, tr. 89–96) ────────────────────────

def test_muoi_than_tru_xet_dung_cho(nhieu_la):
    """Tr. 90: «can tháng hoặc chi tháng». Dựng lại phép ấy ngoài sổ rồi so trên nhiều lá."""
    from engine.bat_tu import thap_than_of
    from engine.bat_tu.do_vuong import TANG_CAN_DO

    def ban_khi(chi):
        return max(TANG_CAN_DO[chi], key=lambda x: x[1])[0]
    don = {"mt_quan_nam": ("year", "Chính Quan"), "mt_quan_gio": ("hour", "Chính Quan"), "mt_an_thang": ("month", "Chính Ấn"),
           "mt_kieu_thang": ("month", "Thiên Ấn"), "mt_ti_nam": ("year", "Tỷ Kiên"), "mt_thuc_nam": ("year", "Thực Thần"),
           "mt_tai_gio": ("hour", "Chính Tài")}
    co = Counter()
    for _, _, st, _ in nhieu_la:
        p = st["tu_tru"]["pillars"]
        ma = {x["ma"] for x in xet_muc(st, "muoi_than_tru")}
        for m, (tru, than) in don.items():
            nc = p["day"]["stem"]
            that = than in (thap_than_of(nc, p[tru]["stem"]), thap_than_of(nc, ban_khi(p[tru]["branch"])))
            assert (m in ma) == that, (m, p)
            co[m] += that
        for m, ten in (("mt_quan_ngay", "Chính Quan"), ("mt_ti_ngay", "Tỷ Kiên")):
            assert (m in ma) == (thap_than_of(p["day"]["stem"], ban_khi(p["day"]["branch"])) == ten)
    assert min(co.values()) >= 5, co


def test_muoi_than_tru_khac_nhau_giua_cac_la_va_noi_ro_cho_de_lai(nhieu_la):
    from engine.bat_tu.luan_giai import compose_luan_giai
    bo = Counter()
    for _, _, st, _ in nhieu_la[:120]:
        bo[tuple(x["ma"] for x in xet_muc(st, "muoi_than_tru"))] += 1
    assert len(bo) >= 60 and bo.most_common(1)[0][1] <= 12, bo.most_common(3)
    mt = compose_luan_giai(nhieu_la[0][2])["muoi_than_tru"]
    assert "tr. 90" in mt["cach_xet"] and "thương quan (sách không có mục này)" in mt["chua_chep"]


def test_phan_tram_giu_hai_chu_so_thap_phan_duoi_1_phan_tram():
    from engine.bat_tu.so_doi_song import _phan_tram
    assert _phan_tram(0.05) == "0,05%"
    assert _phan_tram(0.31) == "0,31%"
    assert _phan_tram(0.0) == "0,0%"
    assert _phan_tram(1.5) == "1,5%"
    assert _phan_tram(12.4) == "12%"


def test_nhom_dieu_kien_cung_muc_va_dem_doc_lap(nhieu_la):
    from engine.bat_tu.so_doi_song import NHOM_DIEU_KIEN_CUNG_MUC
    theo_ma = {l.ma: l for l in SO}
    assert len(NHOM_DIEU_KIEN_CUNG_MUC) == 7
    for nhom, ds in NHOM_DIEU_KIEN_CUNG_MUC.items():
        assert len(ds) >= 2, nhom
        mucs = {theo_ma[m].muc for m in ds}
        assert len(mucs) == 1, (nhom, mucs)
    thay_trung = 0
    for _dt, g, st, _muc in nhieu_la:
        for muc_ten in {theo_ma[ds[0]].muc for ds in NHOM_DIEU_KIEN_CUNG_MUC.values()}:
            goi = goi_muc(st, muc_ten, BoiCanh(st), "")
            chinh = goi["loi_sach"]
            ma_chinh = {x["ma"] for x in chinh}
            td = goi["tom_dem"]
            assert td["so_nhom_doc_lap"] + td["so_cau_trung_dieu_kien"] == len(chinh)
            for nhom, ds in NHOM_DIEU_KIEN_CUNG_MUC.items():
                if theo_ma[ds[0]].muc != muc_ten:
                    continue
                hop_gioi = [m for m in ds if theo_ma[m].gioi in ("", g)]
                if len(hop_gioi) >= 2:
                    khop_ds = [m in ma_chinh for m in hop_gioi]
                    assert len(set(khop_ds)) == 1, (nhom, g, dict(zip(hop_gioi, khop_ds)))
            if td["so_cau_trung_dieu_kien"] > 0:
                thay_trung += 1
                assert "điều kiện gốc khác nhau" in td["narrative"]
                assert any(x["cung_dieu_kien_voi"] for x in chinh)
            else:
                assert "điều kiện gốc khác nhau" not in td["narrative"]
    assert thay_trung >= 10, thay_trung
