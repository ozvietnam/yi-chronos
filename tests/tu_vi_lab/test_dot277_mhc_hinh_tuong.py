"""Kiểm thử Đợt 277 (`decisions/0054`): gắn trường song song `hinh_tuong` hiện đại 2027 vào `muoi_hai_cung()` mà giữ nguyên khuôn `doi_thuong`."""
from __future__ import annotations

from engine.tinh_hoa import doc_cung, loi_de
from engine.tinh_hoa.hinh_tuong_hien_dai import TRUONG_BAT_BUOC
from engine.tu_vi.khop_la import IDX_TO_CHI


def test_muoi_hai_cung_gan_hinh_tuong_doc_lap_voi_doi_thuong(monkeypatch) -> None:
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
    by_cung = {c["cung"]: c for c in ra}
    # Cung có sao chính (muon_sao=False) và cung mượn sao thật (muon_sao=True) đều có đủ 4 trường hinh_tuong
    for k in ("menh", "phu_the", "tat_ach"):
        assert by_cung[k]["muon_sao"] is False, k
        ht = by_cung[k]["hinh_tuong"]
        assert isinstance(ht, dict), k
        for f in TRUONG_BAT_BUOC:
            assert ht.get(f), (k, f)
    for k in ("phu_mau", "quan_loc", "thien_di"):
        assert by_cung[k]["muon_sao"] is True, k
        ht = by_cung[k]["hinh_tuong"]
        assert isinstance(ht, dict), k
        for f in TRUONG_BAT_BUOC:
            assert ht.get(f), (k, f)
    # Cung trống không có sao đối diện thì hinh_tuong là None (không bịa)
    assert by_cung["huynh_de"]["hinh_tuong"] is None
    # doi_thuong vẫn giữ đúng 4 khóa thuần chuỗi
    assert set(by_cung["menh"]["doi_thuong"].keys()) == {"van_hanh", "diem_cang", "viec_hom_nay", "khe_tinh_thuc"}
