"""Kiểm thử Định Lý Gốc Trung Đạo (128 quy luật: 24 Tử Vi + 104 liên môn) theo Khuôn 5 Tầng + promotion trung thực `chua_ro` trong `goc_khi.json`."""
from __future__ import annotations

import re

from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa.dinh_ly_goc import KHUON_5_TANG, doc_dinh_ly_goc, lay_theo_id
from engine.tinh_hoa.goc_khi import bang, vi_sao

_CAM_PHAN_DOAN = re.compile(r"(?<!\w)(?:sẽ|chắc chắn|nhất định|chết yểu|tự sát|kiếp trước)(?!\w)", re.I)


def test_lo_6_dinh_ly_goc_du_khuon_5_tang_va_sach_giong() -> None:
    ds = doc_dinh_ly_goc()
    assert len(ds) >= 128
    ids = {d["id"] for d in ds}
    assert {
        "khoi_viet_ky",
        "loc_kinh_da",
        "tu_hoa_tong_khong",
        "tuan_triet",
        "tu_phu_sat_pha",
        "thuy_hoa_ky_te",
        "xuong_khuc",
        "ta_huu",
        "am_duong",
        "tam_hop",
        "vo_chinh_dieu",
        "dai_van_10_nam",
        "hoa_linh",
        "khong_kiep",
        "luu_nien_tieu_han",
        "thien_ma",
        "phu_mau_dien_trach",
        "dong_am_tu_thien",
        "dao_hong_duyen_canh",
        "co_nguyet_dong_luong",
        "cu_nhat_ngon_tu",
        "tham_liem_kiem_soat",
        "phuc_duc_quan_loc",
        "giai_than_thao_nut",
        "bat_tu_dieu_hau",
        "bat_tu_dung_than",
        "chu_dich_thoi_vi",
        "chu_dich_am_duong_bien",
        "mai_hoa_the_dung",
        "mai_hoa_dong_tinh",
        "luc_hao_quan_he_nguon",
        "luc_hao_tinh_dong_bien",
        "dong_y_han_nhiet",
        "dong_y_thu_sinh_tam",
        "phong_thuy_tang_phong_tu_khi",
        "nhan_tuong_hinh_khi_than_tam",
        "hoang_cuc_nguyen_hoi_van_the",
        "thiet_ban_luong_chinh_goc",
        "ky_mon_mon_cua_sang",
        "ha_lac_tien_hau_thien",
        "than_so_chi_so_doi_thuong",
        "lien_mon_hoi_tu_da_chieu",
        "phong_thuy_dong_tinh_phan_vung",
        "nhan_tuong_thanh_am_nhi_thinh",
        "hoang_cuc_thai_qua_phan_chieu",
        "thiet_ban_nhat_su_da_chieu",
        "ky_mon_chu_khach_thoi_co",
        "ha_lac_so_bien_gioi_han",
        "than_so_chu_ky_chin_nam",
        "lien_mon_doi_chieu_thuc_te",
        "bat_tu_thap_than_can_bang",
        "chu_dich_khai_ket_co_han",
        "mai_hoa_ngoai_ung_quan_sat",
        "luc_hao_khong_vong_doi_ky",
        "dong_y_tinh_chi_khien_khi",
        "phong_thuy_anh_sang_thong_khi",
        "nhan_tuong_anh_mat_tap_trung",
        "hoang_cuc_binh_do_chuyen_pha",
        "thiet_ban_doi_chieu_goc_nien",
        "ky_mon_chuan_bi_hau_can",
        "ha_lac_vi_tri_dong_vai",
        "than_so_can_bang_ba_truc",
        "lien_mon_khong_gian_phuc_hoi",
    }.issubset(ids)
    for d in ds:
        assert d["ten"] and len(d["tom_tat_doi_thuong"]) >= 25
        for truong_ht in ("tuong_thien_nhien", "tuong_hien_dai_thuan", "tuong_hien_dai_qua_tai"):
            assert isinstance(d.get(truong_ht), str) and len(d[truong_ht].strip()) >= 18, (d["id"], truong_ht)
        for extra in ("ten", "tom_tat_doi_thuong", "tuong_thien_nhien", "tuong_hien_dai_thuan", "tuong_hien_dai_qua_tai"):
            if d.get(extra):
                assert not _CAM_PHAN_DOAN.search(d[extra]), (d["id"], extra, d[extra])
                assert not paradigm_violations(d[extra]), (d["id"], extra, d[extra])
        for tang in KHUON_5_TANG:
            txt = d[tang]
            assert isinstance(txt, str) and len(txt) >= 30, (d["id"], tang)
            assert not _CAM_PHAN_DOAN.search(txt), (d["id"], tang, txt)
            assert not paradigm_violations(txt), (d["id"], tang, txt)
        assert not paradigm_violations(d["tom_tat_doi_thuong"]), d["id"]
    import collections

    cnt = collections.Counter(d.get("mon") or "Tử Vi" for d in ds)
    assert len(cnt) == 14 and min(cnt.values()) >= 8, cnt
    assert cnt["Tử Vi"] == 24
    assert lay_theo_id("tu_hoa_tong_khong") is not None
    assert lay_theo_id("khong_ton_tai") is None


