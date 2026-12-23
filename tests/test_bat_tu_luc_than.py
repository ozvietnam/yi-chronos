"""Lục thân: máy chỉ kê sao, cung theo câu sách và chỗ đứng của sao trong lá; không luận, không đoán.

Lá mẫu 1988-06-05 23:30 (Mậu Thìn, Mậu Ngọ, Nhâm Thìn, Canh Tý), các vị trí mong đợi tính tay.
"""
from __future__ import annotations

import random
from datetime import datetime

import pytest

from engine.bat_tu import analyze_luc_than, cast_bat_tu
from engine.bat_tu import luc_than

CHU_CAM = ("mất sớm", "chết", "scandal", "cướp", "khắc chồng", "khắc vợ", "ly hôn", "nguy hiểm", "KHÔNG ",
           "visible", "hidden", "MẠNH", "YẾU", "VẮNG MẶT", "Cảnh báo")


@pytest.fixture(scope="module")
def lt():
    return analyze_luc_than(cast_bat_tu(birth_datetime_local="1988-06-05T23:30", timezone="Asia/Ho_Chi_Minh",
                                        gender="nam"))


def _theo_ten(kq):
    return {r["name"]: r for r in kq["relations"]}


def test_cac_muc(lt):
    for k in ("method_id", "source_ref", "paradigm_guard", "gender", "loi_bon_cung", "pillar_overview", "relations",
              "chua_doi_chieu", "closing"):
        assert k in lt, k
    assert lt["method_id"] == "bat_tu_luc_than_v3" and "không đoán" in lt["paradigm_guard"]
    assert "chưa được chép" in lt["chua_doi_chieu"] and lt["loi_mo_to_nghiep"]["trang"] == 448
    for muc, chuong in (("cha_me", "chương 12"), ("to_nghiep", "chương 13"), ("anh_em", "chương 14"),
                        ("con_cai", "chương 16")):
        assert set(lt[muc]) == {"loi_sach", "loi_sach_rong", "tom_dem", "cach_doc_thu_hai"} and chuong in lt[muc]["tom_dem"]["narrative"]
        for c in lt[muc]["loi_sach"] + lt[muc]["loi_sach_rong"]:
            assert c["cau"] and c["trang"] and c["vi_sao"] and c["ty_le"] is not None, c


def test_nam_co_nam_quan_he_moi_cai_co_cau_sach(lt):
    r = _theo_ten(lt)
    assert list(r) == ["Cha", "Mẹ", "Anh chị em", "Vợ", "Con"]
    assert {x["trang"] for x in r.values()} == {433, 454, 463, 501}
    for x in r.values():
        assert f"«{x['loi_sach']}», tr. {x['trang']}" in x["narrative"] and x["afflictions"] == []


def test_vi_tri_tren_la_mau(lt):
    """Ngày Nhâm: thiên tài là Bính (lá không có); chính ấn là Tân (không có); tỉ kiếp là Nhâm, Quý: Quý tàng
    trong hai chi Thìn và chi Tý; tài là Đinh tàng trong Ngọ; quan sát là Kỷ, Mậu: Mậu lộ ở can năm, can tháng."""
    r = _theo_ten(lt)
    assert r["Cha"]["positions"] == [] and r["Cha"]["strength"] == "không có trong lá"
    assert r["Mẹ"]["positions"] == []
    assert [(v["pillar"], v["stem"], v["type"]) for v in r["Anh chị em"]["positions"]] == [
        ("year", "Quý", "tang"), ("day", "Quý", "tang"), ("hour", "Quý", "tang")]
    assert [(v["pillar"], v["stem"]) for v in r["Vợ"]["positions"]] == [("month", "Đinh")]
    assert r["Vợ"]["strength"] == "chỉ tàng trong chi"
    assert r["Con"]["so_lo"] == 2 and r["Con"]["strength"] == "lộ trên can"
    assert {(v["pillar"], v["stem"]) for v in r["Con"]["positions"] if v["type"] == "lo"} == {("year", "Mậu"), ("month", "Mậu")}


