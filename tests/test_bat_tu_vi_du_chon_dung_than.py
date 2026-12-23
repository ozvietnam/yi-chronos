"""Bốn mươi lá sách tự luận (Thiệu Vĩ Hoa, tr. 397–431) làm mốc ngoài mã cho vượng nhược và dụng thần.

Máy của trang theo phép tính điểm và bảng chọn dụng thần; ở 40 lá này sách luận bằng lời. Hai lối của cùng một
cuốn sách không gặp nhau ở mọi lá, nên bài kiểm KHÔNG đòi trùng hết. Nó giữ ba điều:
  1. con số trang in ra cho khách (`KET_QUA`, `LOI_DOI_CHIEU`) đúng bằng số đo chạy lại;
  2. lá nào máy lệch với sách ở chỗ sách nói rõ thì trang phải bày cách đọc thứ hai hoặc lời dè dặt, trừ các lá
     kê đích danh bên dưới;
  3. sửa máy mà làm số trùng đổi (tốt lên hay xấu đi) thì bài kiểm đỏ, để người sửa phải nhìn lại bảng.

Các câu sách dẫn trong lời trang được so với chữ của trang sách bằng `scripts/doi_chieu_vi_du_dung_than.py`
(máy CI không có bản chữ của sách).
"""
from __future__ import annotations

import pytest

from engine.bat_tu import do_vuong, vi_du_dung_than as VD
from scripts.doi_chieu_vi_du_dung_than import lap_la

HANH = {"mộc", "hỏa", "thổ", "kim", "thủy"}


@pytest.fixture(scope="module")
def kq():
    return VD.doi_chieu(lap_la)


def test_bang_40_vi_du_du_va_dung_khuon():
    assert [x[0] for x in VD.VI_DU] == list(range(1, 41))
    for so, trang, gioi, bon_tru, sach_goi, dung, ky, _ghi in VD.VI_DU:
        assert 397 <= trang <= 430 and gioi in ("nam", "nữ"), so
        assert len(bon_tru.split("|")) == 4 and all(len(t.split()) == 2 for t in bon_tru.split("|")), so
        assert sach_goi in ("vuong", "nhuoc", "tong", None), so
        assert dung and set(dung) <= HANH and set(ky) <= HANH and not set(dung) & set(ky), so
    assert len({x[3] for x in VD.VI_DU}) == 40, "bốn mươi lá khác nhau"


def test_so_trang_in_ra_dung_bang_so_do(kq):
    """Trang in các con số này cho khách: chạy lại 40 lá phải ra đúng từng số."""
    assert kq["tong"] == VD.KET_QUA


def test_loi_doi_chieu_chi_dung_so_trong_bang():
    k, loi = VD.KET_QUA, VD.LOI_DOI_CHIEU
    g, t = k["vuong_nhuoc_theo_vung"]["giua"], k["vuong_nhuoc_theo_vung"]["tren"]
    for doan in (f"40 lá", f"trong {k['so_la_sach_noi_ro_vuong_nhuoc']} lá", f"máy trùng {k['trung_vuong_nhuoc']} lá",
                 f"({g['so_la']} lá, trùng {g['trung']})", f"trùng cả {t['so_la']} lá",
                 f"ở {k['trung_dung']} trên {k['so_la']} lá", f"có mặt ở {k['trung_ca_hai_cach_doc']} lá",
                 f"Còn {k['nguoc_ca_hai_cach_doc']} lá"):
        assert doan in loi, doan
    assert t["trung"] == t["so_la"], "lời nói «trùng cả» thì số phải trùng cả"
    trang_nguoc = [x[1] for x in VD.VI_DU if x[0] in k["la_nguoc_ca_hai_cach_doc"]]
    assert all(f"{tr}" in loi for tr in trang_nguoc), trang_nguoc
    # Lời báo «khoảng giữa» của từng lá cũng dẫn đúng số của bảng.
    assert f"mười lá" in do_vuong.LOI_KHOANG_GIUA and g["so_la"] == 10
    assert "bốn lá sách gọi là vượng, sáu lá sách gọi là nhược" in do_vuong.LOI_KHOANG_GIUA
    assert (g["sach_goi_vuong"], g["sach_goi_nhuoc"]) == (4, 6)


def test_la_may_lech_voi_sach_thi_trang_phai_noi(kq):
    """Chỗ sách nói rõ vượng hay nhược mà máy nói khác: trang phải bày cách đọc thứ hai hoặc lời dè dặt."""
    # Ví dụ 9 (tr. 404): phe mình 28,9% mà sách gọi là «cường vượng». Không thuộc loại nào trang báo trước;
    # ghi đích danh ở đây và trong báo cáo.
    KHONG_BAO_TRUOC = {9}
    for x in kq["tung_la"]:
        if x["trung_vuong_nhuoc"] is False and x["so"] not in KHONG_BAO_TRUOC:
            st = lap_la(x["bon_tru"], next(v[2] for v in VD.VI_DU if v[0] == x["so"]))
            dg = st["ngu_hanh"]["day_master_assessment"]
            assert st["dung_than"]["cach_doc_thu_hai"] or dg["loi_doi_hanh"], (x["so"], x["bon_tru"])


def test_tu_55_phan_tram_tro_len_may_va_sach_cung_goi_vuong(kq):
    """Mốc 55% của «khoảng giữa» là mốc máy đặt; chỗ dựa của nó là điều này."""
    tren = [x for x in kq["tung_la"] if x["vung"] == "tren" and x["sach_goi"]]
    assert len(tren) >= 9 and all(x["sach_goi"] == "vuong" == x["may_goi"] for x in tren)
    assert do_vuong.MOC_KHOANG_GIUA == 55.0


def test_cach_doc_thu_hai_dung_cho_va_khac_cach_thu_nhat(kq):
    co = [x for x in kq["tung_la"] if x["co_cach_doc_thu_hai"]]
    assert {x["vung"] for x in co} <= {"giua", "duoi", "dac_biet", "doi_hanh"}
    assert all(x["co_cach_doc_thu_hai"] for x in kq["tung_la"] if x["vung"] in ("giua", "dac_biet"))
    # Lá vượng rõ (từ 55%) và lá nhược rõ không bị gắn cách đọc thứ hai.
    st = lap_la("Mậu Tuất|Tân Dậu|Tân Mão|Kỷ Sửu", "nam")           # ví dụ 12, phe mình 92,9%
    assert st["dung_than"]["cach_doc_thu_hai"] is None
    assert st["ngu_hanh"]["day_master_assessment"]["loi_doc_hai"] is None
    # Ví dụ 33 (tr. 424): sách «nhật chủ rất yếu … lấy chính ấn … làm dụng thần, mộc là hỉ thần, kim là kị thần».
    st = lap_la("Kỷ Mùi|Quý Dậu|Mậu Dần|Canh Thân", "nam")
    hai = st["dung_than"]["cach_doc_thu_hai"]
    assert hai["coi_nhat_chu_la"] == "nhược" and "tr. 397–431" in hai["vi_sao"]
    assert "hỏa" in (hai["dung_than_element"], hai["hy_than_element"]), "hành sách chọn phải có trong cách đọc thứ hai"
    assert hai["ky_than_element"] != "hỏa"
    # Ví dụ 22 (tr. 415): sách không coi là cách nhuận hạ; địa chi chỉ có một chi thủy.
    st = lap_la("Nhâm Dần|Nhâm Tý|Đinh Dậu|Tân Sửu", "nữ")
    assert st.get("extreme_pattern") is None
    assert "tr. 415" in st["ngu_hanh"]["day_master_assessment"]["loi_doi_hanh"]
