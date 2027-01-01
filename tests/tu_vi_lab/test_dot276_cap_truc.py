"""Kiểm thử Đợt 276 (`decisions/0053`, Vòng 2): Tổng hợp 4 Cặp Trục Đời Thường."""
from __future__ import annotations

import re

from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa.cap_truc import (
    _NET_CHU,
    _NET_SAO,
    _VAI_CUNG_THAN,
    tong_hop_cap_truc,
)
from engine.tu_vi.an_sao import cast_la_so

# Danh sách từ nghề Hán–Việt tuyệt đối cấm lọt ra Tầng 1 đời thường
_TU_NGHE_TANG_1 = re.compile(
    r"(?<!\w)(?:miếu|vượng|hãm|vô chính diệu|tam hợp|xung chiếu|tứ hóa|hóa kỵ|hóa lộc|hóa quyền|hóa khoa|"
    r"mệnh chủ|thân chủ|thân cư|cung mệnh|cung tài|cung phúc|cung quan|cung nô|cung phu thê|"
    r"sát tinh|cát tinh|hung tinh|chắc chắn|nhất định|sẽ|chết yểu|kiếp trước)(?!\w)",
    re.I,
)


def _sample_charts() -> list[dict]:
    # Tọa độ ẩn danh hoàn toàn (không dùng hồ sơ cá nhân thật)
    specs = [
        (1, 5, "Tý", "Giáp", "Tý", "nam"),
        (5, 10, "Mão", "Canh", "Ngọ", "nam"),
        (8, 19, "Thân", "Quý", "Dậu", "nữ"),
        (11, 22, "Hợi", "Mậu", "Thìn", "nữ"),
        (3, 1, "Dậu", "Ất", "Sửu", "nam"),
        (6, 15, "Tỵ", "Đinh", "Mùi", "nữ"),
    ]
    return [
        cast_la_so(
            lunar_month=m,
            lunar_day=d,
            hour_branch=h,
            year_stem=ys,
            year_branch=yb,
            gender=g,
        )
        for m, d, h, ys, yb, g in specs
    ]


def test_tong_hop_4_cap_truc_du_khung_va_sach_giong_tang_1() -> None:
    for ls in _sample_charts():
        kq = tong_hop_cap_truc(ls)
        assert kq["status"] == "ok"
        assert len(kq["cap_truc"]) == 4
        assert [c["id"] for c in kq["cap_truc"]] == [
            "menh_than_chu",
            "tai_phuc",
            "menh_cong_su",
            "quan_phu_the",
        ]
        # Chân dung thống nhất sạch giọng
        assert not _TU_NGHE_TANG_1.search(kq["chan_dung_thong_nhat"]), kq["chan_dung_thong_nhat"]
        assert not paradigm_violations(kq["chan_dung_thong_nhat"])
        # Từng cặp trục sạch từ nghề ở Tầng 1 và đủ dữ liệu đối chiếu ở Tầng 2
        for truc in kq["cap_truc"]:
            assert not _TU_NGHE_TANG_1.search(truc["ten_doi_thuong"]), truc["ten_doi_thuong"]
            t1 = truc["tang_1"]
            for field in ("tom_tat", "diem_cang", "mot_viec_hom_nay", "khe_tinh_thuc"):
                txt = t1[field]
                assert isinstance(txt, str) and len(txt) >= 20, (truc["id"], field)
                assert not _TU_NGHE_TANG_1.search(txt), (truc["id"], field, txt)
                assert not paradigm_violations(txt), (truc["id"], field, txt)
            t2 = truc["tang_2"]
            assert t2["cung_1"] and t2["cung_2"] and t2["vi_sao"]


def test_muon_sao_va_hoa_ky_duoc_ghi_nhan_o_tang_2() -> None:
    found_borrowed = False
    found_ky = False
    for ls in _sample_charts():
        kq = tong_hop_cap_truc(ls)
        for truc in kq["cap_truc"]:
            t2 = truc["tang_2"]
            if t2["muon_sao_1"] or t2["muon_sao_2"]:
                found_borrowed = True
                assert "mượn từ phía đối diện" in t2["vi_sao"]
                assert "mượn từ phía đối diện" not in truc["tang_1"]["tom_tat"]
            if "Kỵ" in t2["hoa_1"] or "Kỵ" in t2["hoa_2"]:
                found_ky = True
                assert "Hóa Kỵ" in t2["vi_sao"]
                assert "Hóa Kỵ" not in truc["tang_1"]["diem_cang"]
    assert found_borrowed and found_ky


def test_toan_bo_bang_chu_doi_thuong_sach_tu_cam() -> None:
    assert len(_NET_SAO) == 14
    assert len(_NET_CHU) == 14
    for ten, muc in _NET_SAO.items():
        for k, v in muc.items():
            assert not _TU_NGHE_TANG_1.search(v), (ten, k, v)
            assert not paradigm_violations(v), (ten, k, v)
    for ten, v in _NET_CHU.items():
        assert not _TU_NGHE_TANG_1.search(v), (ten, v)
        assert not paradigm_violations(v), (ten, v)
    for ten, v in _VAI_CUNG_THAN.items():
        assert not _TU_NGHE_TANG_1.search(v), (ten, v)
        assert not paradigm_violations(v), (ten, v)
