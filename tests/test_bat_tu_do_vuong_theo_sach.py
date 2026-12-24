"""Vượng suy của nhật chủ: phép tính điểm 360 độ của «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa), tr. 331–355.

Các con số mong đợi ở đây chép từ SÁCH (bảy lá sách làm sẵn, bảng độ nhân nguyên tr. 342, mốc 40%
tr. 352), không lấy từ kết quả của máy. Chỗ sách tự lệch thì phải có dòng trong `CHO_SACH_LECH`.
"""
from __future__ import annotations

import random
from collections import Counter
from datetime import datetime

import pytest

from engine.bat_tu import cast_bat_tu
from engine.bat_tu.do_vuong import (
    CHO_SACH_LECH,
    NGUONG_VUONG,
    TANG_CAN_DO,
    danh_gia_nhat_chu,
    hanh_nam_lenh_theo_ngay,
    tinh_do_vuong,
)


def la(chuoi: str) -> dict:
    return {k: {"stem": v.split()[0], "branch": v.split()[1]}
            for k, v in zip(("year", "month", "day", "hour"), chuoi.split("|"))}


def test_bang_nhan_nguyen_moi_chi_30_do_ca_vong_360():
    """Tr. 342: mỗi chi 30 độ chia cho các nhân nguyên; mười hai chi là 360 độ."""
    assert len(TANG_CAN_DO) == 12
    for chi, ds in TANG_CAN_DO.items():
        assert sum(d for _, d in ds) == 30, chi
    assert sum(d for ds in TANG_CAN_DO.values() for _, d in ds) == 360
    # Vài ô chép tay từ ảnh trang 342
    assert TANG_CAN_DO["Tý"] == (("Quý", 30),)
    assert TANG_CAN_DO["Ngọ"] == (("Đinh", 21), ("Kỷ", 9))
    assert TANG_CAN_DO["Hợi"] == (("Nhâm", 21), ("Giáp", 9))
    assert TANG_CAN_DO["Dần"] == (("Giáp", 18), ("Bính", 9), ("Mậu", 3))


# (lá, {hành: độ sách in}, sai số cho phép, kết luận của sách, trang)
VI_DU_SACH = [
    ("Ất Dậu|Canh Thìn|Quý Dậu|Mậu Ngọ", {"mộc": 6, "hỏa": 21, "thổ": 76, "kim": 96, "thủy": 19}, 1, "vượng", 351),
    ("Giáp Ngọ|Đinh Mão|Bính Tuất|Mậu Tuất", {"mộc": 3, "hỏa": 158, "thổ": 69, "kim": 7}, 1, "vượng", 349),
    # Ví dụ 6: sách trừ 6 độ ở chỗ luật của chính nó ghi 8 (CHO_SACH_LECH) nên mộc, kim lệch 2
    ("Nhâm Thân|Đinh Mùi|Bính Thân|Tân Mão", {"mộc": 27, "hỏa": 51, "thổ": 43, "kim": 42, "thủy": 34}, 2, "nhược", 350),
]


@pytest.mark.parametrize("chuoi,do_sach,sai_so,ket_luan,trang", VI_DU_SACH)
def test_vi_du_sach_lam_san(chuoi, do_sach, sai_so, ket_luan, trang):
    d = tinh_do_vuong(la(chuoi))
    for hanh, do in do_sach.items():
        assert abs(d["theo_hanh"][hanh]["tong"] - do) <= sai_so, (trang, hanh, d["theo_hanh"][hanh])
    assert d["vuong"] == (ket_luan == "vượng"), trang


def test_vi_du_5_nhuoc_nhu_sach():
    """Tr. 350: sách kết luận nhược; máy cũng nhược, chỗ lệch số độ có ghi sổ."""
    d = tinh_do_vuong(la("Tân Mão|Mậu Tuất|Quý Mão|Kỷ Mùi"))
    assert not d["vuong"]
    assert abs(d["theo_hanh"]["thổ"]["tong"] - 137) <= 1 and abs(d["theo_hanh"]["mộc"]["tong"] - 52) <= 1
    assert any(x["trang"] == "350" for x in CHO_SACH_LECH)


@pytest.mark.parametrize("chuoi", ["Tân Mão|Canh Dần|Giáp Thìn|Ất Hợi", "Ất Mão|Canh Thìn|Đinh Mão|Nhâm Dần"])
def test_hai_la_moc_doc_vuong(chuoi):
    """Tr. 348 và 353: «Toàn bộ ngũ hành đều thuộc phe mình nên là mộc độc vượng»."""
    d = tinh_do_vuong(la(chuoi))
    assert d["doc_vuong"] and d["vuong"] and d["nhat_chu"]["hanh"] == "mộc"
    assert d["ty_le_phe_minh"] == 100.0


