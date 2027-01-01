"""Kiểm thử Đợt 276 (`decisions/0053`, Vòng 2): Tổng hợp 4 Cặp Trục Đời Thường."""
from __future__ import annotations

import re

import pytest

from engine.hermes_guard import DISCLAIMER, paradigm_violations
from engine.tinh_hoa.cap_truc import (
    _NET_CHU,
    _NET_SAO,
    _VAI_CUNG_THAN,
    tong_hop_cap_truc,
)
from engine.tinh_hoa.hinh_tuong_hien_dai import (
    TRUONG_BAT_BUOC,
    doc_hinh_tuong_hien_dai,
    lay_hinh_tuong_sao,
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
    # Tọa độ ẩn danh phủ đủ 7/7 Mệnh chủ, 7/7 Thân chủ, 6/6 cung Thân và cả năm Kỷ/Tân (Tứ Hóa vào phụ tinh)
    specs = [
        (1, 5, "Tý", "Giáp", "Tý", "nam"),      # Thân == Mệnh
        (5, 10, "Mão", "Canh", "Ngọ", "nam"),
        (8, 19, "Thân", "Quý", "Dậu", "nữ"),
        (11, 22, "Hợi", "Mậu", "Thìn", "nữ"),
        (3, 1, "Dậu", "Ất", "Sửu", "nam"),
        (6, 15, "Tỵ", "Đinh", "Mùi", "nữ"),
        (2, 8, "Sửu", "Kỷ", "Tỵ", "nam"),       # Kỷ: Hóa Kỵ rơi Văn Khúc (phụ tinh)
        (4, 12, "Thìn", "Tân", "Mùi", "nữ"),    # Tân: Hóa Kỵ rơi Văn Xương (phụ tinh)
        (7, 3, "Ngọ", "Nhâm", "Thân", "nam"),
        (9, 18, "Dần", "Bính", "Dần", "nữ"),
        (10, 20, "Mùi", "Đinh", "Hợi", "nam"),
        (12, 25, "Tuất", "Giáp", "Tuất", "nữ"),
        (1, 5, "Dần", "Giáp", "Tý", "nam"),      # Mệnh chủ Tham Lang
        (5, 5, "Tý", "Giáp", "Tý", "nam"),       # Mệnh chủ Phá Quân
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


def test_tong_hop_4_cap_truc_du_khung_phu_het_sao_va_sach_giong_tang_1() -> None:
    charts = _sample_charts()
    portraits = set()
    seen_mc, seen_tc, seen_than = set(), set(), set()

    for ls in charts:
        seen_mc.add(ls["menh_chu"])
        seen_tc.add(ls["than_chu"])
        kq = tong_hop_cap_truc(ls)
        assert kq["status"] == "ok"
        assert kq["disclaimer"] == DISCLAIMER
        assert len(kq["cap_truc"]) == 4
        assert [c["id"] for c in kq["cap_truc"]] == [
            "menh_than_chu",
            "tai_phuc",
            "menh_cong_su",
            "quan_phu_the",
        ]
        portraits.add(kq["chan_dung_thong_nhat"])
        assert not _TU_NGHE_TANG_1.search(kq["chan_dung_thong_nhat"]), kq["chan_dung_thong_nhat"]
        assert not paradigm_violations(kq["chan_dung_thong_nhat"])

        for truc in kq["cap_truc"]:
            if truc["id"] == "menh_than_chu":
                seen_than.add(truc["tang_2"]["cung_2"])
            assert not _TU_NGHE_TANG_1.search(truc["ten_doi_thuong"]), truc["ten_doi_thuong"]
            assert not _TU_NGHE_TANG_1.search(truc["mo_ta_ngan"]), truc["mo_ta_ngan"]
            assert not paradigm_violations(truc["mo_ta_ngan"])
            t1 = truc["tang_1"]
            for field in ("tom_tat", "diem_cang", "mot_viec_hom_nay", "khe_tinh_thuc"):
                txt = t1[field]
                assert isinstance(txt, str) and len(txt) >= 20, (truc["id"], field)
                assert not _TU_NGHE_TANG_1.search(txt), (truc["id"], field, txt)
                assert not paradigm_violations(txt), (truc["id"], field, txt)
            t2 = truc["tang_2"]
            assert t2["cung_1"] and t2["cung_2"] and t2["vi_sao"]

    assert len(portraits) >= 6
    assert len(seen_than) == 6
    assert len(seen_mc) == 7
    assert len(seen_tc) == 7


def test_muon_sao_hoa_ky_phu_tinh_va_than_dong_menh() -> None:
    found_borrowed_ky = False
    found_aux_ky = False
    found_than_menh = False

    for ls in _sample_charts():
        kq = tong_hop_cap_truc(ls)
        for truc in kq["cap_truc"]:
            t2 = truc["tang_2"]
            if "Kỵ" in t2["hoa_muon_1"] or "Kỵ" in t2["hoa_muon_2"]:
                found_borrowed_ky = True
                assert "đi theo sao mượn từ phía đối diện" in t2["vi_sao"]
            if truc["id"] == "menh_than_chu" and t2["cung_2"] == "Mệnh":
                found_than_menh = True
                assert "Mệnh và Thân đồng cung" in t2["vi_sao"]
        if ls["year_stem"] in ("Kỷ", "Tân"):
            if any("Kỵ" in (c["tang_2"]["hoa_1"] + c["tang_2"]["hoa_2"]) for c in kq["cap_truc"]):
                found_aux_ky = True

    assert found_borrowed_ky
    assert found_aux_ky
    assert found_than_menh


def test_tu_hoa_trung_sao_va_dau_vao_sai_kieu_bi_chan() -> None:
    ls = _sample_charts()[1]
    menh_star = next(s for s, p in ls["chinh_tinh"].items() if p == ls["menh_index"])
    dup = {**ls, "tu_hoa": {"Lộc": menh_star, "Kỵ": menh_star}}
    kq = tong_hop_cap_truc(dup)
    vi_sao = kq["cap_truc"][0]["tang_2"]["vi_sao"]
    assert "Hóa Lộc, Hóa Kỵ" in vi_sao

    for bad in (
        None,
        {},
        {**ls, "menh_index": None},
        {**ls, "menh_index": True},
        {**ls, "than_index": "abc"},
        {**ls, "chinh_tinh": ["bad"]},
        {**ls, "tu_hoa": "bad"},
        {**ls, "palaces": [{"name": "Mệnh", "branch_index": 0}]},
        {**ls, "palaces": [{"name": "Mệnh", "branch_index": None}]},
    ):
        with pytest.raises(ValueError):
            tong_hop_cap_truc(bad)  # type: ignore[arg-type]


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


def test_kho_hinh_tuong_hien_dai_decisions_0054_va_embedded_data(tmp_path, monkeypatch) -> None:
    import shutil

    import engine.tu_vi._data_path as dp
    from engine.tinh_hoa import hinh_tuong_hien_dai as ht

    cam_phong_kien = re.compile(
        r"(?<!\w)(?:hàn nho|tể phụ|bách quan|triều củng|thê thiếp|quan phủ|đế tọa|ngôi vua|cung đình|"
        r"sẽ|chắc chắn|nhất định|chết yểu|kiếp trước)(?!\w)",
        re.I,
    )
    kho = doc_hinh_tuong_hien_dai()
    assert len(kho["chinh_tinh"]) == 14
    assert len(kho["phu_tinh_bien_so"]) == 13
    assert set(kho["cap_truc"]) == {"menh_than_chu", "tai_phuc", "menh_cong_su", "quan_phu_the"}
    for nhom, bang in kho.items():
        for ma, muc in bang.items():
            for truong in TRUONG_BAT_BUOC:
                txt = muc[truong]
                assert isinstance(txt, str) and len(txt) >= 18, (nhom, ma, truong)
                assert not cam_phong_kien.search(txt), (nhom, ma, truong, txt)
                assert not paradigm_violations(txt), (nhom, ma, truong, txt)

    # Đảm bảo đầu ra cap_truc gắn thẳng hình tượng hiện đại ở Tầng 1
    ls = _sample_charts()[0]
    kq = tong_hop_cap_truc(ls)
    assert kq["hinh_tuong_chu_dao"] is not None
    assert all(c["tang_1"]["hinh_tuong"] is not None for c in kq["cap_truc"])
    assert lay_hinh_tuong_sao("Hóa Kỵ") is not None

    # Ưu tiên embedded_data/tu_vi/ trước data/tu_vi/ và chống sửa cache
    src = dp.PROJECT_ROOT / "data" / "tu_vi" / ht.TEN_TEP
    emb = tmp_path / "embedded_data" / "tu_vi"
    emb.mkdir(parents=True)
    shutil.copy2(src, emb / ht.TEN_TEP)
    monkeypatch.setattr(dp, "PROJECT_ROOT", tmp_path)
    loaded = ht.doc_hinh_tuong_hien_dai()
    loaded["chinh_tinh"]["Tử Vi"]["tuong_thien_nhien"] = "BI_SUA"
    assert ht.doc_hinh_tuong_hien_dai()["chinh_tinh"]["Tử Vi"]["tuong_thien_nhien"] != "BI_SUA"