def test_nu_xet_chong_qua_quan_sat_con_qua_thuc_thuong():
    kq = analyze_luc_than(cast_bat_tu(birth_datetime_local="1988-06-05T23:30", timezone="Asia/Ho_Chi_Minh",
                                      gender="nữ"))
    r = _theo_ten(kq)
    assert list(r) == ["Cha", "Mẹ", "Anh chị em", "Chồng", "Con"]
    assert r["Chồng"]["target_thap_than"] == ["Chính Quan", "Thất Sát"] and r["Chồng"]["trang"] == 464
    assert r["Con"]["target_thap_than"] == ["Thực Thần", "Thương Quan"] and r["Con"]["trang"] == 502


def test_bon_cung_theo_cau_sach_trang_454(lt):
    assert lt["loi_bon_cung"]["trang"] == 454 and "trụ giờ là con cái" in lt["loi_bon_cung"]["cau"]
    # Phần «Nhập môn» của cùng bộ sách xếp cha mẹ ở trụ năm (tr. 149); phần chính xếp ở trụ tháng (tr. 454). Bày cả hai.
    nm = lt["loi_bon_cung_nhap_mon"]
    assert nm["trang"] == 149 and nm["trang_anh_em"] == 152
    assert "cha mẹ" in nm["cung"]["year"] and "cha mẹ" not in nm["cung"]["month"]
    assert "cha mẹ" in next(c for c in lt["pillar_overview"] if c["pillar"] == "month")["represents"]
    assert nm["cau"] in nm["narrative"] and nm["cau_anh_em"] in nm["narrative"] and "tr. 149" in nm["narrative"]
    cung = {p["pillar"]: p["represents"] for p in lt["pillar_overview"]}
    assert cung == {"year": ["tổ tiên"], "month": ["cha mẹ", "anh chị em"], "day": ["mình", "vợ hoặc chồng"],
                    "hour": ["con cái"]}


def test_nhieu_la_khong_co_loi_doan_va_dem_dung():
    from engine.bat_tu.thap_than import thap_than_of

    rd = random.Random(3)
    khac = set()
    for _ in range(150):
        dt = datetime(rd.randint(1935, 2020), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), rd.randint(0, 59))
        g = rd.choice(("nam", "nữ"))
        st = cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender=g)
        kq = analyze_luc_than(st)
        chu = " ".join(r["narrative"] for r in kq["relations"]) + kq["closing"] + kq["paradigm_guard"]
        for tu in CHU_CAM:
            assert tu not in chu, (dt, g, tu)
        p, nc = st["tu_tru"]["pillars"], st["tu_tru"]["pillars"]["day"]["stem"]
        for r in kq["relations"]:
            dem = sum(k != "day" and thap_than_of(nc, p[k]["stem"]) in r["target_thap_than"] for k in p)
            dem += sum(thap_than_of(nc, hs) in r["target_thap_than"] for k in p for hs in p[k]["hidden_stems"])
            assert len(r["positions"]) == dem == r["so_lo"] + r["so_tang"], (dt, r["name"])
        khac.add(tuple(r["strength"] for r in kq["relations"]))
    assert len(khac) > 20


def test_bang_luc_than_co_trang_va_khong_tach_con_trai_con_gai():
    for bang in (luc_than.LUC_THAN_NAM, luc_than.LUC_THAN_NU):
        assert [x[0] for x in bang][:3] == ["Cha", "Mẹ", "Anh chị em"]
        assert all(432 <= x[3] <= 515 and len(x[2]) > 20 for x in bang)
        assert not any("trai" in x[0] or "gái" in x[0] or "lẽ" in x[0] for x in bang)


def test_thieu_tu_tru_thi_bao_loi():
    with pytest.raises(ValueError, match="tu_tru"):
        analyze_luc_than({})