def test_vi_du_1_sach_cong_thieu_co_ghi_so():
    """Tr. 346–347: bảng của sách bỏ sót 30 độ kim của chi Dậu; máy tính đủ thì ra nhược, và sổ phải ghi."""
    d = tinh_do_vuong(la("Ất Tỵ|Ất Dậu|Kỷ Mùi|Nhâm Thân"))
    assert not d["vuong"]
    assert any("346" in str(x["trang"]) and "Dậu" in x["sach"] for x in CHO_SACH_LECH)


def test_moc_40_phan_tram():
    """Tr. 352: từ 40% trở lên là vượng."""
    assert NGUONG_VUONG == 40.0
    for chuoi in ("Ất Dậu|Canh Thìn|Quý Dậu|Mậu Ngọ", "Tân Mão|Mậu Tuất|Quý Mão|Kỷ Mùi"):
        d = tinh_do_vuong(la(chuoi))
        assert d["vuong"] == (d["ty_le_phe_minh"] >= 40.0)
        tong = sum(v["tong"] for v in d["theo_hanh"].values())
        assert abs(tong - d["tong"]) < 0.01
        assert abs(d["phe_minh"]["do"] + d["phe_khac"]["do"] - d["tong"]) < 0.01


def test_nam_lenh_theo_ngay_trong_thang():
    """Tr. 346: bốn tháng Thìn, Mùi, Tuất, Sửu, 18 ngày cuối thổ nắm lệnh; trước đó là hành của mùa."""
    assert hanh_nam_lenh_theo_ngay("Thìn", 25)[0] == "mộc"
    assert hanh_nam_lenh_theo_ngay("Thìn", 10)[0] == "thổ"
    assert hanh_nam_lenh_theo_ngay("Mùi", 20)[0] == "hỏa"
    assert hanh_nam_lenh_theo_ngay("Tuất", 19)[0] == "kim"
    assert hanh_nam_lenh_theo_ngay("Sửu", 18.5)[0] == "thủy"
    assert hanh_nam_lenh_theo_ngay("Sửu", 3)[0] == "thổ"
    for chi, hanh in (("Dần", "mộc"), ("Ngọ", "hỏa"), ("Dậu", "kim"), ("Tý", "thủy")):
        assert hanh_nam_lenh_theo_ngay(chi, 1)[0] == hanh_nam_lenh_theo_ngay(chi, 29)[0] == hanh


def test_cong_cho_cho_lap_la_giu_khoa_cu_va_co_nguon():
    a = danh_gia_nhat_chu(la("Ất Dậu|Canh Thìn|Quý Dậu|Mậu Ngọ"))
    assert a["strength_tag"] == "strong" and a["day_master_element"] == "thủy"
    assert set(a["breakdown"]) == {"ti_kiep_support", "an_seal", "thuc_thuong_output", "tai_wealth", "quan_sat_pressure"}
    assert abs(sum(a["do_theo_nhom"].values()) - a["do_vuong"]["tong"]) < 0.01
    assert "tr." in a["nguon"] and "40%" in a["loi_ket"]


def test_nhieu_la_moi_la_mot_ket_qua():
    """Chạy nhiều ngày sinh: kết quả phải khác nhau, có cả vượng lẫn nhược, không nghiêng hẳn về một bên."""
    rd = random.Random(20261223)
    dem, ty_le = Counter(), set()
    for _ in range(400):
        dt = datetime(rd.randint(1935, 2020), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), rd.randint(0, 59))
        a = cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"),
                        gender=rd.choice(["nam", "nữ"]))["ngu_hanh"]["day_master_assessment"]
        assert 0.0 <= a["ty_le_phe_minh"] <= 100.0 and a["do_vuong"]["tong"] > 0
        assert a["strength_tag"] in ("strong", "weak")
        assert (a["strength_tag"] == "strong") == (a["ty_le_phe_minh"] >= 40.0)
        dem[a["strength_tag"]] += 1
        ty_le.add(a["ty_le_phe_minh"])
    assert len(ty_le) > 300
    assert 0.15 < dem["weak"] / 400 < 0.85


def test_sinh_thang_tho_dau_thang_va_cuoi_thang_khac_lenh():
    """Cùng tháng Thìn: sinh đầu tháng mộc nắm lệnh, sinh cuối tháng thổ nắm lệnh (tr. 346)."""
    dau = cast_bat_tu(birth_datetime_local="1990-04-08T10:00", gender="nam")
    cuoi = cast_bat_tu(birth_datetime_local="1990-05-02T10:00", gender="nam")
    assert dau["tu_tru"]["pillars"]["month"]["branch"] == cuoi["tu_tru"]["pillars"]["month"]["branch"] == "Thìn"
    lenh = lambda r: r["ngu_hanh"]["day_master_assessment"]["do_vuong"]["lenh"]["hanh"]  # noqa: E731
    cuc = lambda r: [c for c in r["ngu_hanh"]["day_master_assessment"]["do_vuong"]["cuc_chi"]  # noqa: E731
                     if c.get("hoa") and "month" in c["cac_tru"]]
    if not cuc(dau):
        assert lenh(dau) == "mộc"
    if not cuc(cuoi):
        assert lenh(cuoi) == "thổ"
