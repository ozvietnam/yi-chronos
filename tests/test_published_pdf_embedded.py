# -*- coding: utf-8 -*-
"""Khóa nhúng đủ 40 ấn phẩm PDF công cộng (tên tường minh, không glob) vào Docker."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from engine.yi_library import restored_books

_ROOT = Path(__file__).resolve().parents[1]
_EXPECTED_PDFS = (
    "nhan-tuong-bang-giam-co-dien-v1.0.pdf",
    "nhan-tuong-charles-bell-giai-phau-1844-v1.0.pdf",
    "nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf",
    "nhan-tuong-darwin-bieu-cam-1872-v1.0.pdf",
    "nhan-tuong-lavater-pocket-1817-v1.0.pdf",
    "nhan-tuong-linh-khu-ngu-sac-v1.0.pdf",
    "nhan-tuong-ma-y-thai-thanh-v1.0.pdf",
    "nhan-tuong-mantegazza-1890-v1.0.pdf",
    "nhan-tuong-ngoc-quan-chieu-than-cuc-v1.0.pdf",
    "nhan-tuong-nguyet-ba-dong-trung-ky-v1.0.pdf",
    "nhan-tuong-nhan-luan-dai-thong-phu-v1.0.pdf",
    "nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf",
    "balliett-philosophy-of-numbers-v2.0.pdf",
    "bat-tu-thuc-chung-tong-hop-v8.0.pdf",
    "cach-cuc-toan-thu-q1-v1.0.pdf",
    "chieu-dom-nhap-cot-q4-v1.0.pdf",
    "chu-dich-luoc-le-vuong-bat-v1.0.pdf",
    "chu-dich-tham-dong-khe-v1.0.pdf",
    "dao-tang-tu-vi-dau-so-v1.0.pdf",
    "ham-long-kinh-duong-quan-tung-v1.0.pdf",
    "hoang-cuc-kinh-the-quan-vat-v1.0.pdf",
    "hoang-de-81-nan-kinh-v1.0.pdf",
    "hoang-de-trach-kinh-v1.0.pdf",
    "kinh-dich-kinh-truyen-thich-tu-v1.0.pdf",
    "kinh-dich-thuyet-van-giai-tu-v1.0.pdf",
    "kinh-thi-dich-truyen-bat-cung-v1.0.pdf",
    "linh-ky-kinh-125-que-v1.0.pdf",
    "luc-nham-chi-nam-dai-toan-v1.0.pdf",
    "so-tay-phep-an-tu-vi-v1.0.pdf",
    "thai-at-kim-kinh-thuc-kinh-v1.0.pdf",
    "thai-huyen-kinh-81-thu-v1.0.pdf",
    "tiem-hu-phat-vi-luan-v1.0.pdf",
    "tieu-thi-dich-lam-v1.0.pdf",
    "toan-thu-q4-phu-thi-v1.0.pdf",
    "trach-nhat-xong-dat-tet-2027-v1.0.pdf",
    "tu-vi-dau-so-toan-thu-viet-v1.0.pdf",
    "tu-vi-thuc-chung-tong-hop-v2.0.pdf",
    "tu-vi-tinh-hoc-dai-thanh-quyen-1-3-v1.0.pdf",
    "tu-vi-tinh-hoc-dai-thanh-quyen-4-10-v1.0.pdf",
    "tu-vi-truong-qua-tinh-tong-v1.0.pdf",
)


def test_forty_explicit_pd_pdfs_listed_in_dockerignore_and_dockerfile() -> None:
    dockerignore = (_ROOT / ".dockerignore").read_text(encoding="utf-8")
    dockerfile = (_ROOT / "Dockerfile").read_text(encoding="utf-8")
    deploy_yml = (_ROOT / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
    assert len(_EXPECTED_PDFS) == 40
    # Cấm glob cho data/published/*.pdf để tránh lọt sách ngoài PD vào Docker
    assert "nhan-tuong-*.pdf" not in dockerfile
    assert "nhan-tuong-*.pdf" not in dockerignore
    pd_map: dict[str, tuple[bool, str | None]] = {}
    for mp in (_ROOT / "data/restored_books").glob("*/manifest.json"):
        m = json.loads(mp.read_text(encoding="utf-8"))
        pub_pdf = m.get("published_pdf")
        if isinstance(pub_pdf, str):
            pd_map[Path(pub_pdf).name] = (m.get("public_domain") is True, m.get("source_license_spdx"))
    for name in _EXPECTED_PDFS:
        pdf_path = _ROOT / "data/published" / name
        assert pdf_path.is_file(), name
        assert pdf_path.read_bytes()[:5] == b"%PDF-", name
        assert pd_map.get(name) == (True, "PUBLIC-DOMAIN"), (name, pd_map.get(name))
        assert f"!data/published/{name}" in dockerignore, name
        assert f"COPY data/published/{name} ./embedded_data/published/" in dockerfile, name
    assert "- 'data/published/**'" not in deploy_yml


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
