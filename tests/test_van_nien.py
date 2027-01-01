"""KIỂM 大运取数法 + 流年取数法 — đối chiếu cặp kiểm sách 图解 tr.103."""
from engine.thiet_ban.van_nien import (
    basic_so, _van_dieu_van, year_can_chi, dai_van_thu_so, luu_nien_thu_so,
)


def test_basic_so_khop_4343():
    """基本数 = 月干(千)日干(百)时干(十)年干(个) (大运取数诀): 月甲4·日戊3·时甲4·年癸3 = 4343."""
    assert basic_so("Giáp", "Mậu", "Giáp", "Quý") == 4343


def test_van_dieu_van_cong_thuc():
    """base 4343, 大运 乙卯 (乙=4, 卯=3,8) → 4343+4000+3=8346, +8=8351."""
    assert _van_dieu_van(4343, "Ất", "Mão") == [8346, 8351]


def test_year_can_chi():
    assert year_can_chi(1984) == ("Giáp", "Tý")
    assert year_can_chi(1988) == ("Mậu", "Thìn")


def test_dai_van_from_birth():
    r = dai_van_thu_so("1988-06-05T23:30", "nam")
    assert r["basic_so"] > 0 and len(r["dai_van"]) == 8
    assert all(len(v["dieu_van"]) == 2 for v in r["dai_van"])


def test_luu_nien_from_birth():
    r = luu_nien_thu_so("1988-06-05T23:30", 1, 10)
    assert r["basic_so"] > 0 and len(r["luu_nien"]) == 10
    assert all(1 <= x["dieu_van"][0]["so"] <= 13000 for x in r["luu_nien"])


def test_pack_labels_edition_source():
    from engine.thiet_ban.van_nien import _pack

    def fake_tra(seq):
        if seq == 9466:
            return {"zh": "兄妹四人，我居次。", "vi": None, "nguon": "图解", "do_tin": "anchored"}
        if seq == 1002:
            return {"zh": "寄人廊庙何如自立门户", "vi": "Ở nhờ...", "nguon": "DB-邵乙", "do_tin": "vi-tri-2"}
        if seq == 2540:
            return {"zh": " dị bản", "vi": "...", "nguon": "DB-邵乙", "do_tin": "di-ban"}
        return None

    rows = _pack([9466, 1002, 2540, 99999], fake_tra)
    assert [r["ban_in"] for r in rows] == ["bản đồ giải", "bản chính", "dị bản bổ sung", None]
