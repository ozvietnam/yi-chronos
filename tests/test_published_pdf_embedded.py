# -*- coding: utf-8 -*-
"""Khóa nhúng đủ 7 ấn phẩm PDF công cộng (4 Nhân Tướng + Balliett v2.0 + Tết 2027 + Bát Tự Thực Chứng v1.0) vào Docker."""
from __future__ import annotations

from pathlib import Path

import pytest

from engine.yi_library import restored_books

_ROOT = Path(__file__).resolve().parents[1]
_EXPECTED_PDFS = (
    "nhan-tuong-bang-giam-co-dien-v1.0.pdf",
    "nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf",
    "nhan-tuong-ma-y-thai-thanh-v1.0.pdf",
    "nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf",
    "balliett-philosophy-of-numbers-v2.0.pdf",
    "trach-nhat-xong-dat-tet-2027-v1.0.pdf",
    "bat-tu-thuc-chung-tong-hop-v1.0.pdf",
)


def test_six_pd_pdfs_listed_in_dockerignore_and_dockerfile() -> None:
    dockerignore = (_ROOT / ".dockerignore").read_text(encoding="utf-8")
    dockerfile = (_ROOT / "Dockerfile").read_text(encoding="utf-8")
    deploy_yml = (_ROOT / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
    for name in _EXPECTED_PDFS:
        assert (_ROOT / "data/published" / name).is_file(), name
    assert "!data/published/balliett-philosophy-of-numbers-v2.0.pdf" in dockerignore
    assert "!data/published/trach-nhat-xong-dat-tet-2027-v1.0.pdf" in dockerignore
    assert "!data/published/bat-tu-thuc-chung-tong-hop-v1.0.pdf" in dockerignore
    assert "balliett-philosophy-of-numbers-v2.0.pdf" in dockerfile
    assert "trach-nhat-xong-dat-tet-2027-v1.0.pdf" in dockerfile
    assert "bat-tu-thuc-chung-tong-hop-v1.0.pdf" in dockerfile
    assert "- 'data/published/**'" not in deploy_yml


def test_bat_tu_thuc_chung_manifest_serves_prebuilt_pdf_fast() -> None:
    import json
    import time

    mf = json.loads((_ROOT / "data/restored_books/bat-tu-thuc-chung-tong-hop/manifest.json").read_text(encoding="utf-8"))
    assert mf.get("published_pdf") == "data/published/bat-tu-thuc-chung-tong-hop-v1.0.pdf"
    t0 = time.perf_counter()
    out = restored_books.render_restored_book_pdf("bat-tu-thuc-chung-tong-hop")
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert out is not None
    pdf_bytes, filename = out
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) == (_ROOT / "data/published/bat-tu-thuc-chung-tong-hop-v1.0.pdf").stat().st_size
    assert filename == "yi-chronos-bat-tu-thuc-chung-tong-hop.pdf"
    assert elapsed_ms < 200.0, f"expected prebuilt PDF <200ms, got {elapsed_ms:.1f}ms"


def test_render_published_pdf_prefers_embedded_and_blocks_traversal_and_non_pd(
    tmp_path: Path, monkeypatch
) -> None:
    book_dir = tmp_path / "embedded_data/restored_books/demo-pd"
    book_dir.mkdir(parents=True)
    (book_dir / "content.md").write_text("# Demo", encoding="utf-8")
    (book_dir / "manifest.json").write_text(
        '{"public_domain": true, "source_license_spdx": "PUBLIC-DOMAIN", '
        '"published_pdf": "data/published/demo.pdf"}',
        encoding="utf-8",
    )
    emb_pub = tmp_path / "embedded_data/published"
    mnt_pub = tmp_path / "data/published"
    emb_pub.mkdir(parents=True)
    mnt_pub.mkdir(parents=True)
    (emb_pub / "demo.pdf").write_bytes(b"%PDF-1.7 embedded-fresh")
    (mnt_pub / "demo.pdf").write_bytes(b"%PDF-1.7 stale-mount")

    monkeypatch.setattr(restored_books, "_PROJECT_ROOT", tmp_path)
    out = restored_books.render_restored_book_pdf("demo-pd")
    assert out is not None
    pdf_bytes, filename = out
    assert pdf_bytes == b"%PDF-1.7 embedded-fresh"
    assert filename == "yi-chronos-demo-pd.pdf"

    non_pd = tmp_path / "embedded_data/restored_books/demo-nonpd"
    non_pd.mkdir(parents=True)
    (non_pd / "content.md").write_text("# Lock", encoding="utf-8")
    (non_pd / "manifest.json").write_text(
        '{"public_domain": false, "published_pdf": "data/published/demo.pdf"}',
        encoding="utf-8",
    )
    with pytest.raises(PermissionError):
        restored_books.render_restored_book_pdf("demo-nonpd")
