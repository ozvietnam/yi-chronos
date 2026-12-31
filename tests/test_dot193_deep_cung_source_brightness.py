"""Hồi quy Đợt 193: `deep_cung._cau_dung_duoc()` truyền `nguon` vào `cau_sach._trai_do_sang()`."""
from __future__ import annotations

from engine.tu_vi import bien_tap, deep_cung


def test_deep_cung_cau_dung_duoc_matches_quote_source_brightness() -> None:
    van = "Tham Lang ở cung Huynh Đệ là nơi lạc hãm, tình cảm anh em cần giữ gìn khéo léo."
    tt_src = ["Toàn Thư (dịch từ chữ Hán), quyển 1, trang 15"]
    tb_src = ["Tân Biên, trang 5"]
    cung = {
        "chi": "suu",
        "sao": ["Tham Lang"],
        "cau": [
            {
                "sao": "Tham Lang",
                "nguyen_van": van,
                "la_loi_sach": True,
                "chua_chac": False,
                "benh_nang": False,
                "nguon": tt_src,
            },
            {
                "sao": "Tham Lang",
                "nguyen_van": van,
                "la_loi_sach": True,
                "chua_chac": False,
                "benh_nang": False,
                "nguon": tb_src,
            },
        ],
    }
    kept = deep_cung._cau_dung_duoc(cung, {})
    assert len(kept) == 1
    assert kept[0]["nguon"] == tt_src
    # Xác nhận xuyên suốt sang bien_tap.loc_y() (bước gọi kế tiếp trong _grounded_block)
    la_tham_suu = {"vi_tri": {"tham_lang": 1}, "gioi": "M"}
    assert bien_tap.loc_y(van, la_tham_suu, nguon=tt_src, cung="Huynh Đệ", o=1, sao="Tham Lang") == van
    assert bien_tap.loc_y(van, la_tham_suu, nguon=tb_src, cung="Huynh Đệ", o=1, sao="Tham Lang") == ""
