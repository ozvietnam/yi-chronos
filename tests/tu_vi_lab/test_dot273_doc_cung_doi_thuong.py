"""Kiểm thử Đợt 273 (decisions/0052): lớp đời thường Tầng 1 của doc_cung.py sạch thuật ngữ nghề, sạch tiên tri & đủ 14 sao + cung mượn."""
from __future__ import annotations

import re

from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa import doc_cung, loi_de
from engine.tu_vi.khop_la import IDX_TO_CHI

_CAM_THUAT_NGU = re.compile(
    r"(kiêu thần|thực thần|dụng thần|tam hợp hóa cục|miếu địa|vượng địa|hãm địa|lạc hãm|"
    r"tứ hóa|tọa thủ|phi hóa|sát tinh|cát tinh|hung tinh|vô chính diệu|hóa khí|đồng cung|"
    r"máy chủ|toàn thư|tân biên|tam mệnh|tăng san)",
    re.I,
)


def test_tat_ca_14_sao_va_cung_trong_deu_co_doi_thuong_sach() -> None:
    assert len(doc_cung._DOI_THUONG_SAO) == 14
    for ma_sao in doc_cung._DOI_THUONG_SAO:
        dt = doc_cung._tao_doi_thuong("menh", "tính cách và lối sống của mình", [ma_sao], False)
        assert set(dt.keys()) == {"van_hanh", "diem_cang", "viec_hom_nay", "khe_tinh_thuc"}
        for k, val in dt.items():
            assert len(val) >= 25, (ma_sao, k, val)
            assert not _CAM_THUAT_NGU.search(val), (ma_sao, k, val)
            assert not paradigm_violations(val), (ma_sao, k, val)

    cap = doc_cung._tao_doi_thuong("quan_loc", "công việc, sự nghiệp", ["tu_vi", "tham_lang"], True)
    assert "mềm dẻo" in cap["van_hanh"] and not _CAM_THUAT_NGU.search(" ".join(cap.values()))
    rong = doc_cung._tao_doi_thuong("dien_trach", "nhà cửa, nơi ăn chốn ở", [], False)
    assert "linh hoạt" in rong["van_hanh"] and not _CAM_THUAT_NGU.search(" ".join(rong.values()))


def test_muoi_hai_cung_gan_doi_thuong_cho_du_12_cung(monkeypatch) -> None:
    monkeypatch.setattr(doc_cung, "luan_sao_cung", lambda *_a, **_kw: {"schools": {}})
    monkeypatch.setattr(loi_de, "_bang", lambda: {})
    fn = dict(
        zip(
            (
                "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
                "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
            ),
            ("ti", "thin", "mao", "dan", "suu", "ty", "hoi", "tuat", "dau", "than", "mui", "ngo"),
        )
    )
    sao = {"ti": ["thien_tuong"], "mao": ["tu_vi", "tham_lang"], "ty": ["thai_duong"]}
    vt = {s: IDX_TO_CHI.index(c) for c, ds in sao.items() for s in ds}
    ra = doc_cung.muoi_hai_cung({}, {"fn_to_chi": fn, "chinh_tinh_per_palace": sao, "gender": "M"}, {"vi_tri": vt})
    assert len(ra) == 12
    for c in ra:
        dt = c["doi_thuong"]
        txt = " ".join(dt.values())
        assert not _CAM_THUAT_NGU.search(txt), (c["cung"], txt)
        assert not paradigm_violations(txt), (c["cung"], txt)
