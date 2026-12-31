"""Hồi quy Đợt 193: `deep_cung._cau_dung_duoc()` truyền `nguon` vào `cau_sach._trai_do_sang()`."""
from __future__ import annotations

from engine.tu_vi import deep_cung


def test_deep_cung_cau_dung_duoc_matches_quote_source_brightness() -> None:
    van = "Tham Lang ở cung Huynh Đệ là nơi lạc hãm, tình cảm anh em cần giữ gìn khéo léo."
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
                "nguon": ["Toàn Thư (dịch từ chữ Hán), quyển 1, trang 15"],
            },
            {
                "sao": "Tham Lang",
                "nguyen_van": van,
                "la_loi_sach": True,
                "chua_chac": False,
                "benh_nang": False,
                "nguon": ["Tân Biên, trang 5"],
            },
        ],
    }
    kept = deep_cung._cau_dung_duoc(cung, {})
    assert len(kept) == 1
    assert kept[0]["nguon"] == ["Toàn Thư (dịch từ chữ Hán), quyển 1, trang 15"]
