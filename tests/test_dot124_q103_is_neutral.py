"""Hồi quy Đợt 124: Q103 nhánh cân bằng phải trả is_cat=False, is_neutral=True và không rơi vào canh_bao_cross."""

from __future__ import annotations

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.phu_the.lien_cung import luat_lien_cung

STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def test_q103_balanced_branch_is_neutral_and_not_in_canh_bao() -> None:
    """Quét đủ 518.400 lá số có Phu Thê ở Mão/Dậu và Tử Vi đồng cung:
    kiểm 3 nhánh (180 cát, 3.370 nghiêng dục tình, 3.650 quân bình) đều có is_neutral kiểu bool chuẩn
    và nhánh quân bình không lọt vào canh_bao_cross hay diem_cat_cross."""
    counts = {"cat": 0, "duc_tinh": 0, "neutral": 0}
    for st_i, st in enumerate(STEMS):
        for br_i in range(st_i % 2, 12, 2):
            br = BRANCHES[br_i]
            for m in range(1, 13):
                for h_i, h in enumerate(BRANCHES):
                    menh_i = (2 + (m - 1) - h_i) % 12
                    phu_i = (menh_i - 2) % 12
                    if phu_i not in (3, 9):
                        continue
                    for d in range(1, 31):
                        for g in ("nam", "nữ"):
                            ls = cast_la_so(
                                lunar_month=m,
                                lunar_day=d,
                                hour_branch=h,
                                year_stem=st,
                                year_branch=br,
                                gender=g,
                            )
                            if ls["chinh_tinh"]["Tử Vi"] != phu_i:
                                continue
                            res = luat_lien_cung(ls)
                            q = res["quy_luat_v3"]["103_tu_tham_mao_dau_phu_the"]
                            assert q["detected"] is True
                            assert isinstance(q["is_cat"], bool)
                            assert isinstance(q["is_neutral"], bool)

                            cb = res["cross_bind_phuc_duc"]["canh_bao_cross"]
                            dc = res["cross_bind_phuc_duc"]["diem_cat_cross"]
                            if q["nature"] == "QUÂN BÌNH vật chất + dục tình":
                                counts["neutral"] += 1
                                assert q["is_cat"] is False
                                assert q["is_neutral"] is True
                                assert q["paradigm"] not in cb
                                assert q["paradigm"] not in dc
                            elif q["nature"] == "nghiêng VẬT CHẤT":
                                counts["cat"] += 1
                                assert q["is_cat"] is True
                                assert q["is_neutral"] is False
                                assert q["paradigm"] in dc
                                assert q["paradigm"] not in cb
                            else:
                                counts["duc_tinh"] += 1
                                assert q["is_cat"] is False
                                assert q["is_neutral"] is False
                                assert q["paradigm"] in cb
                                assert q["paradigm"] not in dc

    assert counts == {"cat": 180, "duc_tinh": 3370, "neutral": 3650}
