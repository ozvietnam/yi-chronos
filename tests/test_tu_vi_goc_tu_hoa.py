"""ADR-0031: phép suy ra bảng Tứ Hóa khớp với bảng an sao đang dùng, và nói đúng chỗ nào là chọn tay. Không cần kho."""
from __future__ import annotations

from engine.tu_vi.an_sao import TU_HOA_TABLE
from scripts.ve_hinh_goc_tu_hoa import CAN, KHONG_HOA, RA, VONG_TU_VI, cac_chuoi_khac, cho_dung, chuoi, khoang, ky_can_am, ky_can_duong, ve


def test_loc_quyen_la_mot_chuoi_lien():
    s = chuoi()
    assert s and len(s) == len(set(s)) == 11 and s[0] == "Liêm Trinh" and s[-1] == "Tử Vi"
    assert not KHONG_HOA & set(s)
    xa = [k for k, d in TU_HOA_TABLE.items() if abs(khoang(d["Lộc"], d["Quyền"], cho_dung())) > 1]
    assert xa == ["Bính"]                       # chín can: cùng cung hay cung kề; một can phải nhảy


def test_ky_khop_bang():
    assert ky_can_duong() == [TU_HOA_TABLE[c]["Kỵ"] for c in CAN[0::2]]
    assert ky_can_am() == [TU_HOA_TABLE[c]["Kỵ"] for c in CAN[1::2]]
    assert not VONG_TU_VI & set(ky_can_am())


def test_sach_noi_chi_co_mot_cach_la_chua_dung():
    """Có chuỗi khác giữ luật của sách tốt hơn bảng thật, nên tài liệu không được viết là bảng đã được chứng minh."""
    k = cac_chuoi_khac()
    that = next(p for p, s in k if s == chuoi())
    assert k[0][0] < that


def test_hinh_trong_kho_dung_voi_ma():
    assert RA.read_text(encoding="utf-8") == ve()
