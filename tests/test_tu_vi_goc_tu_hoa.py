"""ADR-0032: phép suy ra bảng Tứ Hóa khớp với bảng an sao đang dùng, và nói đúng chỗ nào là chọn tay. Không cần kho."""
from __future__ import annotations

from engine.tu_vi.an_sao import TU_HOA_TABLE
from scripts import kiem_goc_hoa_khoa as K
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


def test_hoa_khoa_can_bang_dung_lai_duoc_so_cua_sach():
    """Ba con số "bình phương hòa" ở trang tệp 37 tới 39 của «Tử Vi Hoàn Toàn Khoa Học» tập 2: 0,054, 0,0634 và 0,141."""
    for b, sach in ((TU_HOA_TABLE, 0.054), (K.cach_canh("Thiên Đồng", "Thái Âm"), 0.0634), (K.cach_canh("Thiên Phủ", "Thiên Tướng"), 0.141)):
        assert abs(K.lech(K.ty_le(b, (2,))) - sach) < 0.004


def test_hoa_khoa_can_bang_khong_giai_thich_duoc_can_nao():
    """Phép ấy cộng cả mười can, nên tráo Khoa giữa các can thì con số y nguyên: nó không thể là lý do can Giáp lấy Vũ Khúc."""
    khoa = [TU_HOA_TABLE[c]["Khoa"] for c in CAN]
    trao = {c: {**TU_HOA_TABLE[c], "Khoa": s} for c, s in zip(CAN, reversed(khoa))}
    assert K.ty_le(trao, range(12)) == K.ty_le(TU_HOA_TABLE, range(12)) and trao != TU_HOA_TABLE


def test_hoa_khoa_chi_vao_sao_mang_chu_lanh():
    tung = K.sao_tung_hoa()
    assert tung == set(K.CHINH) - set(K.CHU_DU) - set(K.KHONG_HOA) | set(K.VAN_PHO)       # đủ mười hai sao, không thừa sao nào
    assert set(K.CHU_DU) <= K.sao_tung_hoa("Lộc") and not set(K.VAN_PHO) & (K.sao_tung_hoa("Lộc") | K.sao_tung_hoa("Quyền"))
    assert K.RA.read_text(encoding="utf-8") == K.ve()
