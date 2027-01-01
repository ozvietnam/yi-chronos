# -*- coding: utf-8 -*-
"""Kiểm thử API mục lục chương của 214 bộ sách cổ Nhân Tướng (107 Đông · 107 Tây · trọn 20/20 Luận Ngữ · 7/7 Nội Thiên Trang Tử)."""
from __future__ import annotations

from pathlib import Path
import re

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.nhan_tuong_routes import _CURATED_214_BOOKS, router

_ROOT = Path(__file__).resolve().parents[1]
_app = FastAPI()
_app.include_router(router)
_client = TestClient(_app)

_FORBIDDEN_UI_RE = re.compile(
    r"t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|ADR-|card-nt-|PUBLIC-DOMAIN|Cheirognomy|Cheiromancy|FACS",
    re.IGNORECASE,
)
_SLUR_RE = re.compile(
    r"\b(negro|kafir|kaffir|hindoo|savage|primitive|lunatic|idiot|hottentot)\b",
    re.IGNORECASE,
)


def test_muc_luc_214_sach_khop_dockerignore_va_sach_thuat_ngu():
    dockerignore = (_ROOT / ".dockerignore").read_text(encoding="utf-8")
    assert len(_CURATED_214_BOOKS) == 214
    assert sum(1 for _, trad, _ in _CURATED_214_BOOKS if trad == "dong") == 107
    assert sum(1 for _, trad, _ in _CURATED_214_BOOKS if trad == "tay") == 107
    assert "nhan-tuong-*/index_12_tang.json" not in dockerignore
    for bid, _, _ in _CURATED_214_BOOKS:
        assert f"!data/restored_books/{bid}/index_12_tang.json" in dockerignore

    resp = _client.get("/api/nhan-tuong/muc-luc-14-sach")
    assert resp.status_code == 200
    assert resp.headers.get("x-content-type-options") == "nosniff"
    assert "max-age=300" in resp.headers.get("cache-control", "")
    body = resp.json()
    assert body["total_books"] == 214
    assert body["dong_books"] == 107
    assert body["tay_books"] == 107
    assert body["total_chapters_all"] == 1337
    assert body["filtered_chapters"] == body["total_chapters_all"]

    for ch in body["chapters"]:
        joined = f"{ch['book_label_vi']} {ch['title_vi']} {ch['title_zh']} {ch['source_quote_zh']} {ch['summary_vi']}"
        assert not _FORBIDDEN_UI_RE.search(joined), f"Rò thuật ngữ ở {ch['book_id']}/{ch['slug']}: {joined}"
        assert not _SLUR_RE.search(joined), f"Từ ngữ lỗi thời ở {ch['book_id']}/{ch['slug']}"
        assert "mã hóa cơ mặt mã hóa cơ mặt" not in joined
        assert "of dáng bàn tay and" not in ch["source_quote_zh"]
        assert not re.search(r"_[A-Za-z][^_]+_", ch["source_quote_zh"])


def test_muc_luc_90_sach_loc_dong_tay_va_tu_khoa():
    dong = _client.get("/api/nhan-tuong/muc-luc-14-sach?tradition=dong").json()
    assert all(ch["tradition"] == "dong" for ch in dong["chapters"])
    assert dong["filtered_chapters"] > 50

    tay = _client.get("/api/nhan-tuong/muc-luc-14-sach?tradition=tay").json()
    assert all(ch["tradition"] == "tay" for ch in tay["chapters"])
    assert tay["filtered_chapters"] > 30

    kw = _client.get("/api/nhan-tuong/muc-luc-14-sach?keyword=Galton").json()
    assert kw["filtered_chapters"] >= 1
    assert all("galton" in str(ch).lower() for ch in kw["chapters"])

    by_book = _client.get("/api/nhan-tuong/muc-luc-14-sach?book_id=nhan-tuong-duchenne-1862-pd").json()
    assert by_book["filtered_chapters"] == 6
    assert all(ch["book_id"] == "nhan-tuong-duchenne-1862-pd" for ch in by_book["chapters"])

    bad = _client.get("/api/nhan-tuong/muc-luc-14-sach?tradition=khong-hop-le")
    assert bad.status_code == 422
