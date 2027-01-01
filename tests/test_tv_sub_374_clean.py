# -*- coding: utf-8 -*-
"""Hồi quy [374-TV-SUB-01]: dọn tuvifull-*, 'Nô Bộc', 'người dưới quyền', 'paradigm' trên tuyến con Tử Vi."""
from __future__ import annotations

from fastapi.testclient import TestClient

from engine.tu_vi.cung_sau import doc_no_boc, doc_phuc_duc
from engine.tu_vi.public_sanitize import clean_tu_vi_3layer_text, sanitize_tu_vi_3layer_public


def test_tuvifull_slugs_sanitized_idempotent() -> None:
    samples = [
        ("tuvifull-trung-chau-phai-tu-vi-dau-so-dao-tao-sau-giao-trinh-ha-conve", "Hệ phái cổ truyền"),
        ("tuvifull-tu-vi-dau-so-tuong-te", "Tử Vi Đẩu Số Tường Tế"),
        ("tuvifull-luan-giai-cac-chinh-tinh", "Luận giải các chính tinh"),
        ("tuvifull-tuvidausotoanthu-ban-full-dich", "Tử Vi Đẩu Số Toàn Thư"),
        ("tuvifull-ban-khac-abc", "Tư liệu Tử Vi"),
    ]
    for raw, expected in samples:
        out = clean_tu_vi_3layer_text(raw, is_source_field=True)
        assert "tuvifull-" not in out.lower()
        assert out == expected
        assert clean_tu_vi_3layer_text(out, is_source_field=True) == out

    nested = sanitize_tu_vi_3layer_public(
        {"nguon": "tuvifull-tu-vi-dau-so-tuong-te", "paradigm": "Đọc đồng dạng"}
    )
    assert nested == {"nguon": "Tử Vi Đẩu Số Tường Tế", "goc_nhin": "Đọc đồng dạng"}


def test_cung_sau_uses_cong_su_not_no_boc() -> None:
    ls = {
        "fn_to_chi": {"phuc_duc": "dan", "no_boc": "ty"},
        "chinh_tinh_per_palace": {"ty": ["cu_mon", "that_sat"]},
        "phu_tinh_per_palace": {},
        "vong_sao_per_palace": {},
    }
    blob = repr((doc_phuc_duc(ls), doc_no_boc(ls)))
    for bad in ("Nô Bộc", "người dưới quyền", "người dưới", "tam phương"):
        assert bad not in blob, f"Còn rò {bad!r}"
    assert "Cộng sự" in blob


def test_cung_sau_and_chu_de_doi_tam_http_sanitized() -> None:
    from api.main import app

    client = TestClient(app)
    r1 = client.post("/api/tu-vi/cung-sau", json={"birth": "1988-06-05T10:30", "gender": "nam"})
    assert r1.status_code == 200
    d1 = r1.json()
    assert "goc_nhin" in d1["phuc_duc"] and "paradigm" not in d1["phuc_duc"]
    assert "goc_nhin" in d1["no_boc"] and "paradigm" not in d1["no_boc"]
    assert "Nô Bộc" not in r1.text and "người dưới quyền" not in r1.text

    r2 = client.post(
        "/api/tu-vi/chu-de/doi-tam",
        json={"birth_datetime_local": "1988-06-05T10:30", "gender": "nam", "chu_de": "su_nghiep"},
    )
    assert r2.status_code == 200, r2.text
    assert "tuvifull-" not in r2.text.lower()
    assert "Nô Bộc" not in r2.text
    assert "tam phương tứ chính" not in r2.text.lower()
