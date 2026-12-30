"""Hồi quy Đợt 151: làm sạch P1 tại cung_sau.py và mở rộng lọc co_benh_nang cho mọi cung trong chu_de.py."""
from __future__ import annotations

from pathlib import Path

from engine.tu_vi.chu_de import gom_chu_de
from engine.tu_vi.cung_sau import SAT, doc_no_boc, doc_phuc_duc

ROOT = Path(__file__).resolve().parents[1]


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


def test_chu_de_filters_co_benh_nang_on_non_tat_ach_palace() -> None:
    la_inp = {
        "fn_to_chi": {"menh": "ty", "quan_loc": "thin", "tai_bach": "than", "thien_di": "ngo"},
        "chinh_tinh_per_palace": {"ty": ["tu_vi"], "thin": ["vu_khuc"]},
        "phu_tinh_per_palace": {},
        "vong_sao_per_palace": {},
        "tu_hoa": [],
    }
    three_layer = {
        "lop_3_sach_co": {
            "per_palace": {
                "menh": {
                    "stars": ["tu_vi"],
                    "cross_views": {
                        "tu_vi": {
                            "schools": {
                                "test_school": [
                                    {"atom_id": 1, "khop_la": "chung", "viet_thuan": "có lúc lòng nặng tới mức chán sống"},
                                    {"atom_id": 2, "khop_la": "chung", "viet_thuan": "tính tình điềm đạm, thích làm việc có kế hoạch"},
                                ]
                            }
                        }
                    },
                }
            },
            "bo_phu_tinh_per_palace": {},
        }
    }
    out = gom_chu_de("su_nghiep", la_inp, three_layer)
    assert out is not None
    texts = [a["text"] for c in out["cung_data"] for a in c["atoms"]]
    assert all("chán sống" not in t for t in texts)
    assert any("điềm đạm" in t for t in texts)
