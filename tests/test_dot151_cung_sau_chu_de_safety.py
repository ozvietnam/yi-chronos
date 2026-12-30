"""Hồi quy Đợt 151:
1. cung_sau.py: bỏ cụm hạ thấp cổ, sửa Tứ Sát -> Lục Sát, gỡ atom wiki / kinh_nghiem_vn, cập nhật docstring.
2. chu_de.py (gom_chu_de & gom_chu_de_sau): lọc co_benh_nang trên mọi cung (không chỉ tat_ach).
3. cross_school._BENH_NANG_RE: siết 3 từ đa nghĩa (liệt, mù, bất toại) để không chặn oan văn lành tính
   mà vẫn chặn đủ bệnh nặng và từ tự hại.
"""
from __future__ import annotations

import pytest

from engine.tu_vi import cross_school
from engine.tu_vi.chu_de import gom_chu_de, gom_chu_de_sau
from engine.tu_vi.cross_school import co_benh_nang
from engine.tu_vi.cung_sau import SAT, doc_no_boc, doc_phuc_duc


def test_cung_sau_clean_slurs_internal_tags_and_luc_sat() -> None:
    assert len(SAT) == 6
    ls = {
        "fn_to_chi": {"phuc_duc": "dan", "no_boc": "ty"},
        "chinh_tinh_per_palace": {"dan": ["that_sat"], "ty": ["tu_vi", "that_sat"]},
        "phu_tinh_per_palace": {"dan": ["kinh_duong"], "ty": ["hoa_tinh"]},
        "vong_sao_per_palace": {},
    }
    pd = doc_phuc_duc(ls)
    nb = doc_no_boc(ls)
    blob = repr((pd, nb))
    for bad in ("nô tỳ", "kỹ nữ", "láo khoét", "trộm cướp", "Tứ Sát", "atom wiki", "kinh_nghiem_vn", "19201", "19202"):
        assert bad not in blob, f"Vẫn còn rò/nhãn sai trong cung_sau: {bad!r}"
    assert "Lục Sát" in blob
    assert "góc nhìn dân gian Việt" in pd["goc_dan_gian_viet"]["nguon"]
    assert "góc nhìn dân gian Việt" in nb["goc_dan_gian_viet"]["nguon"]


def test_benh_nang_regex_precision_no_benign_false_positives() -> None:
    benign = [
        "tính cách quyết liệt trong công việc",
        "cảm xúc mãnh liệt khi theo đuổi lý tưởng",
        "khí chất cương liệt, thẳng thắn",
        "sự nghiệp oanh liệt một thời",
        "cạnh tranh ác liệt trên thương trường",
        "làm quan liệt triều thân",
        "lo sợ thân bại danh liệt",
        "tính cách không hề mù quáng",
        "tránh rơi vào điểm mù nhận thức",
        "nhiều lúc bất toại chí vì thời cuộc",
    ]
    for txt in benign:
        assert not co_benh_nang(txt), f"Chặn oan văn lành tính: {txt!r}"

    severe = [
        "có nguy cơ bại liệt nửa người",
        "bị tê liệt chân tay",
        "mắt kém dẫn tới mù lòa",
        "dễ bị mù mắt về sau",
        "triệu chứng bán thân bất toại",
        "có lúc lòng nặng tới mức chán sống",
        "cảnh báo tự sát hoặc tự hại",
    ]
    for txt in severe:
        assert co_benh_nang(txt), f"Bỏ lọt cụm nặng: {txt!r}"


def test_chu_de_and_chu_de_sau_filter_non_tat_ach_palace(monkeypatch: pytest.MonkeyPatch) -> None:
    la_inp = {
        "fn_to_chi": {"menh": "ty", "quan_loc": "thin", "tai_bach": "than", "thien_di": "ngo"},
        "chinh_tinh_per_palace": {"ty": ["tu_vi"], "thin": ["vu_khuc"]},
        "phu_tinh_per_palace": {},
        "vong_sao_per_palace": {},
        "tu_hoa": [],
    }
    atoms = [
        {"atom_id": 1, "khop_la": "chung", "viet_thuan": "có lúc lòng nặng tới mức chán sống"},
        {"atom_id": 2, "khop_la": "chung", "viet_thuan": "tính tình quyết liệt nhưng điềm đạm, không hề mù quáng"},
    ]
    three_layer = {
        "lop_3_sach_co": {
            "per_palace": {
                "menh": {
                    "stars": ["tu_vi"],
                    "cross_views": {"tu_vi": {"schools": {"test_school": atoms}}},
                }
            },
            "bo_phu_tinh_per_palace": {},
        }
    }
    out = gom_chu_de("su_nghiep", la_inp, three_layer)
    assert out is not None
    texts = [a["text"] for c in out["cung_data"] for a in c["atoms"]]
    assert all("chán sống" not in t for t in texts)
    assert any("quyết liệt" in t for t in texts)

    monkeypatch.setattr(
        cross_school,
        "luan_sao_cung",
        lambda *args, **kwargs: {"schools": {"trung_chau": atoms}},
    )
    out_sau = gom_chu_de_sau("su_nghiep", la_inp, three_layer)
    assert out_sau is not None
    texts_sau = [
        v["text"]
        for blk in out_sau["sao_blocks"]
        for v in blk.get("views", [])
    ]
    assert all("chán sống" not in t for t in texts_sau)
    assert any("quyết liệt" in t for t in texts_sau)
