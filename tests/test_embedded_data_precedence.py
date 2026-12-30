# -*- coding: utf-8 -*-
"""Khóa thứ tự ưu tiên `embedded_data/` trước `data/` tránh ổ gắn ngoài VPS che bản mới."""
from __future__ import annotations

from pathlib import Path

from engine.tu_vi import cach_cuc_sach
from engine.yi_library import restored_books
from engine.yi_wiki import luan_sau_kinhdich


def test_restored_books_prefers_embedded_data(tmp_path: Path, monkeypatch) -> None:
    emb = tmp_path / "embedded_data" / "restored_books" / "sach-moi"
    mnt = tmp_path / "data" / "restored_books" / "sach-cu"
    emb.mkdir(parents=True)
    mnt.mkdir(parents=True)
    (emb / "manifest.json").write_text('{"pages": 10}', encoding="utf-8")
    (mnt / "manifest.json").write_text('{"pages": 5}', encoding="utf-8")
    monkeypatch.setattr(restored_books, "_PROJECT_ROOT", tmp_path)
    assert restored_books._resolve_library_root() == tmp_path / "embedded_data" / "restored_books"


def test_restored_books_falls_back_to_data_when_no_embedded(tmp_path: Path, monkeypatch) -> None:
    mnt = tmp_path / "data" / "restored_books" / "sach-dev"
    mnt.mkdir(parents=True)
    (mnt / "content.md").write_text("# sach", encoding="utf-8")
    monkeypatch.setattr(restored_books, "_PROJECT_ROOT", tmp_path)
    assert restored_books._resolve_library_root() == tmp_path / "data" / "restored_books"


def test_luan_sau_kinhdich_prefers_embedded_data(tmp_path: Path, monkeypatch) -> None:
    emb = tmp_path / "embedded_data" / "hermes_yi" / "skills" / "kinh-dich"
    mnt = tmp_path / "data" / "hermes_yi" / "skills" / "kinh-dich"
    emb.mkdir(parents=True)
    mnt.mkdir(parents=True)
    (emb / "INDEX.md").write_text("emb", encoding="utf-8")
    (mnt / "INDEX.md").write_text("mnt", encoding="utf-8")
    monkeypatch.setattr(luan_sau_kinhdich, "_PROJECT_ROOT", tmp_path)
    assert luan_sau_kinhdich._resolve_skills_root() == emb


def test_cach_cuc_sach_checks_embedded_data_first() -> None:
    assert "embedded_data" in cach_cuc_sach._UNG_VIEN[0].parts
    assert "data" in cach_cuc_sach._UNG_VIEN[1].parts
