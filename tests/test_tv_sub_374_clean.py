# -*- coding: utf-8 -*-
"""Hồi quy [374-TV-SUB-01]: dọn 12 slug sao_noi_dung, 'Nô Bộc', 'tam phương', 'vô chính diệu', 'paradigm' trên tuyến con Tử Vi."""
from __future__ import annotations

from fastapi.testclient import TestClient

from engine.tu_vi.cung_sau import doc_no_boc, doc_phuc_duc
from engine.tu_vi.public_sanitize import clean_tu_vi_3layer_text, sanitize_tu_vi_3layer_public

_ALL_SLUGS = (
    ("tuvifull-trung-chau-phai-tu-vi-dau-so-dao-tao-sau-giao-trinh-ha-conve", "Hệ phái cổ truyền"),
    ("tuvifull-tu-vi-dau-so-tuong-te", "Tử Vi Đẩu Số Tường Tế"),
    ("tuvifull-luan-giai-cac-chinh-tinh", "Luận giải các chính tinh"),
    ("tuvifull-tuvidausotoanthu-ban-full-dich", "Tử Vi Đẩu Số Toàn Thư"),
    ("tuvifull-cach-xem-van-han-hang-nam-tu-vi-ly-so", "Tư liệu Tử Vi"),
    ("tuvifull-foo_bar", "Tư liệu Tử Vi"),
    ("trung-chau-tu-vi-dau-so-2", "Hệ phái cổ truyền"),
    ("tu-vi-ham-so", "Hệ quy chiếu cổ truyền"),
    ("tu-vi-dau-so-toan-thu-vu-tai-luc", "Tử Vi Đẩu Số Toàn Thư (bản cổ)"),
    ("tu-vi-nghiem-ly-toan-thu-thien-luong", "Hệ phái đối chiếu cổ truyền"),
    ("tuvi-toan-thu-lht-zh", "Tử Vi Đẩu Số Toàn Thư (bản Hán)"),
    ("can-chi-thong-luan", "Can Chi Thống Luận"),
    ("ly-thuyet-tuong-so-hoang-tuan", "Tư liệu tướng số cổ truyền"),
)
_RAW_SLUG_TOKENS = tuple(s for s, _ in _ALL_SLUGS) + ("tuvifull-",)


def test_all_book_slugs_sanitized_idempotent() -> None:
    for raw, expected in _ALL_SLUGS:
        out = clean_tu_vi_3layer_text(raw, is_source_field=True)
        assert out == expected, (raw, out, expected)
        assert clean_tu_vi_3layer_text(out, is_source_field=True) == out

    assert clean_tu_vi_3layer_text("cổ pháp Trung Châu đọc chòm") == "cổ pháp truyền thống đọc chòm"
    assert clean_tu_vi_3layer_text("prefix_tuvifull-abc") == "prefix_tuvifull-abc"

    nested = sanitize_tu_vi_3layer_public(
        {"nguon": "trung-chau-tu-vi-dau-so-2", "paradigm": "Đọc đồng dạng"}
    )
    assert nested == {"nguon": "Hệ phái cổ truyền", "goc_nhin": "Đọc đồng dạng"}


def test_cung_sau_uses_plain_vi_all_branches() -> None:
    for chart in (
        {
            "fn_to_chi": {"phuc_duc": "dan", "no_boc": "ty"},
            "chinh_tinh_per_palace": {"ty": ["cu_mon", "that_sat"]},
            "phu_tinh_per_palace": {},
            "vong_sao_per_palace": {},
        },
        {
            "fn_to_chi": {"phuc_duc": "dan", "no_boc": "ty"},
            "chinh_tinh_per_palace": {},
            "phu_tinh_per_palace": {"dan": ["kinh_duong"], "ty": ["da_la"]},
            "vong_sao_per_palace": {},
        },
    ):
        blob = repr((doc_phuc_duc(chart), doc_no_boc(chart)))
        for bad in ("Nô Bộc", "người dưới quyền", "người dưới", "tam phương", "vô chính diệu", "sát tinh"):
            assert bad not in blob, f"Còn rò {bad!r} trong {blob}"
        assert "Cộng sự" in blob


def test_sub_routes_http_sanitized() -> None:
    from api.main import app

    client = TestClient(app)
    r1 = client.post("/api/tu-vi/cung-sau", json={"birth": "1990-01-15T00:30", "gender": "nữ"})
    assert r1.status_code == 200
    d1 = r1.json()
    assert "goc_nhin" in d1["phuc_duc"] and "paradigm" not in d1["phuc_duc"]
    assert "goc_nhin" in d1["no_boc"] and "paradigm" not in d1["no_boc"]
    for bad in ("Nô Bộc", "người dưới quyền", "vô chính diệu", "sát tinh", "tam phương"):
        assert bad not in r1.text, bad

    r2 = client.post(
        "/api/tu-vi/chu-de/doi-tam",
        json={"birth_datetime_local": "1995-12-01T22:00", "gender": "nữ", "chu_de": "gia_dao"},
    )
    assert r2.status_code == 200, r2.text
    for bad in _RAW_SLUG_TOKENS + ("Nô Bộc", "tam phương", "Hệ phái cổ truyền-2", "cổ pháp Hệ phái cổ truyền"):
        assert bad.lower() not in r2.text.lower(), bad

    r3 = client.post("/api/tu-vi/luan-con", json={"birth_con": "2020-05-01T08:00", "gender_con": "nam"})
    assert r3.status_code == 200, r3.text
    d3 = r3.json()
    assert "goc_nhin" in d3 and "paradigm" not in d3

    r4 = client.post(
        "/api/tu-vi/gia-dao",
        json={"birth1": "1988-06-05T10:30", "gender1": "nam", "birth2": "1990-01-15T00:30", "gender2": "nữ"},
    )
    assert r4.status_code == 200, r4.text
    d4 = r4.json()
    assert "goc_nhin" in d4 and "paradigm" not in d4