def test_goc_khi_chua_ro_da_giam_va_dan_suy_hoat_dong() -> None:
    import json
    from pathlib import Path

    goc = json.loads((Path(__file__).resolve().parents[2] / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    chua_ro = [x for x in goc["khong_dan"]["so"] if x["vi"] == "chua_ro"]
    assert len(chua_ro) <= 18, len(chua_ro)
    assert len(goc["khong_dan"]["so"]) <= 80, len(goc["khong_dan"]["so"])

    # Kiểm tra các lối dẫn mới trả đúng bậc 'suy' (không bịa trích sách) và đúng điều kiện vòng sao
    assert vi_sao("Thái Âm", "menh", "thích sự ổn định")["bac"] == "suy"
    assert vi_sao("Thiên Phủ", "no_boc", "có bạn, có người làm giúp sức")["bac"] == "suy"
    assert vi_sao("Văn Xương", "thien_di", "ra ngoài có người giúp")["bac"] == "suy"
    assert vi_sao("Tử Vi", "dien_trach", "có nhà đất, được thừa hưởng hoặc tự mua", {"vi_tri": {"tu_vi": 2, "thien_phu": 2}}, 2)["bac"] == "suy"
    assert vi_sao("Tử Vi", "dien_trach", "có nhà đất, được thừa hưởng hoặc tự mua", {"vi_tri": {"tu_vi": 2}}, 2) is None
    assert vi_sao("Tử Vi", "phu_the", "lứa đôi bền lâu", {"vi_tri": {"tu_vi": 2, "thien_phu": 2}}, 2)["bac"] == "suy"
    assert vi_sao("Tử Vi", "phu_the", "lứa đôi bền lâu", {"vi_tri": {"tu_vi": 2}}, 2) is None
    assert vi_sao("Vũ Khúc", "phuc_duc", "hay lo, khó yên lòng", {"vi_tri": {"vu_khuc": 9, "that_sat": 9}}, 9)["bac"] == "suy"
    assert vi_sao("Vũ Khúc", "phuc_duc", "hay lo, khó yên lòng", {"vi_tri": {"vu_khuc": 11, "pha_quan": 11}}, 11)["bac"] == "suy"
    assert vi_sao("Vũ Khúc", "phuc_duc", "hay lo, khó yên lòng", {"vi_tri": {"vu_khuc": 0, "thien_phu": 0}}, 0) is None
    assert vi_sao("Thiên Đồng", "phu_the", "lứa đôi bền lâu", {"vi_tri": {"thien_dong": 8, "cu_mon": 6}}, 8)["bac"] == "suy"
    assert vi_sao("Thiên Đồng", "phu_the", "lứa đôi bền lâu", {"vi_tri": {"thien_dong": 1, "cu_mon": 1}}, 1) is None
    assert "tu_vi" in bang()


def test_dinh_ly_goc_uu_tien_embedded_data_va_chong_mutate_cache(tmp_path, monkeypatch) -> None:
    import shutil

    import engine.tu_vi._data_path as dp
    from engine.tinh_hoa import dinh_ly_goc as dlg

    src = dp.PROJECT_ROOT / "data" / "tu_vi" / dlg.TEN_TEP
    emb = tmp_path / "embedded_data" / "tu_vi"
    emb.mkdir(parents=True)
    shutil.copy2(src, emb / dlg.TEN_TEP)
    monkeypatch.setattr(dp, "PROJECT_ROOT", tmp_path)

    ds = dlg.doc_dinh_ly_goc()
    assert len(ds) >= 128
    ds[0]["ten"] = "BI_SUA"
    assert dlg.doc_dinh_ly_goc()[0]["ten"] != "BI_SUA"
